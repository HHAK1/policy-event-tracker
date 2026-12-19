import gzip,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Assessment(unittest.TestCase):
 def setUp(self):
  with gzip.open(ROOT/'data/public_outcomes.json.gz') as f:self.d=json.load(f)
 def test_coverage_and_dimensions(self):
  d=self.d
  self.assertEqual(len(d['regions']),11)
  self.assertEqual(len(d['map']['marzes']),11)
  self.assertEqual(set(d['governance']),{'va','pv','ge','rq','rl','cc'})
  self.assertEqual(len(d['conflictIntensity']),27)
  self.assertEqual(len(d['annualViolence']['Armenia']),27)
  self.assertAlmostEqual(d['spending']['Armenia']['2025']['gdpPct'],6.0935,places=4)
  self.assertEqual(d['regions']['Yerevan']['gdpShare']['2023'],65.8)
 def test_votes_reconcile(self):
  d=self.d['election2021'];self.assertEqual(len(d['names']),25)
  r=d['regions']
  for i,t in enumerate(r['Total']['votes']):
   self.assertEqual(sum(v['votes'][i] for k,v in r.items() if k!='Total'),t)
 def test_index_missing_and_parity(self):
  code="""const C=require('./site/assessment-core'),assert=require('node:assert/strict');
  const z=C.combine({economy:100,institutions:0,conflict:50,stability:50,humanitarian:null});
  assert.equal(z.coverage,70);assert.equal(z.low,40);assert.equal(z.high,70);
  assert.equal(C.combine({}).coverage,0);assert.equal(C.combine({}).high,100);
  assert.equal(C.eraValues({2020:{economy:90},2021:{economy:90}},2020,2021).economy,null);
  assert.equal(C.eraValues({2020:{economy:30},2021:{economy:60},2022:{economy:90}},2020,2022).economy,60);
  """
  subprocess.run(['node','-e',code],cwd=ROOT,check=True)
 def test_routing(self):
  for key in ['national-assessment','security-workspace','regional-workspace','assessment-core.js','assessment-ui.js']:
   self.assertIn(key,(ROOT/'site/index.html').read_text())
  for path in ['assessment-core.js','assessment-ui.js','political-map.js','leadership-ui.js']:
   subprocess.run(['node','--check',str(ROOT/'site'/path)],check=True)
