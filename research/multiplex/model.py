"""Accounting stress tests. All optimiser variables are in millions of current USD."""

import csv, gzip, hashlib, json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parents[1] / "data"
YEARS = range(2021, 2026)
SHOCKS = ["RUS", "CHN", "RUS+CHN", "RUS+BLR+KAZ+KGZ", "DEU", "NLD", "VNM", "USA", "IRN"]


def read(name):
    return json.load(gzip.open(DATA / (name + ".json.gz")))


def panel(folder):
    d = read("sector_trade")["detail"]
    hashes = {
        r["sha256"]
        for r in csv.DictReader(
            (ROOT / "../markets/results/sources.csv").read_text().splitlines()
        )
    }
    weights = json.loads((ROOT / "export_weights.json").read_text())
    totals = {
        (int(r["year"]), r["hs6"]): float(r["world"])
        for r in csv.DictReader(
            (ROOT / "../markets/results/annual.csv").read_text().splitlines()
        )
    }
    out = {}
    for y in YEARS:
        for p in "1001 2711 3004 31 84 85 87".split():
            a = d[p]["years"][str(y)]["M"]
            assert a["status"] == "retained"
            out[y, "M" + p] = a["world"] / 1e6, {k: s for k, _, _, s in a["rows"]}
        for p in "760711 760719 260300 720270 220421 620342".split():
            if folder.name == "offline":
                out[y, "X" + p] = totals[y, p] / 1e6, weights[f"{y}-X{p}"]
                continue
            b = (folder / f"{p}-{y}.json").read_bytes()
            assert hashlib.sha256(b).hexdigest() in hashes
            rows = json.loads(b)["data"]
            assert all(
                (r["refYear"], r["cmdCode"], r["flowCode"], r["reporterISO"])
                == (y, p, "X", "ARM")
                for r in rows
            )
            w = next(r["primaryValue"] for r in rows if r["partnerCode"] == 0)
            s = {
                r["partnerISO"]: r["primaryValue"] / w for r in rows if r["partnerCode"]
            }
            assert len(s) == len(rows) - 1 and abs(sum(s.values()) - 1) * w < 0.05
            assert weights[f"{y}-X{p}"] == s and w == totals[y, p]
            out[y, "X" + p] = w / 1e6, s
    for w, s in out.values():
        assert w > 0 and min(s.values()) >= 0 and 0.95 < sum(s.values()) < 1.000001
    return out


def votes():
    d = read("un_votes")
    arm = d["country_codes"].index("ARM")
    rows = [
        r[5]
        for r in d["ballots"]
        if 2021 <= int(r[0][:4]) <= 2024 and r[5][arm] in "YNA"
    ]
    out = {}
    for i, k in enumerate(d["country_codes"]):
        sample = [r for r in rows if r[i] in "YNA"]
        if len(sample) >= 100:
            out[k] = (len(sample), sum(r[i] == r[arm] for r in sample) / len(sample))
    return out


def solve(loss, edges, caps, alignment, audit=None):
    edges = {
        e: v
        for e, v in sorted(edges.items())
        if v > 1e-8 and loss[e[0]] > 0 and caps[e[1]] > 1e-8
    }
    independent = sum(
        min(l, sum(v for (q, k), v in edges.items() if q == p)) for p, l in loss.items()
    )
    if not edges:
        return (0, 0, None, None, 0)
    keys = list(edges)
    rows = [([int(q == p) for q, k in keys], l) for p, l in loss.items()] + [
        ([int(k == j) for p, k in keys], caps[j]) for j in sorted({k for p, k in keys})
    ]
    A, b = map(np.array, zip(*rows))
    one = np.ones(len(keys))

    def lp(c, total=None):
        fit = linprog(
            c,
            A_ub=A,
            b_ub=b,
            bounds=[(0, v) for v in edges.values()],
            A_eq=None if total is None else [one],
            b_eq=None if total is None else [total],
            method="highs",
        )
        assert fit.success, fit.message
        return fit

    opt = lp(-one)
    v = -opt.fun
    assert v <= independent + 1e-6
    # Dual: saturated product constraints, lane ceilings and shared partner limits.
    cut = -opt.ineqlin.marginals @ b - opt.upper.marginals @ np.array(
        list(edges.values())
    )
    assert abs(cut - v) < 1e-5
    lo = lp([alignment.get(k, (0, 0))[1] for p, k in keys], v).fun / v
    hi = -lp([-alignment.get(k, (0, 1))[1] for p, k in keys], v).fun / v
    missing = -lp([-int(k not in alignment) for p, k in keys], v).fun
    if audit is not None:
        for i, name in enumerate(list(loss) + sorted({k for p, k in keys})):
            if i < len(loss) and not loss[name]:
                continue
            bottom = lp(A[i], v).fun
            top = -lp(-A[i], v).fun
            if i >= len(loss) and top < 0.000001:
                continue
            audit.append(
                dict(
                    node=name,
                    kind="product" if i < len(loss) else "partner",
                    limit=b[i],
                    minimum=bottom,
                    maximum=top,
                )
            )
    return independent, v, lo, hi, missing


def scenario(panel, year, direction, shock, start, alignment, scale=1, audit=None):
    products = sorted(p for y, p in panel if y == year and p.startswith(direction))
    countries = sorted(
        {
            k
            for y, p in panel
            if start <= y <= year and p in products
            for k in panel[y, p][1]
        }
        - set(shock.split("+"))
    )

    def x(p, k, y):
        return panel[year, p][0] * panel[y, p][1].get(k, 0)

    def head(series):
        return max(0, max(series[:-1]) - series[-1]) * scale

    loss = {p: sum(x(p, k, year) for k in shock.split("+")) for p in products}
    edges = {
        (p, k): head([x(p, k, y) for y in range(start, year + 1)])
        for p in products
        for k in countries
    }
    caps = {
        k: head([sum(x(p, k, y) for p in products) for y in range(start, year + 1)])
        for k in countries
    }
    a, b, l, h, m = solve(loss, edges, caps, alignment, audit)
    return dict(
        direction=direction,
        shock=shock,
        start=start,
        scale=scale,
        exposed=sum(loss.values()),
        separate=a,
        shared=b,
        gap=max(0, sum(loss.values()) - b),
        agreement_min=l,
        agreement_max=h,
        unknown_max=m,
    )


def write(path, rows):
    with path.open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow(
                {k: round(v, 8) if isinstance(v, float) else v for k, v in row.items()}
            )


def finance():
    # Consolidated FY25 notes, p.34 USD debt and p.26 classifications, AMD thousands.
    data = {
        r["metric"]: int(r["2025"])
        for r in csv.DictReader(
            (ROOT / "../mining/inputs.csv").read_text().splitlines()
        )
        if r["metric"]
        in ["debt", "bank_long", "bank_short", "other_short_sec", "other_short_unsec"]
    }
    total = data["debt"]
    usd = 108701658
    bank = data["bank_long"] + data["bank_short"]
    current = data["bank_short"] + data["other_short_sec"] + data["other_short_unsec"]
    return [
        dict(
            category=k,
            total=total,
            usd=usd,
            category_amount=x,
            min_usd=max(0, x + usd - total),
            max_usd=min(x, usd),
        )
        for k, x in [
            ("Armenian banks", bank),
            ("Current", current),
            ("Current Armenian banks", data["bank_short"]),
        ]
    ]


def run(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    d = panel(folder)
    audit = []
    for f in "MX":
        for shock in ("RUS", "CHN", "RUS+CHN"):
            detail = []
            scenario(d, 2025, f, shock, 2021, {}, audit=detail)
            audit.extend(dict(direction=f, shock=shock, **row) for row in detail)
    write(out / "optimal_ranges.csv", audit)
    write(out / "finance.csv", finance())
    a = votes()
    checks = []
    for excluded in ["none", "M2711", "M1001", "M84", "M85", "M87", "M3004", "M31"]:
        sub = {key: v for key, v in d.items() if key[1] != excluded}
        for shock in ["RUS", "CHN", "RUS+CHN"]:
            for start, r in [(2021, 1), (2023, 0.5)]:
                checks.append(
                    dict(
                        excluded=excluded,
                        **scenario(sub, 2025, "M", shock, start, a, r),
                    )
                )
    write(out / "robustness.csv", checks)
    write(
        out / "stress.csv",
        [
            scenario(d, 2025, f, s, t, a, r)
            for f in "MX"
            for s in SHOCKS
            for t, r in [(2021, 1), (2023, 1), (2021, 0.5), (2021, 2), (2023, 0.5)]
        ],
    )
    write(
        out / "exposures.csv",
        [
            dict(
                product=p,
                world=w,
                unallocated=max(0, w * (1 - sum(s.values()))),
                leader=max(s, key=s.get),
                **{
                    k: w * s.get(k, 0)
                    for k in ["RUS", "CHN", "DEU", "NLD", "VNM", "IRN"]
                },
            )
            for (y, p), (w, s) in sorted(d.items())
            if y == 2025
        ],
    )
    write(
        out / "diplomacy.csv",
        [dict(partner=k, matched=n, agreement=g) for k, (n, g) in sorted(a.items())],
    )
    checks = []
    for y in (2024, 2025):
        for f in "MX":
            for _, p in sorted(
                key for key in d if key[0] == y and key[1].startswith(f)
            ):
                s = d[y, p][1]
                prior = [d[t, p][1] for t in range(2021, y)]
                # Next-year recorded market shares beyond all previous recorded peaks.
                excess = sum(
                    max(0, v - max(r.get(k, 0) for r in prior)) for k, v in s.items()
                )
                checks.append(
                    dict(
                        year=y,
                        product=p,
                        share_above_previous_peaks=excess,
                        world=d[y, p][0],
                    )
                )
    write(out / "holdout.csv", checks)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
