import unittest, math
from political_economy import read, verify, decompose, compile_exposure
from geopolitical_regimes import VOTE_PATH, TRADE_PATH
from un_vote_research import read as read_votes
from trade_network import read as read_trade

class PoliticalEconomy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.report=read()
    def test_lineage_and_identities(self):
        self.assertTrue(verify(self.report))
    def test_decomp_toy(self):
        mix,behavior=decompose([.6,.4],[.4,.6],[.1,.9],[.3,.7])
        self.assertAlmostEqual(sum(mix)+sum(behavior),.4*.3+.6*.7-(.6*.1+.4*.9))
    def test_exposure_recomputes(self):
        other=compile_exposure(read_votes(VOTE_PATH),read_trade(TRADE_PATH))
        self.assertEqual(self.report['exposure'],other)
    def test_key_2024_results(self):
        flows=self.report['exposure']['flows']
        self.assertEqual(len(flows['imports']['cohort']),97)
        self.assertEqual(len(flows['exports']['cohort']),55)
        i=flows['imports']['annual'][-2]; self.assertEqual(i['top'][0][0],'RUS')
        self.assertAlmostEqual(i['top'][0][1],.549902859)
        d=flows['imports']['changes'][-2];self.assertAlmostEqual(d['mix'],-.055693091)
        self.assertAlmostEqual(d['behavior'],.001612328)
        self.assertAlmostEqual(flows['exports']['changes'][-2]['mix'],.024779608)
    def test_synthetic_window_and_weights(self):
        s=self.report['counterfactual']; self.assertEqual(s['validation'],[2015,2017]); self.assertEqual(s['pre_end'],2017)
        for v in s['specs'].values():
            self.assertAlmostEqual(v['gap_2025_pct'],100*math.expm1(v['gap'][-1]),places=6)
        self.assertLess(s['specs']['all']['validation_rmse'],s['specs']['all']['validation_equal_rmse'])
        self.assertGreater(s['specs']['restricted']['validation_rmse'],s['specs']['all']['validation_rmse'])
