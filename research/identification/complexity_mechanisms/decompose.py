"""Reproduce the exact overlap-gap decomposition from the fixed-reference panel."""
import csv
import gzip
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "complexity_validation"
def read(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as f:
        yield from csv.DictReader(f)

def write(name, rows):
    with (HERE / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def check(a, b):
    assert math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-9), (a, b)

scores = {(int(s["country"]), int(s["year"]), float(s["discount"])): s
          for s in read(SRC / "fixed_scores.csv")}
groups = defaultdict(list)
for s in read(SRC / "attribution.csv.gz"):
    k = (int(s["country"]), int(s["year"]), float(s["discount"]))
    groups[k].append((s["hs2"], *[float(s[x]) for x in
        ("gross_value", "overlap", "reference_pci", "contribution")]))

states = {}
sector = {}
for k, rows in groups.items():
    c, y, d = k
    X = sum(x for _, x, o, q, raw in rows)
    O = sum(o for _, x, o, q, raw in rows)
    if d == 0:
        continue
    assert 0 < O < X / d
    r = d * O / X
    B = sum(q * o for _, x, o, q, raw in rows) / O
    A = sum(q * (x - d * o) for _, x, o, q, raw in rows) / (X - d * O)
    G = r * (B - A)
    gross = sum(q * x for _, x, o, q, raw in rows) / X
    s = scores[k]
    check(gross, float(s["gross"]))
    check(A, float(s["adjusted"]))
    check(G, float(s["gap"]))
    check(sum(raw for _, x, o, q, raw in rows), G)
    check(r, d * float(s["overlap_share"]))
    states[k] = (s["iso"], r, B, A, G)
    a = {h: (d * o / X * (q - A), raw) for h, x, o, q, raw in rows}
    check(sum(v[0] for v in a.values()), G)
    for h, x, o, q, raw in rows:
        check(a[h][0], d * o / X * ((q + 5) - (A + 5)))
    sector[k] = a

def decompose(c, y0, y1, d):
    iso, r0, b0, a0, g0 = states[c, y0, d]
    _, r1, b1, a1, g1 = states[c, y1, d]
    scale = (r1-r0) * ((b1+b0-a1-a0)/2)
    screened_mix = (r1+r0)/2 * (b1-b0)
    residual_mix = -(r1+r0)/2 * (a1-a0)
    change = g1-g0
    check(scale+screened_mix+residual_mix, change)
    return dict(iso=iso, start=y0, end=y1, discount=d, r_start=r0, r_end=r1,
                screened_pci_start=b0, screened_pci_end=b1, residual_pci_start=a0,
                residual_pci_end=a1, gap_start=g0, gap_end=g1, gap_change=change,
                scale=scale, screened_mix=screened_mix, residual_mix=residual_mix)

annual = []
two_year = []
for c, y, d in sorted(states):
    if (c, y-1, d) in states:
        annual.append(decompose(c, y-1, y, d))
    if (c, y-2, d) in states:
        two_year.append(decompose(c, y-2, y, d))
write("annual_mechanisms.csv", annual)
write("two_year_mechanisms.csv", two_year)
write("mechanisms_2021_23.csv", [v for v in two_year if v["end"] == 2023])
s0, s1 = sector[51, 2021, 1.0], sector[51, 2023, 1.0]
rows = []
for h in sorted(s0.keys() | s1.keys()):
    a0, raw0 = s0.get(h, (0,0))
    a1, raw1 = s1.get(h, (0,0))
    rows.append(dict(hs2=h, centered_2021=a0, centered_2023=a1,
                     centered_change=a1-a0, original_2021=raw0,
                     original_2023=raw1, original_change=raw1-raw0))
check(sum(v["centered_change"] for v in rows),
      states[51,2023,1.0][-1]-states[51,2021,1.0][-1])
write("armenia_sector_change_centered.csv",
      sorted(rows, key=lambda x: -x["centered_change"]))
print(f"Verified {len(states)} country/year/discount states; {len(annual)} annual and {len(two_year)} two-year identities")
