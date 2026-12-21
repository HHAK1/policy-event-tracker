"""Synchronize calculator lookup data. Review narrative separately on refresh."""

import csv, json
from pathlib import Path

root = Path(__file__).parent
page = root / "../../site/publications.html"
rows = {}
with (root / "results/thresholds.csv").open() as f:
    for r in csv.DictReader(f):
        rows[r["year"] + "|" + r["excluded"]] = {
            k: float(r[k]) if r[k] else None
            for k in (
                "lost_usd",
                "incumbent_usd",
                "edges",
                "origins_count",
                "open",
                "buyers",
                "origins",
                "both",
            )
        }
assert len(rows) == 50
s = page.read_text()
a, b = s.split("const flowGrid=")
_, b = b.split(";", 1)
page.write_text(
    a + "const flowGrid=" + json.dumps(rows, separators=(",", ":")) + ";" + b
)
