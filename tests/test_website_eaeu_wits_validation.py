import csv,json,gzip,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'site'
D=json.loads((P/'eaeu-wits-validation.json').read_text())
class WitsValidation(unittest.TestCase):
 def test_panel(self):
  with gzip.open(P/'eaeu-wits-hs6-panel.csv.gz','rt') as f:r=list(csv.DictReader(f))
  self.assertEqual(len(r),48166);self.assertEqual(len({(x['year'],x['hs6']) for x in r}),len(r))
  self.assertNotIn('2022',{x['year'] for x in r});self.assertTrue(all(len(x['hs6'])==6 for x in r))
 def test_status(self):
  with (P/'eaeu-wits-freeze-validation.csv').open() as f:r=list(csv.DictReader(f))
  self.assertEqual(len(r),167);self.assertEqual(sum(x['wits2020_amended_status']=='outside_reported_range' for x in r),95)
  self.assertEqual(D['joint_original_uniform'],66);self.assertEqual(D['baseline_status']['outside_reported_range'],154)
  self.assertTrue(D['gate'].startswith('BLOCKED'))
 def test_pairs(self):
  with (P/'eaeu-wits-2019-2020.csv').open() as f:r=list(csv.DictReader(f))
  self.assertEqual(len(r),4820);self.assertEqual({x['nomenclature'] for x in r},{'H5'})
  self.assertEqual(sum(D['freeze_hs6_changes'].values()),87)
 def test_website(self):
  self.assertIn('eaeu-wits-validation.html',(P/'eaeu-amendment-audit.html').read_text())
  for n in ('eaeu-wits-validation.html','eaeu-wits-validation.js','eaeu-wits-validation.json','eaeu-wits-freeze-validation.csv','eaeu-wits-2019-2020.csv','eaeu-wits-hs6-panel.csv.gz'):
   self.assertTrue((P/n).exists());self.assertIn(n,(R/'build_site.py').read_text())
