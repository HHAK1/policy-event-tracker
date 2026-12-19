import itertools,json,math,subprocess,unittest
from pathlib import Path
from graph_research import tail,adjust,graph_metrics,make_window,jsd,compile_research
ROOT=Path(__file__).resolve().parents[1]
class GraphTests(unittest.TestCase):
 def test_hypergeom_exact(self):
  p,mean=tail([(5,2,2),(4,1,1)],3)
  self.assertAlmostEqual(p,0.1*.25)
  self.assertAlmostEqual(mean,1.05)
  self.assertEqual(tail([(3,3,2)],2),(1.,2.))
  self.assertEqual(tail([],0),(1.,0.))
 def test_correction(self):
  p=[.01,.04,.03,1.]
  q=adjust(p);b=adjust(p,True)
  self.assertEqual(len(q),4)
  self.assertAlmostEqual(q[0],.04)
  self.assertTrue(all(i<=j<=1 for i,j in zip(q,b)))
 def test_graph(self):
  m=graph_metrics([{'a':'a','b':'b','observed':3},{'a':'b','b':'c','observed':3}])
  by={x['id']:x for x in m['nodes']}
  self.assertEqual(by['b']['betweenness'],1.)
  self.assertEqual(by['a']['betweenness'],0.)
  self.assertTrue(by['b']['articulation']);self.assertFalse(by['a']['articulation'])
  self.assertEqual(by['b']['core'],1)
  self.assertEqual(graph_metrics([])['modularity'],None)
 def test_fractional_bilingual(self):
  f={'id':'a/press-release/item/1','date':'2019-01-01','office':'pm','editions':[{'language':'en','source':'https://example.org/en','tags':['a','b','c']},{'language':'hy','source':'https://example.org/hy','tags':['a','b']}]}
  w=make_window([f],{'a','b','c'},2019,2019)
  self.assertEqual(w['families'],1)
  self.assertEqual(sum(e['observed'] for e in w['_tests']),1)
  self.assertEqual(sum(e['fractional'] for e in w['_tests']),1)
  self.assertEqual(w['_both']['a','b'],1)
  self.assertEqual(w['_en']['a','c'],1)
  self.assertEqual(w['_hy']['a','c'],0)
 def test_distance(self):
  self.assertAlmostEqual(jsd({'a':1},{'b':1}),1.)
  self.assertEqual(jsd({'a':1},{'a':2}),0.)
  self.assertIsNone(jsd({}, {'b':2}))
 def test_website_wiring(self):
  html=(ROOT/'site/index.html').read_text()
  self.assertIn('id="graph-research"',html)
  self.assertIn('graph-research-ui.js',html)
  for n in ('pages.yml','website.yml'):
   self.assertIn('graph-research.json --verify',(ROOT/'.github/workflows'/n).read_text())
  subprocess.run(['node',str(ROOT/'tests/test_graph_research.cjs')],check=True)
if __name__=='__main__':unittest.main()
