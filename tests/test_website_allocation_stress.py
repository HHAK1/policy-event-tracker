import json,unittest,csv
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'site/allocation-stress-data.json').read_text())
class AllocationStress(unittest.TestCase):
 def test_validated_bounds_and_priorities(self):
  count=0
  for y in D['years'].values():
   for p in y['scenarios'].values():
    for h,s in p.items():
     count+=3
     for r in s.values():
      for k in ('gva','domestic','exports','output'):self.assertTrue(-1e-4<=r[k]<=100.0001)
      self.assertEqual(len(r['top_sectors']),5)
     self.assertGreaterEqual(s['gva']['gva']+1e-4,max(s['domestic']['gva'],s['uniform']['gva']))
     self.assertGreaterEqual(s['domestic']['domestic']+1e-4,max(s['gva']['domestic'],s['uniform']['domestic']))
     self.assertAlmostEqual(s['uniform']['gva'],100-int(h),places=3)
  self.assertEqual(count,1287)
 def test_2025_reference(self):
  s=D['years']['2025']['scenarios']['all']['20']
  self.assertAlmostEqual(s['gva']['gva'],85.16598,places=4)
  self.assertAlmostEqual(s['gva']['null_gva'],85.12154,places=4)
  self.assertAlmostEqual(s['domestic']['exports'],52.15254,places=4)
 def test_files(self):
  with (R/'site/allocation-stress.csv').open() as f:self.assertEqual(len(list(csv.DictReader(f))),1287)
  for n in ('allocation-stress.js','allocation-stress-data.json','allocation-stress.csv'):
   self.assertIn(n,(R/'build_site.py').read_text())
  self.assertIn('id="allocation-stress-panel"',(R/'site/business-structure.html').read_text())
if __name__=='__main__':unittest.main()
