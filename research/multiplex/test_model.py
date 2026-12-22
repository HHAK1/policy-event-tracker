import unittest
from model import solve, finance, scenario, panel, ROOT, votes


class ModelTests(unittest.TestCase):
    def test_bottleneck(self):
        x = solve(
            {"a": 6, "b": 5},
            {("a", "d"): 6, ("b", "d"): 5},
            {"d": 8},
            {"d": (120, 0.6)},
        )
        self.assertEqual(x[:2], (11, 8))
        self.assertAlmostEqual(x[2], 0.6)

    def test_ambiguity(self):
        x = solve(
            {"a": 6},
            {("a", "d"): 6, ("a", "e"): 6},
            {"d": 6, "e": 6},
            {"d": (104, 0.4)},
        )
        self.assertEqual(x[2:], (0, 1, 6))

    def test_no_route(self):
        self.assertEqual(solve({"a": 4}, {}, {}, {}), (0, 0, None, None, 0))

    def test_ranges(self):
        rows = []
        solve({"a": 6, "b": 5}, {("a", "d"): 6, ("b", "d"): 5}, {"d": 8}, {}, rows)
        self.assertEqual(
            [(r["minimum"], r["maximum"]) for r in rows], [(3, 6), (2, 5), (8, 8)]
        )

    def test_finance(self):
        self.assertEqual(finance()[0]["min_usd"], 46943694)

    def test_counterexample(self):
        d = panel(ROOT / "offline")

        def gap(k, t, r):
            return scenario(d, 2025, "M", k, t, {}, r)["gap"]

        self.assertGreater(gap("RUS", 2021, 1), gap("CHN", 2021, 1))
        self.assertLess(gap("RUS", 2023, 0.5), gap("CHN", 2023, 0.5))

    def test_votes(self):
        self.assertEqual(votes()["ARM"][1], 1)
