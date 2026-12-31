import unittest,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class Evaluation(unittest.TestCase):
 def test_assets(self):
  b=(R/'build_site.py').read_text()
  for f in ('policy-evaluation.html','policy-evaluation.css','policy-evaluation.js'):
   self.assertIn(f,b);self.assertTrue((R/'site'/f).exists())
  h=(R/'site/policy-evaluation.html').read_text()
  for s in ('10.1257/aer.20160034','10.1257/aer.20151404','10.1016/j.jdeveco.2012.01.002','No assumed Armenian treatment effect','Bonferroni'):
   self.assertIn(s,h)
  self.assertIn('policy-evaluation.html',(R/'site/workspace.js').read_text())
 def test_calculations_and_ui(self):
  subprocess.run(['node','tests/test_policy_evaluation.cjs'],cwd=R,check=True)
if __name__=='__main__':unittest.main()
