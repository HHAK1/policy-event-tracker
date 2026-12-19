import unittest,subprocess
from pathlib import Path
from un_vote_research import read,verify,tag,clean_title
ROOT=Path(__file__).resolve().parents[1]
class UNTests(unittest.TestCase):
 def test_source_totals(self):
  p=read(ROOT/'data/un_votes.json.gz');self.assertTrue(verify(p));self.assertEqual(p['ballot_count'],2838);self.assertEqual(p['vote_rows'],541273);self.assertEqual(p['source']['raw_rows'],954382)
 def test_tampering(self):
  p=read(ROOT/'data/un_votes.json.gz');p['ballots'][0][6][0]+=1
  with self.assertRaises(ValueError):verify(p)
 def test_topic_and_cleaning(self):
  self.assertIn('ukraine',tag('Territorial integrity of Ukraine','',''))
  self.assertIn('security',tag('Nuclear arms','',''))
  self.assertEqual(clean_title('A : resolution / adopted by the General Assembly'),'A')
 def test_wiring(self):
  self.assertIn('un-votes-ui.js',(ROOT/'site/index.html').read_text())
  subprocess.run(['node',str(ROOT/'tests/test_un_votes.cjs')],check=True)
if __name__=='__main__':unittest.main()
