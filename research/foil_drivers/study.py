"""Accounting for geographic shifts and bounding unobserved supplier transfers."""

import csv, json, math, sys, hashlib
from pathlib import Path
from urllib.request import urlopen
import subprocess
import pycountry

BASE = Path(__file__).resolve().parent
ALT = "ESP FRA GBR ITA NLD POL USA".split()
PAIR = ["BEL", "DEU"]
SOURCES = {
    "25": "https://www.armstat.am/file/article/sv_12_25e_121.pdf",
    "series": "https://www.armstat.am/file/doc/99563688.pdf",
}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def save(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def production(cache):
    cache.mkdir(exist_ok=True, parents=True)
    records = []
    for name, url in SOURCES.items():
        p = cache / (name + ".pdf")
        if not p.exists():
            with urlopen(url, timeout=60) as f:
                p.write_bytes(f.read())
        text = subprocess.check_output(["pdftotext", "-layout", str(p), "-"]).decode()
        needle = (
            "Aluminium foil, of a thickness"
            if name == "25"
            else "Aluminum foil not more than"
        )
        lines = [
            (i, " ".join(line.split()))
            for i, page in enumerate(text.split("\f"), 1)
            for line in page.splitlines()
            if needle in line
        ]
        assert len(lines) == 1, lines
        page, line = lines[0]
        if name == "25":
            assert "20 629.9 19 719.7 104.6" in line
            series = {2024: 19719.7, 2025: 20629.9}
        else:
            assert "35 487 33 488 32 552 25 702 19 741" in line
            series = dict(zip(range(2020, 2025), [35487, 33488, 32552, 25702, 19741]))
        for year, v in series.items():
            records.append(
                dict(
                    year=year,
                    tonnes=v,
                    url=url,
                    pdf_page=page,
                    sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                )
            )
    return records


def extract(path, k, y):
    d = json.loads(path.read_bytes())
    assert len(d["data"]) == d["count"] < 500
    origins = {}
    world = None
    seen = set()
    for r in d["data"]:
        assert (
            r["reporterISO"],
            r["refYear"],
            r["flowCode"],
            r["cmdCode"],
            r["partner2Code"],
            r["customsCode"],
            r["motCode"],
        ) == (k, y, "M", "760711", 0, "C00", 0)
        code = r["partnerCode"]
        assert code not in seen
        seen.add(code)
        value = r["primaryValue"]
        assert value >= 0 and math.isfinite(value)
        if not code:
            world = value
        else:
            # Keep special codes and reimports as separate accounting categories.
            origins[code] = (r["partnerISO"].strip(), value)
    assert world and abs(math.fsum(v for _, v in origins.values()) - world) < 0.1
    return origins


def compare(a, b):
    # Normalize to the sum of components to remove sub-dollar rounding residuals.
    before, after = [math.fsum(v for _, v in z.values()) for z in (a, b)]
    out = {}
    for code in sorted(a.keys() | b.keys()):
        old = a.get(code, ("", 0))[1]
        new = b.get(code, ("", 0))[1]
        x, y = old / before, new / after
        out[code] = dict(
            origin=(b.get(code) or a[code])[0],
            old=old,
            new=new,
            share_pp=100 * (y - x),
            gap=after * (y - x),
            symmetric=(before + after) * (y - x) / 2,
            scale=(after - before) * (x + y) / 2,
        )
        assert abs(new - old - out[code]["symmetric"] - out[code]["scale"]) < 1e-4
    assert abs(math.fsum(r["gap"] for r in out.values())) < 1e-4
    return out


def bounds(loss, gain, total):
    return max(0, loss + gain - total), min(loss, gain)


def mirror(root):
    hashes = {r["sha256"] for r in read(BASE / "../markets/results/sources.csv")}
    rows = []
    for y in range(2021, 2026):
        p = root / f"760711-{y}.json"
        if hashlib.sha256(p.read_bytes()).hexdigest() not in hashes:
            print("Check changed response:", p)
        data = json.loads(p.read_bytes())["data"]
        assert all(
            (r["reporterISO"], r["flowCode"], r["cmdCode"], r["refYear"])
            == ("ARM", "X", "760711", y)
            for r in data
        )
        assert len({r["partnerCode"] for r in data}) == len(data)
        (world,) = [r for r in data if not r["partnerCode"]]
        assert (
            abs(2 * world["primaryValue"] - math.fsum(r["primaryValue"] for r in data))
            < 0.05
        )
        for group, keys in [("seven", ALT), ("pair", PAIR), ("all", ALT + PAIR)]:
            selected = [r for r in data if r["partnerISO"] in keys]
            assert all(r["netWgt"] and not r["isNetWgtEstimated"] for r in selected)
            rows.append(
                dict(
                    year=y,
                    group=group,
                    usd=math.fsum(r["primaryValue"] for r in selected),
                    kg=math.fsum(r["netWgt"] for r in selected),
                    reported=len(selected),
                )
            )
    return rows


def run(cache, official, export_root, out):
    out.mkdir(exist_ok=True, parents=True)
    markets = []
    pairs = []
    yearly = []
    hashes = {r["sha256"] for r in read(BASE / "../buyers/results/sources.csv")}
    for k in ALT + PAIR:
        panel = {}
        for y in range(2021, 2026):
            p = cache / f"{k}-{y}.json"
            if hashlib.sha256(p.read_bytes()).hexdigest() not in hashes:
                print("Check changed response:", p)
            panel[y] = extract(p, k, y)
        for y in range(2022, 2026):
            d = compare(panel[y - 1], panel[y])
            arm = d[51]
            total = math.fsum(r["gap"] for r in d.values() if r["gap"] > 0)
            winners = sorted(
                (
                    r
                    for i, r in d.items()
                    if i != 51
                    and r["origin"] != k
                    and pycountry.countries.get(alpha_3=r["origin"])
                    and r["gap"] > 0
                ),
                key=lambda r: -r["gap"],
            )
            markets.append(
                dict(
                    year=y,
                    market=k,
                    group="seven" if k in ALT else "pair",
                    **arm,
                    positive_mass=total,
                    leader=winners[0]["origin"],
                    leader_gap=winners[0]["gap"],
                    leader_pp=winners[0]["share_pp"],
                )
            )
            if arm["gap"] < 0:
                for r in winners:
                    lo, hi = bounds(-arm["gap"], r["gap"], total)
                    pairs.append(
                        dict(
                            year=y,
                            market=k,
                            winner=r["origin"],
                            gain=r["gap"],
                            share_gain_pp=r["share_pp"],
                            min_match=lo,
                            max_match=hi,
                        )
                    )
    for y in range(2022, 2026):
        for group in ("seven", "pair", "all"):
            rows = [
                r
                for r in markets
                if r["year"] == y and (group == "all" or r["group"] == group)
            ]
            sums = {
                key: math.fsum(r[key] for r in rows)
                for key in ("old", "new", "gap", "symmetric", "scale")
            }
            yearly.append(
                dict(
                    year=y,
                    group=group,
                    **sums,
                    constant_share=sums["new"] - sums["gap"],
                )
            )
    save(out / "markets.csv", markets)
    save(out / "matches.csv", pairs)
    save(out / "summary.csv", yearly)
    save(out / "production.csv", production(official))
    eu = read(BASE / "../eu_access/results/annual.csv")
    exp = read(BASE / "../markets/results/annual.csv")
    trend = []
    for y in range(2017, 2026):
        (r,) = [
            r
            for r in eu
            if r["year"] == str(y) and r["partner"] == "AM" and r["hs6"] == "760711"
        ]
        (t,) = [t for t in exp if t["year"] == str(y) and t["hs6"] == "760711"]
        assert r["paired_positive_months"] == "12"
        trend.append(
            dict(
                year=y,
                world_usd=t["world"],
                eu_usd=t["eu"],
                eu_export_kg=t["eu_kg"],
                eu_import_eur=r["eur"],
                eu_import_kg=r["kg"],
            )
        )
    save(out / "trade.csv", trend)
    save(out / "exporter.csv", mirror(export_root))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
