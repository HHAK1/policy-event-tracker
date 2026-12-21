"""Partial identification of relative shipment changes, with deterministic LP witnesses."""

import csv, sys
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

BASE = Path(__file__).parent
DATA = BASE / "../eu_access/results/foil_monthly.csv"
MONTHS = tuple(range(2, 13))


def panel(path=DATA):
    data = {}
    with path.open() as f:
        for r in csv.DictReader(f):
            y, m = map(int, r["month"].split("-"))
            k = (y, m)
            series = data.setdefault(r["partner"], {})
            if k in series or r["hs6"] != "760711":
                raise ValueError(r)
            series[k] = tuple(float(r[c] or "nan") for c in ("kg", "eur"))
    # Select only using 2017-24. Post-period holes must throw, never select on outcomes.
    return {
        i: d
        for i, d in sorted(data.items())
        if all(
            min(d.get((y, m), (-1, -1))) > 0 and np.isfinite(d[y, m]).all()
            for y in range(2017, 2025)
            for m in range(1, 13)
        )
    }


def growth(data, months=MONTHS, index=0):
    levels = np.array(
        [
            [sum(d[y, m][index] for m in months) for d in data.values()]
            for y in range(2017, 2026)
        ]
    )
    if not (np.isfinite(levels).all() and (levels > 0).all()):
        raise ValueError("incomplete outcome")
    return np.diff(np.log(levels), axis=0), levels


def solve(g, cap=0.30, extra=0):
    a, x = g[:-1, 0], g[:-1, 1:]
    t, v = g[-1, 0], g[-1, 1:]
    n = len(v)

    def lp(c, A, b, bounds):
        r = linprog(
            c,
            A_ub=A,
            b_ub=b,
            A_eq=[np.r_[np.ones(n), np.zeros(len(c) - n)]],
            b_eq=[1],
            bounds=bounds,
            method="highs",
        )
        if not r.success:
            raise ValueError(r.message)
        return r

    M = np.vstack([x, -x])
    b = np.r_[a, -a]
    box = [(0, cap)] * n
    best = lp(np.r_[np.zeros(n), 1], np.c_[M, -np.ones(len(b))], b, box + [(0, None)])
    eps = best.fun + extra
    low = lp(-v, M, b + eps, box).x
    high = lp(v, M, b + eps, box).x
    return eps, t - v @ low, t - v @ high, low, high, best.x[:-1]


def pct(x):
    return np.expm1(x) * 100


def run(out):
    data = panel()
    names = list(data)
    assert names[0] == "AM" and len(names) == 11
    rows = []
    weights = []

    def record(label, G, L, cap=0.30, extra=0, labels=names):
        eps, l, h, wl, wh, wb = solve(G, cap, extra)
        actual = L[-1, 0]
        rows.append(
            dict(
                spec=label,
                cap=cap,
                slack=extra,
                tolerance=eps,
                observed=actual,
                low=pct(l),
                high=pct(h),
                drift_low=pct(l - eps),
                drift_high=pct(h + eps),
                cf_min=actual * np.exp(-h),
                cf_max=actual * np.exp(-l),
                equal=pct(G[-1, 0] - G[-1, 1:].mean()),
                pooled=pct(G[-1, 0] - np.log(L[-1, 1:].sum() / L[-2, 1:].sum())),
                breakdown_log=max(0, l, -h),
            )
        )
        for side, w in [("low", wl), ("high", wh)]:
            weights.append(dict(spec=label, side=side, **dict(zip(labels[1:], w))))

    g, L = growth(data)
    # Minimum pre-period mismatch needed to reproduce observed final growth exactly.
    x = g[:-1, 1:]
    a = g[:-1, 0]
    v = g[-1, 1:]
    z = linprog(
        np.r_[np.zeros(len(v)), 1],
        A_ub=np.c_[np.vstack([x, -x]), -np.ones(2 * len(a))],
        b_ub=np.r_[a, -a],
        A_eq=[np.r_[np.ones(len(v)), 0], np.r_[v, 0]],
        b_eq=[1, g[-1, 0]],
        bounds=[(0, 0.3)] * len(v) + [(0, None)],
        method="highs",
    )
    assert z.success
    record("zero_frontier", g, L, extra=max(0, z.fun - solve(g)[0]))
    weights.append(
        dict(spec="zero_frontier", side="zero", **dict(zip(names[1:], z.x[:-1])))
    )
    # Fit through 2023 and evaluate against 2024 before reusing this diagnostic as a stress scale.
    _, lo, hi, *_ = solve(g[:-1])
    record("prior_miss", g, L, extra=max(0, lo, -hi) - solve(g)[0])
    for cap in (0.2, 0.3, 0.5, 1.0):
        for slack in (0, 0.025, 0.05, 0.1):
            record(f"cap{cap}_extra{slack}", g, L, cap, slack)
    for i in range(1, len(names)):
        record(
            "drop_" + names[i],
            np.delete(g, i, axis=1),
            np.delete(L, i, axis=1),
            labels=names[:i] + names[i + 1 :],
        )
    for m in MONTHS:
        record("omit_month_" + str(m), *growth(data, [k for k in MONTHS if m != k]))
    for label, months in [
        ("full", range(1, 13)),
        ("jul_dec", range(7, 13)),
        ("feb_jun", range(2, 7)),
    ]:
        record(label, *growth(data, months))
    record("euros", *growth(data, index=1))
    for j in range(3, 7):
        record("placebo_" + str(2018 + j), g[: j + 1], L[: j + 2])
    for i in range(1, len(names)):
        order = [i] + [k for k in range(1, len(names)) if k != i]
        record(
            "origin_" + names[i],
            g[:, order],
            L[:, order],
            labels=[names[k] for k in order],
        )
    out.mkdir(exist_ok=True, parents=True)
    for name, q in [
        ("specifications", rows),
        ("weights", weights),
        (
            "levels",
            [dict(year=2017 + i, **dict(zip(names, v))) for i, v in enumerate(L)],
        ),
    ]:
        with (out / (name + ".csv")).open("w") as f:
            w = csv.DictWriter(f, fieldnames=q[0], lineterminator="\n")
            w.writeheader()
            w.writerows(
                {
                    k: round(float(v), 9) if isinstance(v, (float, np.floating)) else v
                    for k, v in row.items()
                }
                for row in q
            )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
