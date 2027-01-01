import csv,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'site'
D=json.loads((P/'reform-data.json').read_text())
class ReformLab(unittest.TestCase):
 def test_reference_and_scope(self):
  a=D['audit'];self.assertEqual(a['primary_eligible'],189);self.assertEqual(a['broad_eligible'],737);self.assertEqual(a['quantity_all_years_mixed_chapter'],4)
  x=next(r for r in D['estimates'] if r['outcome']=='broad_value' and r['sample']=='all' and r['exposure']=='treated' and r['year']==2024)
  self.assertEqual(x['n'],249);self.assertEqual(x['clusters'],22);self.assertAlmostEqual(x['beta'],.079829,places=5);self.assertLess(x['lo'],0);self.assertGreater(x['hi'],0)
  self.assertTrue(all(not r['reported'] for r in a['quantity_pairwise'] if r['year']>=2022))
  self.assertFalse(any(r['year']>=2022 and r['outcome'].startswith('log_') for r in D['estimates']))
 def test_estimates(self):
  keys={(r['sample'],r['outcome'],r['exposure'],r['year']) for r in D['estimates']};self.assertEqual(len(keys),len(D['estimates']))
  with (P/'reform-estimates.csv').open() as f:self.assertEqual(len(list(csv.DictReader(f))),len(keys))
 def test_site(self):
  b=(R/'build_site.py').read_text()
  for f in ('reform-lab.html','reform-lab.js','reform-lab.css','reform-data.json','reform-estimates.csv'):self.assertIn(f,b);self.assertTrue((P/f).exists())
  self.assertIn('reform-lab.html',(P/'workspace.js').read_text());self.assertIn('Inconclusive causal evidence',(P/'reform-lab.html').read_text())
if __name__=='__main__':unittest.main()
