import csv,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'site'
D=json.loads((P/'gsp-peer-data.json').read_text())
class Counterfactual(unittest.TestCase):
 def test_gate(self):
  self.assertEqual(D['strict_products'],2437)
  self.assertFalse(any(r['reported'] for r in D['audits'] if r['sample']=='narrow'))
  self.assertFalse(any(r['sample']=='narrow' for r in D['estimates']))
 def test_result(self):
  x=next(r for r in D['estimates'] if r['peer']==417 and r['sample']=='broad' and r['scope']=='all' and r['exposure']=='treated' and r['outcome']=='peer_adjusted' and r['year']==2023)
  self.assertEqual(x['n'],49);self.assertEqual(x['clusters'],8);self.assertAlmostEqual(x['beta'],1.214618,places=5);self.assertLess(x['lo'],0);self.assertGreater(x['hi'],0)
  self.assertFalse(any(r['year']==2022 for r in D['estimates']))
  with (P/'gsp-peer-estimates.csv').open() as f:self.assertEqual(len(list(csv.DictReader(f))),len(D['estimates']))
 def test_site(self):
  self.assertIn('gsp-counterfactual.html',(P/'reform-lab.html').read_text())
  for n in ('gsp-counterfactual.html','gsp-counterfactual.js','gsp-peer-data.json','gsp-peer-estimates.csv'):
   self.assertIn(n,(R/'build_site.py').read_text());self.assertTrue((P/n).exists())
if __name__=='__main__':unittest.main()
