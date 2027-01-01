import csv,json,unittest
from pathlib import Path
from decimal import Decimal
R=Path(__file__).resolve().parents[1];P=R/'site'
D=json.loads((P/'eaeu-amendment-continuation.json').read_text())
def csvrows(n):
 with (P/n).open() as f:return list(csv.DictReader(f))
class Continuation(unittest.TestCase):
 def test_events(self):
  r=csvrows('eaeu-amendment-events.csv')
  self.assertEqual(len(r),27);self.assertEqual(len({x['decision'] for x in r}),27)
  self.assertEqual(sum(x['body']=='Board' for x in r),15)
  self.assertEqual(sum(x['timing_status']=='retroactive' for x in r),4)
  c=next(x for x in r if x['decision']=='16sr0152')
  self.assertEqual((c['entry'],c['application'],c['timing_status']),('2017-03-13','2017-01-01','conflicting dates'))
 def test_freeze(self):
  r=csvrows('eaeu-freeze-lines.csv')
  self.assertEqual(len(r),167)
  self.assertTrue(all(Decimal(x['amended_vs_original_2019_pp'])==0 for x in r))
  self.assertEqual(sum(Decimal(x['planned_change_pp'])>0 for x in r),154)
  self.assertEqual(sum(c['comparable'] for c in D['chapters']),167)
  self.assertTrue(D['gate'].startswith('BLOCKED'))
 def test_examples(self):
  r=csvrows('eaeu-selected-legal-rates.csv');self.assertEqual(len(r),5)
  self.assertEqual(len({x['code'] for x in r}),3)
  c=csvrows('eaeu-selected-code-crosswalk.csv');self.assertEqual(len(c),14)
  self.assertTrue(all(not x['allocation_weight'] for x in c))
 def test_site(self):
  for f in ('eaeu-amendment-continuation.js','eaeu-amendment-continuation.json','eaeu-amendment-events.csv','eaeu-freeze-lines.csv','eaeu-selected-legal-rates.csv','eaeu-selected-code-crosswalk.csv'):
   self.assertTrue((P/f).exists());self.assertIn(f,(R/'build_site.py').read_text())
