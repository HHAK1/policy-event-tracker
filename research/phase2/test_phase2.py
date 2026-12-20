import unittest,sys,json
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,str(Path(__file__).parent))
from estimate_japan import fit,prepare
from secondary import solve,forecast,load
class TestPhase2(unittest.TestCase):
    def test_fe_known_coefficient(self):
        rng=np.random.default_rng(42);rows=[]
        for i in range(9):
            for p in range(4):
                e=rng.uniform(.01,.5)
                for y in range(2006,2016):
                    log_y=i*.3+p*.12+((i+y)%5)*.1+((p+y)%4)*.2+e*10*(-.2 if y==2011 else 0)+rng.normal(0,.0001)
                    rows.append(dict(country=str(i),product=str(p),cell=f'{i}_{p}',year=y,exp=e,world=np.exp(log_y)))
        r=fit(pd.DataFrame(rows))
        self.assertEqual(r['status'],'estimated')
        self.assertAlmostEqual(next(z['beta'] for z in r['coefs'] if z['year']==2011),-.2,places=3)
    def test_stop(self):
        self.assertEqual(fit(pd.DataFrame())['status'],'abandoned')
    def test_missing_partner_not_zero(self):
        rows=[dict(year=y,reporter=51,product='8703',partner=0,flow='M',value=10,qty=None,qty_unit_abbr=None,estimated_qty=None) for y in [2003,2004,2005]]
        d={'countries':{'ARM':51},'products':['8703'],'queries':[{'status':'retained','rows':rows}]}
        p,c=prepare(d);self.assertEqual(c['base_cells'],0);self.assertTrue(p.exp.isna().all())
    def test_lp_monotonic(self):
        d=load(Path('data'),'sector_trade')
        for b in ['industry','essentials']:
            self.assertLessEqual(solve(d,b,.11)['gap'],solve(d,b,.1)['gap']+1e-8)
        self.assertLess(solve(d,'essentials',relax_product='1001',relax=.01)['gap'],solve(d,'essentials')['gap'])
    def test_holdout(self):
        d=load(Path('data'),'sector_trade'); r,e,a=forecast(d)
        # 2025 outcomes must not affect 2024 calibration / forecasts.
        for p in d['detail']:
            for row in d['detail'][p]['years']['2025']['M']['rows']:row[2]*=10
        r2,e2,a2=forecast(d)
        self.assertEqual([x for x in r if x['test_year']==2024],[x for x in r2 if x['test_year']==2024])
        self.assertEqual([x for x in e if x['test_year']==2024],[x for x in e2 if x['test_year']==2024])
if __name__=='__main__':unittest.main()
