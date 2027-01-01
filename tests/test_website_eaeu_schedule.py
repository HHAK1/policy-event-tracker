import csv,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'site'
class TariffSchedule(unittest.TestCase):
 def test_rates(self):
  with (P/'eaeu-schedule.csv').open() as f: rows=list(csv.DictReader(f))
  self.assertEqual(len(rows),770);self.assertEqual(len({r['code'] for r in rows}),770)
  for r in rows:
   y=int(r['cct_first_year']);self.assertEqual(r[str(y)],'CCT')
   self.assertTrue(all(r[str(i)]=='' for i in range(y+1,2023)))
  d=json.loads((P/'eaeu-schedule-data.json').read_text());self.assertEqual(sum(r['first_cct'] for r in d['audit']),770)
  self.assertEqual(next(r for r in d['audit'] if r['year']==2019)['increases'],573)
 def test_site(self):
  self.assertIn('eaeu-schedule.csv',(P/'eaeu-reform.html').read_text());self.assertIn('eaeu-schedule.csv',(R/'build_site.py').read_text())
if __name__=='__main__':unittest.main()
