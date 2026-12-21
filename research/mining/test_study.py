import unittest, tempfile, itertools, csv
from study import BASE, run, bounds
from pathlib import Path


class Test(unittest.TestCase):
    def test_bounds(self):
        for t in range(1, 10):
            for a, b in itertools.product(range(t + 1), repeat=2):
                valid = [
                    x for x in range(t + 1) if min(a - x, b - x, t - a - b + x) >= 0
                ]
                self.assertEqual(bounds(t, a, b), (min(valid), max(valid)))
        with self.assertRaises(ValueError):
            bounds(5, 6, 1)

    def test_replication(self):
        with tempfile.TemporaryDirectory() as d:
            run(Path(d))
            for f in ("results.csv", "mix.csv"):
                self.assertEqual((Path(d) / f).read_bytes(), (BASE / f).read_bytes())

    def test_royalties(self):
        with (BASE / "results.csv").open() as f:
            a, b, c = list(csv.DictReader(f))
        self.assertAlmostEqual(float(a["gap_m"]), -46.91, 2)
        for r in b, c:
            self.assertLess(abs(float(r["gap_m"])), 0.05)
        self.assertGreater(float(c["charge"]), float(b["charge"]))
        self.assertLess(float(c["implied"]), float(b["implied"]))

    def test_mix(self):
        with (BASE / "mix.csv").open() as f:
            m = list(csv.DictReader(f))
        self.assertEqual(sum(float(r["change"]) for r in m), 278777847 - 279882341)
        for r in m:
            self.assertAlmostEqual(
                float(r["volume"]) + float(r["unit_value"]) + float(r["unallocated"]),
                float(r["change"]),
            )

    def test_comparatives(self):
        self.assertEqual(54591021 - 38904367, 53434298 - 37747644)
        self.assertEqual(51000000 - 44625050, 25374798 - 18999848)
