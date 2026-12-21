import unittest, tempfile, csv, itertools
from evaluate import *
from rollout import assess, screen


class Tests(unittest.TestCase):
    def test_components(self):
        self.assertEqual(
            screen(list("ABCD"), [("A", "B"), ("C", "B")]), [["A", "B", "C"], ["D"]]
        )
        with self.assertRaises(ValueError):
            screen(["A"], [("A", "B")])

    def test_resolution(self):
        for k in (4, 5, 6, 8, 12):
            self.assertEqual(exact(np.ones(k), signs(k))[0], 2 / 2**k)

    def test_enumeration(self):
        d = np.array([0.3, -0.6, 0.2, 0.1, 0.2, -0.4])
        p = np.mean(abs(signs(6) @ d) >= abs(d.sum()) - 1e-10)
        self.assertEqual(p, exact(d, signs(6))[0])

    def test_assignment(self):
        rows = [
            dict(
                unit=f"{i}{t}",
                pair=str(i),
                assignment=t,
                before_dry_t=100,
                before_hours=10,
                after_dry_t=110 if t == "early" else 100,
                after_hours=10,
            )
            for i in range(6)
            for t in ("early", "late")
        ]
        self.assertAlmostEqual(assess(rows, [])["relative_pct"], 10)
        with self.assertRaises(ValueError):
            assess(rows, [("0early", "1late")])
        with self.assertRaises(ValueError):
            assess(rows[:-1], [])
        rows[0]["after_dry_t"] = 0
        with self.assertRaises(ValueError):
            assess(rows, [])

    def test_bridge(self):
        with (ROOT / "results/bridge.csv").open() as f:
            for r in csv.DictReader(f):
                self.assertAlmostEqual(
                    float(r["scale"]) + float(r["ratio"]), float(r["change"])
                )

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as d:
            run(Path(d))
            for p in (ROOT / "results").glob("*.csv"):
                self.assertEqual((Path(d) / p.name).read_bytes(), p.read_bytes())
