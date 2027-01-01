import csv,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'site'
D=json.loads((P/'eaeu-amendment-data.json').read_text())
class Amendment(unittest.TestCase):
 def test_header(self):
  self.assertEqual((D['decision113_lines'],D['decision62_lines'],D['decision137_lines']),(779,981,94))
  a=D['decision113_vs_62'][5];self.assertEqual(a['numeric_comparable'],167);self.assertEqual(a['counts']['lower'],154);self.assertEqual(a['counts']['cct_to_numeric'],391)
  self.assertEqual(D['decision62_2020_footnotes'],{'2':9,'3':3})
  self.assertEqual(D['prior_amendment_provisions'],15)
 def test_ledger(self):
  with (P/'eaeu-amendment-ledger.csv').open() as f: r=list(csv.DictReader(f))
  self.assertEqual(len(r),D['ledger_lines']);self.assertEqual(len({x['code'] for x in r}),len(r))
  b=next(x for x in r if x['code']=='0202100008');self.assertEqual((b['113_2020'],b['62_2020'],b['137_2021']),('15','12.5','25'))
  self.assertEqual(next(x for x in r if x['code']=='7019390002')['62_2020'],'CCT')
  self.assertEqual(next(x for x in r if x['code']=='9114100000')['62_2020'],'PARTIAL')
 def test_site(self):
  self.assertIn('eaeu-amendment-audit.html',(P/'eaeu-reform.html').read_text())
  for n in ('eaeu-amendment-audit.html','eaeu-amendment-audit.js','eaeu-amendment-data.json','eaeu-amendment-ledger.csv','eaeu-prior-amendments.csv'):
   self.assertIn(n,(R/'build_site.py').read_text());self.assertTrue((P/n).exists())
if __name__=='__main__':unittest.main()
