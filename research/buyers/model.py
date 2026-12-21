"""Minimum uniform share of incumbent import relationships needed to replace sales."""

import csv
import hashlib
import json
import math
import sys
from pathlib import Path
import networkx as nx
import pycountry
from fetch import REPORTERS, url

LOST = {"BEL", "DEU"}
DEST = sorted(set(REPORTERS) - LOST)
# Country and origin limits as fractions of the displaced bill.
RULES = {"open": (1, 1), "buyers": (4, 1), "origins": (1, 4), "both": (4, 4)}


def parse(body, k, y):
    d = json.loads(body)
    assert 0 < d["count"] == len(d["data"]) < 500 and not d.get("error")
    seen = set()
    origins = {}
    world = None
    others = []
    for r in d["data"]:
        assert (
            r["reporterCode"],
            r["reporterISO"],
            r["refYear"],
            r["cmdCode"],
            r["flowCode"],
            r["freqCode"],
            r["typeCode"],
            r["partner2Code"],
            r["customsCode"],
            r["motCode"],
        ) == (REPORTERS[k], k, y, "760711", "M", "A", "C", 0, "C00", 0)
        code = r["partnerCode"]
        assert code not in seen
        seen.add(code)
        v = r["primaryValue"]
        assert math.isfinite(v) and v >= 0
        if code == 0:
            world = v
            continue
        others.append(v)
        iso = r["partnerISO"]
        if pycountry.countries.get(alpha_3=iso) and iso != k:
            assert iso not in origins
            origins[iso] = v
    assert world and abs(world - math.fsum(others)) < 0.10, (
        k,
        y,
        world,
        math.fsum(others),
    )
    armenia = origins.pop("ARM", 0)
    pool = {o: round(v * 100) for o, v in origins.items() if round(v * 100) > 0}
    assert pool
    main = max(pool, key=pool.get)
    arm = next((r for r in d["data"] if r["partnerCode"] == 51), {})
    return pool, dict(
        arm_kg=arm.get("netWgt"),
        kg_estimated=arm.get("isNetWgtEstimated"),
        aggregated=arm.get("isAggregate"),
        year=y,
        market=k,
        world_usd=world,
        arm_usd=armenia,
        arm_reported=51 in seen,
        arm_share=armenia / world,
        eligible_usd=sum(pool.values()) / 100,
        omitted_usd=round(world - armenia - math.fsum(origins.values()), 2),
        largest_origin=main,
        largest_share=pool[main] / sum(pool.values()),
        hhi=sum((v / sum(pool.values())) ** 2 for v in pool.values()),
        count=len(pool),
        revision=d["data"][0]["classificationCode"],
    )


def cut(edges, target, bp, buyers, origins):
    # All capacities in cents times 10,000. Integer arithmetic includes quarter caps.
    g = nx.DiGraph()
    g.add_nodes_from(["S", "T"])
    for (o, k), v in sorted(edges.items()):
        g.add_edge("S", "o" + o, capacity=target * 10000 // origins)
        g.add_edge("o" + o, "b" + k, capacity=v * bp)
        g.add_edge("b" + k, "T", capacity=target * 10000 // buyers)
    return nx.minimum_cut_value(g, "S", "T", flow_func=nx.algorithms.flow.preflow_push)


def threshold(edges, target, buyers=1, origins=1):
    assert target > 0
    low, high = 0, 10001
    while low + 1 < high:
        mid = (low + high) // 2
        if cut(edges, target, mid, buyers, origins) >= target * 10000:
            high = mid
        else:
            low = mid
    return high if high <= 10000 else None


def save(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run(root, out, years):
    out.mkdir(exist_ok=True, parents=True)
    metadata = []
    markets = []
    results = []
    changes = []
    annual = {}
    for y in years:
        pool = {}
        sales = {}
        for k in sorted(REPORTERS):
            body = (root / f"{k}-{y}.json").read_bytes()
            p, m = parse(body, k, y)
            metadata.append(
                dict(url=url(REPORTERS[k], y), sha256=hashlib.sha256(body).hexdigest())
            )
            markets.append(m)
            sales[k] = round(m["arm_usd"] * 100)
            if k in DEST:
                pool.update({(o, k): v for o, v in p.items()})
        target = sum(sales[k] for k in LOST)
        annual[y] = (sales, pool)
        for omit in ["none", *DEST, "USA+GBR", "EU5"]:
            drop = {
                "none": set(),
                "USA+GBR": {"USA", "GBR"},
                "EU5": set(DEST) - {"USA", "GBR"},
            }.get(omit, {omit})
            edges = {e: v for e, v in pool.items() if e[1] not in drop}
            values = {
                name: threshold(edges, target, *rule) for name, rule in RULES.items()
            }
            assert values["open"] == (target * 10000 + sum(edges.values()) - 1) // sum(
                edges.values()
            )
            results.append(
                dict(
                    year=y,
                    excluded=omit,
                    lost_usd=target / 100,
                    other_arm_usd=sum(sales[k] for k in DEST if k not in drop) / 100,
                    incumbent_usd=sum(edges.values()) / 100,
                    edges=len(edges),
                    origins_count=len({o for o, k in edges}),
                    **values,
                )
            )
        print(results[-10], flush=True)
        if y == 2025:
            sensitivity = []
            # Last target is the exporter-side value from the archived 2025
            # 760711 response, checked separately in test_model.py.
            for label, loss in [
                ("pair", target),
                ("DEU", sales["DEU"]),
                ("BEL", sales["BEL"]),
                ("exporter_pair", 5514022872),
            ]:
                for remove in (False, True):
                    edges = {
                        e: v for e, v in pool.items() if not remove or e[1] != "USA"
                    }
                    sensitivity.append(
                        dict(
                            target=label,
                            usd=loss / 100,
                            exclude_usa=remove,
                            **{
                                name: threshold(edges, loss, *rule)
                                for name, rule in RULES.items()
                            },
                        )
                    )
            save(out / "sensitivity.csv", sensitivity)
    for y, (sales, pool) in sorted(annual.items()):
        if y - 1 not in annual:
            continue
        old, prior = annual[y - 1]
        for k in DEST:
            base = sum(v for (o, j), v in prior.items() if j == k)
            growth = sales[k] - old[k]
            changes.append(
                dict(
                    year=y,
                    market=k,
                    arm_change_usd=growth / 100,
                    prior_incumbent_usd=base / 100,
                    ratio_bp=growth * 10000 / base,
                )
            )
    save(out / "markets.csv", markets)
    save(out / "thresholds.csv", results)
    save(out / "sources.csv", metadata)
    if changes:
        save(out / "changes.csv", changes)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), range(2021, 2026))
