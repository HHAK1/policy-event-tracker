from study import BASE, compare, bounds, read
import unittest
import networkx as nx


def transport(loss, gain, total, sign):
    g = nx.DiGraph()
    for i, v in enumerate([loss, total - loss]):
        g.add_node("l" + str(i), demand=-v)
    for j, w in enumerate([gain, total - gain]):
        g.add_node("g" + str(j), demand=w)
        for i in range(2):
            g.add_edge("l" + str(i), "g" + str(j), weight=sign if i == j == 0 else 0)
    return nx.min_cost_flow(g)["l0"]["g0"]


class Checks(unittest.TestCase):
    def test_bounds(self):
        for loss in range(11):
            for gain in range(11):
                self.assertEqual(
                    bounds(loss, gain, 10),
                    (transport(loss, gain, 10, 1), transport(loss, gain, 10, -1)),
                )

    def test_fixed_shares(self):
        a = {1: ("A", 1), 2: ("B", 3)}
        b = {1: ("A", 3), 2: ("B", 9)}
        self.assertAlmostEqual(compare(a, b)[1]["gap"], 0)
        self.assertAlmostEqual(compare(a, b)[2]["scale"], 6)

    def test_entry_exit(self):
        r = compare({1: ("A", 2)}, {2: ("B", 3)})
        self.assertEqual((r[1]["gap"], r[2]["gap"]), (-3, 3))

    def test_ledger(self):
        ms = read(BASE / "results/markets.csv")
        self.assertEqual(len(ms), 36)
        for r in ms:
            self.assertAlmostEqual(
                float(r["new"]) - float(r["old"]),
                float(r["scale"]) + float(r["symmetric"]),
                places=4,
            )
        for r in read(BASE / "results/summary.csv"):
            self.assertAlmostEqual(
                float(r["new"]) - float(r["constant_share"]), float(r["gap"]), places=4
            )
        for r in read(BASE / "results/matches.csv"):
            self.assertLessEqual(float(r["min_match"]), float(r["max_match"]) + 1e-5)
        t = [r for r in read(BASE / "results/matches.csv") if r["year"] == "2025"]
        self.assertEqual(len(t), 166)
        self.assertTrue(all(float(r["min_match"]) == 0 for r in t))

    def test_lookups(self):
        old = read(BASE / "../buyers/results/markets.csv")
        for r in read(BASE / "results/markets.csv"):
            (base,) = [
                v
                for v in old
                if v["market"] == r["market"] and int(v["year"]) == int(r["year"]) - 1
            ]
            (new,) = [
                v for v in old if v["market"] == r["market"] and v["year"] == r["year"]
            ]
            self.assertAlmostEqual(
                float(r["gap"]),
                float(new["arm_usd"])
                - float(base["arm_share"]) * float(new["world_usd"]),
                delta=0.05,
            )
