import unittest
from model import *


def exhaustive(edges, target, bp, a, b):
    # Enumerate destination partitions, then minimize for each origin analytically.
    # This independent certificate needs no graph library.
    dest = sorted({d for _, d in edges})
    supply = {o for o, _ in edges}
    best = float("inf")
    for mask in range(1 << len(dest)):
        left = {d for i, d in enumerate(dest) if mask & (1 << i)}
        caps = {o: 0 for o in supply}
        for (o, d), v in edges.items():
            if d not in left:
                caps[o] += v * bp
        best = min(
            best,
            len(left) * (target * 10000 // a)
            + sum(min(target * 10000 // b, v) for v in caps.values()),
        )
    return best


class Model(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual(threshold({("A", "X"): 3}, 1), 3334)
        self.assertIsNone(threshold({("A", "X"): 1}, 2))
        self.assertEqual(threshold({("A", "X"): 1}, 1), 10000)

    def test_binding_caps(self):
        e = {("A", "X"): 80, ("A", "Y"): 20, ("B", "X"): 20}
        self.assertEqual(threshold(e, 40), 3334)
        self.assertEqual(threshold(e, 40, 2, 2), 10000)
        self.assertIsNone(threshold(e, 40, 4, 1))
        self.assertIsNone(threshold(e, 40, 1, 4))

    def test_origin_and_destination_distinct(self):
        e = {("A", "B"): 90, ("B", "A"): 10}
        self.assertEqual(threshold(e, 20, 2, 2), 10000)

    def test_min_cut(self):
        edges = {("A", "Y"): 150, ("B", "X"): 240, ("C", "Z"): 90, ("A", "Z"): 99}
        for bp in (0, 100, 7750, 10000):
            for a, b in RULES.values():
                self.assertEqual(
                    cut(edges, 60, bp, a, b), exhaustive(edges, 60, bp, a, b)
                )


def audit(root, results, arm):
    with (results / "thresholds.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 50
    for y in range(2021, 2026):
        edges = {}
        for k in DEST:
            pool, _ = parse((root / f"{k}-{y}.json").read_bytes(), k, y)
            edges.update({(o, k): v for o, v in pool.items()})
        for row in rows:
            if row["year"] != str(y):
                continue
            omit = row["excluded"]
            drop = {
                "none": set(),
                "USA+GBR": {"USA", "GBR"},
                "EU5": set(DEST) - {"USA", "GBR"},
            }.get(omit, {omit})
            e = {edge: v for edge, v in edges.items() if edge[1] not in drop}
            t = round(float(row["lost_usd"]) * 100)
            for name, (a, b) in RULES.items():
                if row[name]:
                    bp = int(row[name])
                    assert (
                        exhaustive(e, t, bp - 1, a, b)
                        < t * 10000
                        <= exhaustive(e, t, bp, a, b)
                    )
                else:
                    assert exhaustive(e, t, 10000, a, b) < t * 10000
    body = (arm / "760711-2025.json").read_bytes()
    with (Path(__file__).parent / "../markets/results/sources.csv").open() as f:
        if hashlib.sha256(body).hexdigest() not in {
            r["sha256"] for r in csv.DictReader(f)
        }:
            print("Exporter response hash differs. Verify source vintage.")
    assert (
        round(
            sum(
                r["primaryValue"]
                for r in json.loads(body)["data"]
                if r["partnerISO"] in LOST
            )
            * 100
        )
        == 5514022872
    )
    raw = json.loads((root / "DEU-2025.json").read_bytes())
    raw["data"].append(raw["data"][0])
    raw["count"] += 1
    try:
        parse(json.dumps(raw), "DEU", 2025)
    except AssertionError:
        pass
    else:
        raise AssertionError("duplicate accepted")
    print("PASS: 200 independent cut checks, exporter target, duplicate rejection")


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:]))
