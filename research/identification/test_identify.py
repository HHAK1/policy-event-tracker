from identify import *
import unittest, tempfile, hashlib


class Identification(unittest.TestCase):
    def test_source(self):
        self.assertEqual(
            hashlib.sha256(DATA.read_bytes()).hexdigest(),
            "7f06d482f29ace6c3f92d867ec54eac90a91c00f4940188566a14224ffd45153",
        )
        g, L = growth(panel())
        self.assertEqual(L.shape, (9, 11))
        self.assertEqual(list(L[-2:, 0]), [19603052, 16501570])

    def test_missing(self):
        d = panel()
        d["AM"][2025, 2] = (np.nan, 1)
        with self.assertRaises(ValueError):
            growth(d)

    def test_known_shift(self):
        x = np.array([0.02, -0.01, 0.3, 0.04])
        g = np.column_stack([x, x, x, x, x])
        g[-1, 0] += np.log(1.2)
        eps, l, h, *_ = solve(g)
        self.assertAlmostEqual(eps, 0)
        for t in (l, h):
            self.assertAlmostEqual(pct(t), 20)

    def test_infeasible(self):
        with self.assertRaises(ValueError):
            solve(np.zeros((3, 3)), 0.3)

    def test_post_outcome_invariance(self):
        g, _ = growth(panel())
        old = solve(g)
        g[-1, 0] -= 0.12
        new = solve(g)
        np.testing.assert_allclose(old[5], new[5])
        self.assertAlmostEqual(old[1] - new[1], 0.12)

    def test_certificates(self):
        data = panel()
        g, _ = growth(data)
        with (BASE / "results/specifications.csv").open() as f:
            a = {r["spec"]: r for r in csv.DictReader(f)}
        with (BASE / "results/weights.csv").open() as f:
            for r in csv.DictReader(f):
                k = r["spec"]
                if not k.startswith(("cap", "zero", "prior", "placebo")):
                    continue
                G = g[: int(k[-4:]) - 2017] if k.startswith("placebo") else g
                w = np.array([float(r[i]) for i in list(data)[1:]])
                self.assertAlmostEqual(sum(w), 1)
                self.assertTrue(min(w) >= 0 and max(w) <= float(a[k]["cap"]) + 1e-8)
                err = G[:, 0] - G[:, 1:] @ w
                self.assertLessEqual(
                    max(abs(err[:-1])), float(a[k]["tolerance"]) + 1e-7
                )
                self.assertAlmostEqual(
                    pct(err[-1]), float(a[k].get(r["side"], 0)), places=5
                )
        self.assertLess(float(a["placebo_2024"]["high"]), 0)
        self.assertGreater(float(a["cap0.3_extra0"]["low"]), 0)
        self.assertLess(float(a["drop_MY"]["high"]), 0)

    def test_monotonicity(self):
        g, _ = growth(panel())
        _, l, h, *_ = solve(g)
        for s in (0.01, 0.02, 0.05, 0.1):
            _, a, b, *_ = solve(g, extra=s)
            self.assertLessEqual(a, l + 1e-8)
            self.assertGreaterEqual(b, h - 1e-8)
            l, h = a, b

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as d:
            run(Path(d))
            for p in (BASE / "results").glob("*.csv"):
                self.assertEqual((Path(d) / p.name).read_bytes(), p.read_bytes())
