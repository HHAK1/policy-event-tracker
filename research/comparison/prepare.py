"""Audit cached UN Comtrade responses and write normalised shares."""

import csv, hashlib, json, math, sys
from pathlib import Path
import pycountry
from collect import CODES, GROUPS, url


def prepare(cache, out):
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    coverage = []
    for k in CODES:
        data = {}
        for y in range(2021, 2026):
            for g in GROUPS:
                path = cache / f"{k}-{y}-{g}.json"
                if not path.exists():
                    continue
                body = path.read_bytes()
                obj = json.loads(body)
                rows = obj["data"]
                assert 0 < len(rows) == obj["count"] < 500
                assert {r["cmdCode"] for r in rows} <= set(g.split(","))
                assert all(
                    (
                        r["reporterCode"],
                        r["refYear"],
                        r["flowCode"],
                        r["partner2Code"],
                        r["customsCode"],
                        r["motCode"],
                    )
                    == (CODES[k], y, "M", 0, "C00", 0)
                    for r in rows
                )
                manifest.append(
                    dict(
                        reporter=k,
                        year=y,
                        group=g,
                        url=url(k, y, g),
                        sha256=hashlib.sha256(body).hexdigest(),
                        records=len(rows),
                    )
                )
                for p in g.split(","):
                    subset = [r for r in rows if r["cmdCode"] == p]
                    if not subset:
                        continue
                    assert len({r["partnerCode"] for r in subset}) == len(subset)
                    world = next(
                        r["primaryValue"] for r in subset if r["partnerCode"] == 0
                    )
                    s = {}
                    for r in subset:
                        j = r["partnerISO"]
                        v = r["primaryValue"]
                        assert math.isfinite(v) and v >= 0
                        if j != k and pycountry.countries.get(alpha_3=j) and v > 0:
                            assert j not in s
                            s[j] = round(v / world, 12)
                    share = sum(s.values())
                    assert 0 < share < 1.000001
                    data[f"{y}-{p}"] = [world / 1e6, s]
                    coverage.append(
                        dict(
                            reporter=k,
                            year=y,
                            product=p,
                            revision=subset[0]["classificationCode"],
                            coverage=round(share, 7),
                            partners=len(s),
                        )
                    )
        (out / f"{k}.json").write_text(
            json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n"
        )
    for name, rows in [("coverage", coverage), ("manifest", manifest)]:
        with (out / (name + ".csv")).open("w") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
