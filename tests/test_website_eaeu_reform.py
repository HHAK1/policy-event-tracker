import json,csv,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'site'
D=json.loads((P/'eaeu-data.json').read_text())
class EAEU(unittest.TestCase):
 def test_coverage(self):
  self.assertEqual(D['audit']['balanced'],44);self.assertEqual(D['audit']['all_classes'],201)
  self.assertEqual(D['audit']['ratio_above_one'],1)
  self.assertEqual(len(D['estimates']),108)
 def test_identity(self):
  with (P/'eaeu-panel.csv').open() as f: rows=list(csv.DictReader(f))
  self.assertEqual(len(rows),440)
  for r in rows:
   self.assertAlmostEqual(float(r['output'])-float(r['jobs']),float(r['output_per_worker']))
   if r['year']=='2012':self.assertAlmostEqual(float(r['output']),0)
 def test_result(self):
  x=next(r for r in D['estimates'] if r['year']==2019 and r['outcome']=='output' and r['model']=='pooled')
  self.assertAlmostEqual(x['beta'],-3.216647,places=5);self.assertLess(x['lo'],0);self.assertGreater(x['hi'],0)
  x=next(r for r in D['estimates'] if r['year']==2014 and r['outcome']=='output' and r['model']=='pooled');self.assertLess(x['hi'],0)
 def test_site(self):
  self.assertIn('eaeu-reform.html',(P/'reform-lab.html').read_text())
  for n in ('eaeu-reform.html','eaeu-reform.js','eaeu-data.json','eaeu-estimates.csv','eaeu-panel.csv'):
   self.assertIn(n,(R/'build_site.py').read_text());self.assertTrue((P/n).exists())
if __name__=='__main__':unittest.main()
