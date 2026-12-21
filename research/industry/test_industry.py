from analysis import *
import unittest, tempfile


class Test(unittest.TestCase):
    def test_hhi(self):
        self.assertIsNone(hhi([0, 0]))
        self.assertEqual(hhi([2, 2]), 0.5)
        self.assertEqual(hhi([3, 0]), 1)

    def test_ledger(self):
        m = table(HERE / "results/markets.csv")
        self.assertAlmostEqual(m.gap.sum(), 1839586.56, places=1)
        self.assertTrue((m.usd_growth > 0).all())
        self.assertEqual((m.local_growth > 0).sum(), 8)

    def test_validation(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "test"
            r = dict(
                reporterISO="ARM",
                refYear=2025,
                flowCode="M",
                cmdCode="7601",
                partner2Code=0,
                customsCode="C00",
                motCode=0,
                partnerISO="W00",
                partnerCode=0,
                primaryValue=6,
            )
            for k in (0, 1):
                p.write_text(
                    json.dumps(
                        dict(data=[r, dict(r, partnerCode=k, primaryValue=5)], count=2)
                    )
                )
                self.assertRaises(AssertionError, flows, p, "ARM", 2025, "7601", "M")

    def test_peer(self):
        p = table(HERE / "results/peers.csv")
        self.assertEqual(len(p), 22)
        self.assertEqual(p.iloc[0].origin, "ARM")
        np.testing.assert_allclose(p.h1 - p.h0, p.change, atol=1e-8)
        l = table(HERE / "results/leave_out.csv").set_index("omit")
        self.assertEqual(l.loc["DEU", "rank"], 13)
        self.assertTrue((l.drop("DEU")["rank"] == 1).all())

    def test_fx(self):
        s = table(HERE / "results/stress.csv")
        q = s[
            (s.input_cost_share == 0.5)
            & (s.fx_change == -0.1)
            & (s.metal_change == 0.1)
        ]
        self.assertAlmostEqual(q.change_per_base_sales.iloc[0], -0.095)

    def test_wdi(self):
        x = table(HERE / "results/macro.csv")
        self.assertEqual(len(x), 180)
        self.assertEqual(len(x.drop_duplicates(["iso", "year"])), 180)
        self.assertTrue(x.query("iso=='WLD'").fx.isna().all())

    def test_periods(self):
        a = table(HERE / "results/windows.csv").query("year==2025").set_index("window")
        self.assertEqual(len(a), 5)
        self.assertTrue((a.n == 10).all())
        self.assertAlmostEqual(
            a.loc["feb_dec", "kg"], a.loc["feb_jun", "kg"] + a.loc["jul_dec", "kg"]
        )
        self.assertAlmostEqual(
            a.loc["full", "kg"], table(HERE / "results/chain.csv").eu_kg.iloc[-1]
        )

    def test_inputs(self):
        a = table(HERE / "results/chain.csv")
        self.assertTrue((a.rus_share.between(0.987, 1)).all())
        self.assertTrue(np.allclose(a.exports * a.fx, a.amd))
        self.assertTrue(np.allclose(a.exports, a.al * a.metal_equivalent))
