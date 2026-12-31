import json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'site/full-demand-data.json').read_text())
class FullDemand(unittest.TestCase):
 def test_archive(self):
  self.assertEqual(len(D['scans']),4)
  self.assertEqual(sum(r['full_rows'] for r in D['scans']),44179542)
  for r in D['scans']:
   self.assertEqual(r['fixed_pairs'],8415)
   self.assertEqual(len(r['compressed_sha256']),64)
   self.assertEqual(len(r['zip_crc32']),8)
 def test_coverage(self):
  for r in D['audit']:
   self.assertLessEqual(r['covered_pairs'],r['eligible_pairs'])
   self.assertAlmostEqual(r['covered_mass']/r['eligible_mass'],r['coverage'])
  a=[r for r in D['audit'] if r['mapping']=='consensus' and r['scheme']=='external7_no_russia' and r['mode']=='value_positive']
  self.assertEqual(len(a),3)
  self.assertTrue(all(r['coverage']>.97 for r in a))
  self.assertTrue(all(r['coverage']>r['old_coverage'] for r in a))
 def test_results(self):
  q=[r for r in D['estimates'] if r['mapping']=='consensus' and r['scheme']=='external7_no_russia' and r['mode']=='value_positive' and r['threshold']==.7 and r['outcome']=='real_next' and not r['adjusted']][0]
  self.assertAlmostEqual(q['beta'],-.283410,places=5)
  self.assertEqual(q['n'],60)
  self.assertLess(q['lo'],0);self.assertGreater(q['hi'],0)
  self.assertTrue(all(r['outcome_end']==r['shock_end']+2 for r in D['primary']))
 def test_build(self):
  s=(R/'build_site.py').read_text()
  for f in ('full-demand.js','full-demand-data.json','full-demand-panel.csv'):
   self.assertIn(f,s);self.assertTrue((R/'site'/f).exists())
  self.assertIn('id="full-demand-panel"',(R/'site/business-structure.html').read_text())
if __name__=='__main__':unittest.main()
