import unittest, subprocess
from pathlib import Path
import numpy as np
from geopolitical_regimes import (read, verify, compile_report, pairwise, partition, scan,
    adjusted_rand, matched_titles, VOTE_PATH, TRADE_PATH)
from un_vote_research import read as read_votes
from trade_network import read as read_trade

ROOT=Path(__file__).resolve().parents[1]
class RegimeTests(unittest.TestCase):
    def test_pairwise_complete_nominal_kappa(self):
        # 6 shared ballots; same 4, expected 14/36. Two extra missing cases excluded.
        mat=np.array([list(x) for x in ('YY','YY','NN','AA','YN','NY','YX','-A')])
        k,n=pairwise(mat,6)
        self.assertEqual(n[0,1],6)
        # 3Y,2N,1A in each margin -> 14/36.
        self.assertAlmostEqual(k[0,1],(4/6-14/36)/(1-14/36))
        self.assertTrue(np.isnan(pairwise(mat,7)[0][0,1]))
        self.assertTrue(np.isnan(pairwise(np.array([list('YY')]*25),20)[0][0,1]))
    def test_greedy_two_disjoint_triangles(self):
        w=np.zeros((6,6))
        for i in (0,3):w[i:i+3,i:i+3]=1-np.eye(3)
        labels,q=partition(w)
        self.assertEqual(labels.tolist(),[0,0,0,1,1,1])
        self.assertAlmostEqual(q,.5)
        self.assertEqual(adjusted_rand([0,0,1,1],[9,9,4,4]),1)
        self.assertAlmostEqual(adjusted_rand([0,0,1,1],[0,1,0,1]),-.5)
        labels,q=partition(np.zeros((3,3)));self.assertIsNone(q);self.assertEqual(len(set(labels)),3)
    def test_known_split(self):
        x=np.array([[0,1]]*4+[[1,0]]*4)
        s=scan(x,list(range(2000,2008)),3)
        self.assertEqual(s['best'],{'year':2004,'reduction':1.})
        self.assertIsNone(scan(np.ones((8,2)),list(range(2008,2016)),3)['best'])
    def test_title_matching(self):
        def row(t):return [None,None,None,t]
        a=[row('A'),row('B'),row('C'),row('C')]
        b=[row(' a  '),row('C'),row('D')]
        self.assertEqual(matched_titles([a,b]),['a'])
    def test_frozen_results(self):
        p=read()
        self.assertTrue(verify(p));self.assertEqual(len(p['titles']),22);self.assertEqual(len(p['cohort']),117)
        self.assertEqual(p['series']['trade']['scans']['4']['best']['year'],2022)
        self.assertEqual(p['series']['broad']['scans']['4']['best']['year'],2012)
        self.assertEqual(p['series']['matched']['scans']['4']['best']['year'],2012)
        self.assertEqual(p,compile_report(read_votes(VOTE_PATH),read_trade(TRADE_PATH)))
    def test_wiring(self):
        self.assertIn('geopolitical-regimes-ui.js',(ROOT/'site/index.html').read_text())
        self.assertIn("case 'regimes'",(ROOT/'site/political-map.js').read_text())
        subprocess.run(['node','--check',str(ROOT/'site/geopolitical-regimes-ui.js')],check=True)
        subprocess.run(['node',str(ROOT/'tests/test_geopolitical_regimes_ui.cjs')],check=True)
