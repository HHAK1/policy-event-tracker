"""Enumerate the product side of a min cut. Values in millions of 2025 USD."""

import itertools, sys
from pathlib import Path
import numpy as np
from model import panel, write, scenario


def network(d, side, removed, start, scale, year=2025):
    products = sorted(k for y, k in d if y == year and k.startswith(side))
    countries = sorted(
        {j for y, k in d if start <= y <= year and k in products for j in d[y, k][1]}
        | set(removed)
    )
    x = np.array(
        [
            [
                [d[year, p][0] * d[y, p][1].get(c, 0) for c in countries]
                for p in products
            ]
            for y in range(start, year + 1)
        ]
    )

    def room(z):
        return scale * np.maximum(0, z[:-1].max(axis=0) - z[-1])

    ids = [countries.index(c) for c in removed]
    loss = x[-1][:, ids].sum(axis=1)
    caps = room(x.sum(axis=1))
    caps[ids] = 0
    return products, countries, loss, room(x), caps


def cuts(loss, lanes, caps):
    # For each source-side product subset, put each partner on its cheaper side.
    sets = np.array(list(itertools.product([0, 1], repeat=len(loss))))
    return (1 - sets) @ loss, np.minimum(sets @ lanes, caps), sets


def value(base, room):
    cost = base + room.sum(axis=1)
    i = int(cost.argmin())
    return float(cost[i]), i


def frontier(base, room, target, existing=0.0):
    # Smallest uniform cap on NEW orders consistent with a given target.
    low = float(np.max(existing))
    high = low + float(room.max())
    if target > value(base, room)[0] + 1e-7:
        raise ValueError("unachievable")
    for _ in range(55):
        mid = (low + high) / 2
        if value(base, np.minimum(room, mid - existing))[0] < target:
            low = mid
        else:
            high = mid
    return high


def run(out):
    d = panel(Path("offline"))
    table = []
    balance = []
    for side in "MX":
        for shock, avoid in [("CHN", "RUS"), ("RUS", "CHN"), ("RUS+CHN", "DEU")]:
            for start, r in [(2021, 1), (2023, 1), (2021, 0.5), (2021, 2), (2023, 0.5)]:
                p, c, l, e, h = network(d, side, shock.split("+"), start, r)
                b, w, m = cuts(l, e, h)
                best = value(b, w)[0]
                ref = scenario(d, 2025, side, shock, start, {}, r)
                assert abs(best - ref["shared"]) < 1e-6
                j = c.index(avoid)
                blocked = w.copy()
                blocked[:, j] = 0
                alt, i = value(b, blocked)
                key = dict(side=side, shock=shock, start=start, scale=r)
                table.append(
                    dict(
                        **key,
                        avoid=avoid,
                        exposed=sum(l),
                        best=best,
                        without_extra=alt,
                        minimum_extra=best - alt,
                        retain_pct=100 * alt / best,
                        cut=" ".join(k for k, f in zip(p, m[i]) if f)
                    )
                )
                existing = np.array(
                    [
                        (
                            sum(
                                d[2025, k][0] * d[2025, k][1].get(country, 0) for k in p
                            )
                            if country not in shock.split("+")
                            else 0
                        )
                        for country in c
                    ]
                )
                for f in (1, 0.99, 0.95, 0.90, 0.80):
                    cap = frontier(b, w, f * best - 1e-8)
                    limited = np.minimum(w, cap)
                    limited[:, j] = 0
                    full = frontier(b, w, f * best - 1e-8, existing)
                    whole = np.minimum(w, full - existing)
                    whole[:, j] = 0
                    balance.append(
                        dict(
                            **key,
                            avoid=avoid,
                            balanced_min_extra=max(0, f * best - value(b, limited)[0]),
                            whole_cap=full,
                            whole_min_extra=max(0, f * best - value(b, whole)[0]),
                            cap_without_extra=(
                                frontier(b, blocked, f * best - 1e-8)
                                if alt >= f * best - 1e-8
                                else None
                            ),
                            target_pct=100 * f,
                            minimum_largest_order=cap,
                            incremental_share=cap / (best * f),
                            minimum_avoided_partner=max(0, f * best - alt)
                        )
                    )
    write(out / "frontier.csv", table)
    write(out / "balanced.csv", balance)


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(exist_ok=True, parents=True)
    run(dest)
