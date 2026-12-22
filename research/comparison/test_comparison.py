"""Independent primal linear programmes for proportional recovery and supplier caps."""

from run import ROOT, load, build, CORE, FULL, evaluate
from scipy.optimize import linprog
import csv, unittest
import numpy as np


def verify(g, focus, target_rate, absolute=False):
    p, c, l, e, h = g
    i, j = np.where((e > 0) & (h > 0) & (l[:, None] > 0))
    A = np.eye(len(p))[i].T
    B = np.eye(len(c))[j].T
    edges = [(0, v) for v in e[i, j]]
    cap = np.c_[B, -np.ones(len(h))]
    Z = np.c_[B, np.zeros(len(h))]
    z = np.zeros(len(i))
    k = B[c.index(focus)] if focus in c else z
    r = linprog(
        np.r_[z, -1],
        A_ub=Z,
        b_ub=h,
        A_eq=np.c_[A, -l],
        b_eq=0 * l,
        bounds=edges + [(0, 1)],
        method="highs",
    )
    assert r.success, r.message
    frac = -r.fun
    demand = l * (1 if absolute else frac) * target_rate
    a = linprog(
        np.r_[z, 1],
        A_ub=np.vstack((Z, cap)),
        b_ub=np.r_[h, 0 * h],
        A_eq=np.c_[A, 0 * l],
        b_eq=demand,
        bounds=edges + [(0, None)],
        method="highs",
    )
    assert a.success, a.message

    def minimum(C):
        sol = linprog(
            k,
            A_ub=B,
            b_ub=np.minimum(h, C),
            A_eq=A,
            b_eq=demand,
            bounds=edges,
            method="highs",
        )
        assert sol.success, sol.message
        return sol.fun

    return np.array(
        [
            frac,
            a.fun,
            minimum(max(h)),
            minimum(a.fun),
            minimum(a.fun * 1.05),
            minimum(a.fun * 1.10),
        ]
    )


class Tests(unittest.TestCase):
    def test_bottleneck(self):
        g = (
            ["A", "B"],
            ["x", "y"],
            np.array([9.0, 1.0]),
            np.array([[1.0, 2.0], [1.0, 1.0]]),
            np.array([3.0, 3.0]),
        )
        r = evaluate(g, "x", 0.9)
        self.assertAlmostEqual(r["max_fraction"], 1 / 3)
        self.assertAlmostEqual(r["flexible_max"], 4)
        with self.assertRaises(ValueError):
            evaluate(g, "x", 0.5, True)

    def test_tied_suppliers(self):
        g = (
            ["A"],
            ["x", "y"],
            np.array([10.0]),
            np.array([[10.0, 10.0]]),
            np.array([10.0, 10.0]),
        )
        r = evaluate(g, "x", 1)
        self.assertAlmostEqual(r["free_min"], 0)
        self.assertAlmostEqual(r["balanced_min"], 5)
        self.assertEqual(r["tied"], 2)

    def test_all(self):
        with open(ROOT / "results/scenarios.csv") as f:
            rows = list(csv.DictReader(f))
        self.assertTrue(rows)
        for row in rows:
            d = load(ROOT / "inputs", row["reporter"])
            g = build(
                d,
                CORE if row["basket"] == "core" else FULL,
                int(row["year"]),
                int(row["start"]),
                float(row["scale"]),
                row["shock"],
            )
            expected = verify(g, row["focus"], float(row["rate"]))
            got = [
                float(row[k])
                for k in (
                    "max_fraction",
                    "cap",
                    "free_min",
                    "balanced_min",
                    "slack5",
                    "slack10",
                )
            ]
            np.testing.assert_allclose(got, expected, rtol=0, atol=2e-6)

    def test_equal(self):
        with open(ROOT / "results/common.csv") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            y = int(r["year"])
            f = float(r["fraction"])
            g = build(load(ROOT / "inputs", r["reporter"]), CORE, y, y - 2, 1, "CHN")
            if int(r["feasible"]):
                v = verify(g, "RUS", f, True)
                self.assertAlmostEqual(
                    float(r["increase_pct"]),
                    100 * (v[3] - v[2]) / (f * g[2].sum()),
                    places=5,
                )
            else:
                self.assertLess(verify(g, "RUS", 0.9)[0], f)
