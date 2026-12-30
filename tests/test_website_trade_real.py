import json,csv,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'site/trade-real-data.json').read_text())
class TradeReal(unittest.TestCase):
 def test_source_and_timing(self):
  self.assertEqual(len(D['audit']),2)
  self.assertAlmostEqual(D['audit'][0]['industrial_mapped_usd_thousand']/D['audit'][0]['baseline_total_usd_thousand'],.8993,places=4)
  self.assertEqual(len(D['primary']),24)
  for r in D['primary']:
   self.assertEqual(r['outcome_end'],r['shock_end']+2)
   self.assertGreaterEqual(r['coverage'],.7)
   self.assertGreaterEqual(r['base_usd_thousand'],100)
  self.assertEqual(len({(r['division'],r['shock_end']) for r in D['primary']}),24)
 def test_estimates_and_holdout(self):
  x=next(r for r in D['estimates'] if r['mapping']=='consensus' and r['scheme']=='external7_no_russia' and r['threshold']==.7 and r['outcome']=='real_next')
  self.assertAlmostEqual(x['beta'],-.59823465,places=5)
  self.assertEqual(x['divisions'],8)
  for r in D['estimates']:self.assertLessEqual(r['lo'],r['beta']);self.assertGreaterEqual(r['hi'],r['beta'])
  for r in D['holdout']:self.assertGreater(r['n'],4);self.assertGreaterEqual(r['rmse_baseline'],0)
  self.assertEqual(len(D['leaveout']),16)
 def test_build(self):
  html=(R/'site/business-structure.html').read_text()
  self.assertIn('id="trade-real-panel"',html)
  for f in ('trade-real.js','trade-real-data.json','trade-real-panel.csv'):
   self.assertTrue((R/'site'/f).exists())
   self.assertIn(f,(R/'build_site.py').read_text())
if __name__=='__main__':unittest.main()
