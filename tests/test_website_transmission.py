import json,unittest,math
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'site/transmission-data.json').read_text())
class Transmission(unittest.TestCase):
 def test_link(self):
  p=[r for r in D['link_estimates'] if r['version']=='HS92_archive' and r['scheme']=='external7_no_russia' and r['mode']=='nominal' and r['outcome']=='own_growth' and r['weight']=='equal'][0]
  self.assertEqual(p['n'],15878);self.assertEqual(p['pairs'],5319);self.assertAlmostEqual(p['beta'],.058371,places=5)
  self.assertLess(p['lo'],0);self.assertGreater(p['hi'],0)
 def test_industry(self):
  q=[r for r in D['industry_estimates'] if r['version']=='HS92_archive' and r['mapping']=='consensus' and r['scheme']=='external7_no_russia' and r['mode']=='nominal' and r['threshold']==.7 and r['predictor']=='demand' and r['outcome']=='export_growth' and r['sample']=='common'][0]
  self.assertEqual(q['n'],60);self.assertEqual(q['divisions'],20);self.assertAlmostEqual(q['beta'],-.474512,places=5)
  self.assertEqual(len(D['primary']),60)
 def test_accounting(self):
  for v in ['HS92_archive','HS17_202601_converted']:
   for s in ['external7','external7_no_russia']:
    for y in [2017,2019,2021,2023]:
     a=[r for r in D['composition'] if r['version']==v and r['scheme']==s and r['year']==y];self.assertEqual(len(a),3);self.assertAlmostEqual(sum(r['share'] for r in a),1)
     self.assertAlmostEqual(sum(r['value_usd_thousand'] for r in a),a[0]['total_usd_thousand'],places=4)
 def test_build(self):
  b=(R/'build_site.py').read_text()
  for f in ('transmission.js','transmission-data.json','transmission-panel.csv'):
   self.assertIn(f,b);self.assertTrue((R/'site'/f).exists())
  self.assertIn('id="transmission-panel"',(R/'site/business-structure.html').read_text())
if __name__=='__main__':unittest.main()
