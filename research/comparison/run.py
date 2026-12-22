"""Fixed composition maximum recoverable fraction and minimum supplier increments."""

from pathlib import Path
import sys, json
import numpy as np
from collect import CODES

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "multiplex"))
from frontier import network, cuts, value, frontier
from model import write

CORE = ("84", "85", "87")
FULL = CORE + ("1001", "2711", "3004", "31")


def load(root, k):
    d = json.loads((root / (k + ".json")).read_text())
    return {(int(key[:4]), "M" + key[5:]): v for key, v in d.items()}


def build(data, products, year, start, scale, shock):
    d = {key: v for key, v in data.items() if key[1][1:] in products}
    if not all((y, "M" + p) in d for y in range(start, year + 1) for p in products):
        return
    p, c, l, e, h = network(d, "M", [shock], start, scale, year)
    if min(sum(d[y, k][1].values()) for y in range(start, year + 1) for k in p) < 0.95:
        return
    if l.sum() <= 0:
        return
    return p, c, l, e, h


def evaluate(graph, focus, rate, absolute=False):
    p, c, l, e, h = graph
    b, w, m = cuts(l, e, h)
    need = m @ l
    ratio = np.divide(
        w.sum(axis=1), need, out=np.full_like(need, np.inf), where=need > 0
    )
    i = int(ratio.argmin())
    fraction = min(1.0, ratio[i])
    if fraction < 1e-10:
        raise ValueError("No common service")
    if absolute and rate > fraction + 1e-10:
        raise ValueError("unachievable")
    demands = rate * (1 if absolute else fraction) * l
    t = demands.sum()
    base = (1 - m) @ demands
    cap = frontier(base, w, t - 1e-8)
    restricted = np.minimum(w, cap)

    def required(z):
        # Each column gives max-flow loss when that partner is unavailable for new orders.
        return np.maximum(0, (z + (m @ demands - z.sum(axis=1))[:, None]).max(axis=0))

    free = required(w)
    even = required(restricted)
    assert min(even - free) > -1e-6 and max(even) <= cap + 1e-6
    delta = even - free
    eligible = w.max(axis=0) > 1e-7
    j = c.index(focus) if focus in c else None

    def at(a):
        return float(a[j]) if j is not None and abs(a[j]) > 1e-7 else 0.0

    without = w.copy()
    if j is not None:
        without[:, j] = 0
    cost = None if at(free) > 1e-7 else frontier(base, without, t - 1e-8)
    return dict(
        slack5=at(required(np.minimum(w, cap * 1.05))),
        slack10=at(required(np.minimum(w, cap * 1.10))),
        exposed=l.sum(),
        flexible_max=value(b, w)[0],
        proportional_max=fraction * l.sum(),
        max_fraction=fraction,
        limiting=" ".join(k for k, f in zip(p, m[i]) if f) if fraction < 1 else "none",
        target=t,
        free_min=at(free),
        balanced_min=at(even),
        increase=at(delta),
        increase_pct=100 * at(delta) / t,
        cap=cap,
        cap_no_extra=cost,
        eligible=int(eligible.sum()),
        also_increase=int((delta > 1e-6).sum()),
        larger_increase=int((delta > at(delta) + 1e-6).sum()),
        tied=int(((abs(delta - at(delta)) <= 1e-6) & eligible).sum()),
    )


def run(root, out):
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    skips = []
    for k in CODES:
        data = load(root, k)
        for y in (2023, 2024, 2025):
            for label, products in [("core", CORE), ("full", FULL)]:
                for start, r in [(y - 2, 1), (y - 2, 0.5), (y - 2, 2)] + (
                    [(2021, 1)] if y > 2023 else []
                ):
                    for shock, focus in [("CHN", "RUS"), ("RUS", "CHN")]:
                        key = dict(
                            reporter=k,
                            year=y,
                            basket=label,
                            start=start,
                            scale=r,
                            shock=shock,
                            focus=focus,
                        )
                        g = build(data, products, y, start, r, shock)
                        if g is None:
                            skips.append(
                                dict(
                                    **key,
                                    reason="missing or coverage below 95% or no exposure"
                                )
                            )
                            continue
                        for rate in [0.8, 0.9, 1]:
                            try:
                                result = evaluate(g, focus, rate)
                            except ValueError as ex:
                                if str(ex) != "No common service":
                                    raise
                                skips.append(dict(**key, reason=str(ex)))
                                break
                            rows.append(dict(**key, rate=rate, **result))
    write(out / "scenarios.csv", rows)
    if skips:
        write(out / "excluded.csv", skips)
    main = [
        r
        for r in rows
        if r["basket"] == "core"
        and r["scale"] == 1
        and r["shock"] == "CHN"
        and r["start"] == r["year"] - 2
        and r["rate"] == 0.9
    ]
    if main:
        write(out / "primary.csv", main)
    equal = []
    checks = []
    for row in main:
        k, y = row["reporter"], row["year"]
        d = load(root, k)
        graph = build(d, CORE, y, y - 2, 1, "CHN")
        for rate in [0.10, 0.25, 0.50]:
            if rate > row["max_fraction"] + 1e-10:
                equal.append(
                    dict(
                        reporter=k,
                        year=y,
                        fraction=rate,
                        feasible=0,
                        increase_pct=None,
                        slack5_pct=None,
                    )
                )
                continue
            v = evaluate(graph, "RUS", rate, True)
            equal.append(
                dict(
                    reporter=k,
                    year=y,
                    fraction=rate,
                    feasible=1,
                    increase_pct=v["increase_pct"],
                    slack5_pct=100 * (v["slack5"] - v["free_min"]) / v["target"],
                )
            )
        for p in CORE:
            if not (y + 1, "M" + p) in d:
                continue
            series = [d[t, "M" + p][1] for t in range(y - 2, y + 2)]
            over = sum(
                max(0, v - max(s.get(j, 0) for s in series[:-1]))
                for j, v in series[-1].items()
            )
            checks.append(
                dict(
                    reporter=k,
                    year=y + 1,
                    product=p,
                    excess_share=over,
                    coverage=sum(series[-1].values()),
                )
            )
    if equal:
        write(out / "common.csv", equal)
    if checks:
        write(out / "holdout.csv", checks)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
