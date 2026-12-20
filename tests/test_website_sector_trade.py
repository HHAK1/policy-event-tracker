import unittest, json, math
from sector_trade import read, verify, build, compile_response, PRODUCTS, YEARS, DETAIL_YEARS
from trade_network import read as read_trade
from un_vote_research import read as read_votes
from geopolitical_regimes import TRADE_PATH,VOTE_PATH

class SectorTrade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p=read()
    def assert_tree_close(self,a,b):
        if isinstance(a,dict):
            self.assertEqual(set(a),set(b))
            for k in a:self.assert_tree_close(a[k],b[k])
        elif isinstance(a,list):
            self.assertEqual(len(a),len(b))
            for x,y in zip(a,b):self.assert_tree_close(x,y)
        elif isinstance(a,float):self.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-9),(a,b))
        else:self.assertEqual(a,b)
    def test_lineage_and_recompute(self):
        self.assertTrue(verify(self.p))
        p=build(self.p['raw'],read_trade(TRADE_PATH),read_votes(VOTE_PATH))
        self.assert_tree_close(self.p['aggregate'],p['aggregate'])
        self.assert_tree_close(self.p['changes'],p['changes'])
        self.assert_tree_close(self.p['detail'],p['detail'])
    def test_key_2024_results(self):
        i=self.p['aggregate']['M'][-2];e=self.p['aggregate']['X'][-2]
        self.assertEqual(i['year'],2024)
        self.assertAlmostEqual(i['russia_share'],.5499,places=4)
        self.assertAlmostEqual(i['rest_russia_share'],.2380,places=4)
        self.assertAlmostEqual(e['rest_russia_share'],.5473,places=4)
        d=self.p['changes']['M'][-2]
        self.assertAlmostEqual(d['mix'],.14544089763467752,places=8)
        g=self.p['detail']['7108']['years']['2024']['M']
        self.assertAlmostEqual(g['russia_share'],.9920303033910974,places=8)
    def test_capped_rejected(self):
        with self.assertRaises(ValueError):compile_response(2024,'71',json.dumps({'data':[{}]*500,'count':500}).encode())
    def test_chapter_separation(self):
        self.assertEqual(sum(len(x)==2 for x in PRODUCTS),8)
        self.assertEqual(sum(len(x)==4 for x in PRODUCTS),5)
        self.assertEqual(len(self.p['raw']),len(YEARS))
