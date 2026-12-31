import csv,json,unittest,itertools
from pathlib import Path
R=Path(__file__).resolve().parents[1]
P=R/'site'
D=json.loads((P/'policy-decision-data.json').read_text())
class PolicyDecision(unittest.TestCase):
 def test_grid_joint_targets_and_monotonicity(self):
  levels=D['levels'];count=0
  for c in D['cases'].values():
   for s in c['scenarios'].values():
    for idx in itertools.product(range(len(levels)),repeat=3):
     k='/'.join(str(levels[i]) for i in idx);r=s['grid'][k];count+=1
     self.assertTrue(-1e-5<=r[0]<=s['lost_input_musd']+1e-4)
     self.assertTrue(all(levels[i]-1e-4<=value<=100.0001 for i,value in zip(idx,r[1])))
     for j in range(3):
      if idx[j]+1<len(levels):
       hi=list(idx);hi[j]+=1
       self.assertGreaterEqual(s['grid']['/'.join(str(levels[i]) for i in hi)][0]+2e-5,r[0])
    self.assertAlmostEqual(s['grid']['100/100/100'][0],s['lost_input_musd'],places=2)
  self.assertEqual(count,6480)
 def test_reference(self):
  s=D['cases']['all']['scenarios']
  self.assertAlmostEqual(s['20']['grid']['90/90/90'][0],280.40886,places=4)
  self.assertAlmostEqual(s['20']['grid']['85/90/70'][0],0,places=4)
  self.assertAlmostEqual(s['30']['grid']['90/90/90'][0],1132.25897,places=4)
 def test_evidence(self):
  h=(P/"policy-decision.html").read_text()
  self.assertIn('id="policy-evidence"',h)
  for doi in ("10.1080/09535314.2021.1926934","10.1093/qje/qjw018","10.3982/ECTA15202","10.1257/aer.97.5.1611","10.1257/aer.20160034","10.1257/aer.20151730","10.1146/annurev-economics-081023-024638"):
   self.assertIn(doi,h)
  self.assertIn("IMF Country Report 25/152",h)
  self.assertIn("No action",h)
  self.assertIn("policy-decision.html#policy-evidence",(P/"policy-decision.js").read_text())
 def test_publish(self):
  b=(R/'build_site.py').read_text()
  for f in ('policy-decision.html','policy-decision.css','policy-decision.js','policy-decision-data.json','policy-decision-scenarios.csv'):
   self.assertIn(f,b);self.assertTrue((P/f).exists())
  self.assertIn('policy-decision.html',(P/'workspace.js').read_text())
  with (P/'policy-decision-scenarios.csv').open() as f:self.assertEqual(len(list(csv.DictReader(f))),6480)
if __name__=='__main__':unittest.main()
