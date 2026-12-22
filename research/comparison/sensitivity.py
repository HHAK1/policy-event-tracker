"""Reconcile partner universes against the previous Armenia-only study."""

from run import CODES, CORE, FULL, ROOT, build, evaluate, load, write
from model import panel, read
from pathlib import Path

codes = set(read("un_votes")["country_codes"])
rows = []
for k in CODES:
    d = load(ROOT / "inputs", k)
    for label, products in [("core", CORE), ("full", FULL)]:
        for name, sub in [
            ("iso", d),
            (
                "vote_codes",
                {
                    key: (w, {j: v for j, v in s.items() if j in codes})
                    for key, (w, s) in d.items()
                },
            ),
        ] + ([("prior", panel(Path("offline")))] if k == "ARM" else []):
            for start in [2021, 2023]:
                g = build(sub, products, 2025, start, 1, "CHN")
                if not g:
                    continue
                v = evaluate(g, "RUS", 0.9)
                rows.append(
                    dict(reporter=k, basket=label, partners=name, start=start, **v)
                )
write(ROOT / "results" / "universe.csv", rows)

# Compare rules at exactly the same total on the earlier seven-product graph.
from frontier import cuts, frontier, value
import numpy as np

g = build(panel(Path("offline")), FULL, 2025, 2021, 1, "CHN")
p, c, l, e, h = g
v = evaluate(g, "RUS", 0.9)
b, w, m = cuts(l, e, h)
out = []
for target in [v["target"], v["flexible_max"] * 0.9]:
    for fixed in [False, True]:
        if fixed and target > v["proportional_max"]:
            continue
        base = (1 - m) @ (l * target / sum(l)) if fixed else b
        cap = frontier(base, w, target - 1e-8)

        def minimum(z):
            z = z.copy()
            z[:, c.index("RUS")] = 0
            return max(0, target - value(base, z)[0])

        out.append(
            dict(
                target=target,
                fixed=int(fixed),
                ceiling=cap,
                free_min=minimum(w),
                balanced_min=minimum(np.minimum(w, cap)),
            )
        )
write(ROOT / "results" / "bridge.csv", out)
