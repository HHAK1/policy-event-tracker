import csv, unittest
import numpy as np
from scipy.optimize import linprog
from frontier import cuts, value, frontier, network, panel, Path


class Check(unittest.TestCase):
    def test_cut(self):
        b, w, _ = cuts(np.array([5, 6]), np.array([[2, 3], [2, 4]]), np.array([3, 5]))
        self.assertEqual(value(b, w)[0], 8)
        self.assertAlmostEqual(frontier(b, w, 8), 5)
        with self.assertRaises(ValueError):
            frontier(b, w, 9)

    def test_lp(self):
        d = panel(Path("offline"))
        path = Path(__file__).parent / "results"
        with open(path / "frontier.csv") as a, open(path / "balanced.csv") as b:
            cases = list(csv.DictReader(a))
            targets = list(csv.DictReader(b))
        self.assertEqual((len(cases), len(targets)), (30, 150))
        for case in cases:
            p, c, l, e, h = network(
                d,
                case["side"],
                case["shock"].split("+"),
                int(case["start"]),
                float(case["scale"]),
            )
            mask = (e > 0) & (h[None, :] > 0) & (l[:, None] > 0)
            i, j = np.where(mask)
            A = np.eye(len(p))[i].T
            B = np.eye(len(c))[j].T
            k = c.index(case["avoid"])
            z = np.ones(len(i))
            existing = np.array(
                [
                    (
                        sum(d[2025, x][0] * d[2025, x][1].get(country, 0) for x in p)
                        if country not in case["shock"].split("+")
                        else 0
                    )
                    for country in c
                ]
            )

            def solve(obj, cap, t=0):
                fit = linprog(
                    obj,
                    A_ub=np.vstack((A, B, -z)),
                    b_ub=np.r_[l, cap, -t],
                    bounds=list(zip(0 * z, e[i, j])),
                    method="highs",
                )
                self.assertTrue(fit.success, fit.message)
                return fit.fun

            best = -solve(-z, h)
            self.assertAlmostEqual(best, float(case["best"]), places=5)
            for row in targets:
                if any(
                    row[key] != case[key] for key in ("side", "shock", "start", "scale")
                ):
                    continue
                t = best * float(row["target_pct"]) / 100
                self.assertAlmostEqual(
                    solve(B[k], h, t), float(row["minimum_avoided_partner"]), places=5
                )
                for offset, col, extra in [
                    (existing, "whole_cap", "whole_min_extra"),
                    (0 * h, "minimum_largest_order", "balanced_min_extra"),
                    (0 * h, "cap_without_extra", None),
                ]:
                    ub = h.copy()
                    if extra is None:
                        ub[k] = 0
                    fit = linprog(
                        np.r_[0 * z, 1],
                        A_ub=np.c_[
                            np.vstack((A, B, B, -z)),
                            np.r_[0 * l, 0 * h, -np.ones(len(h)), 0],
                        ],
                        b_ub=np.r_[l, ub, -offset, -t],
                        bounds=list(zip(0 * z, e[i, j])) + [(0, None)],
                        method="highs",
                    )
                    if not row[col]:
                        self.assertEqual(fit.status, 2)
                        continue
                    self.assertTrue(fit.success)
                    self.assertAlmostEqual(fit.fun, float(row[col]), places=5)
                    if extra:
                        self.assertAlmostEqual(
                            solve(
                                B[k], np.minimum(h, np.maximum(0, fit.fun - offset)), t
                            ),
                            float(row[extra]),
                            places=5,
                        )
