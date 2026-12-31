import json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'site/entry-graph-data.json').read_text())
class EntryGraph(unittest.TestCase):
 def test_candidate_and_censoring(self):
  a=[r for r in D['audit'] if r['threshold']==10 and r['scope']=='all' and r['year']==2023][0]
  self.assertEqual(a['candidates'],347985);self.assertEqual(a['entries'],1155);self.assertEqual(a['durable'],339)
  for r in D['audit']:
   self.assertLessEqual(r['entries'],r['all_entries'])
   if r['year']==2024:self.assertIsNone(r['durable'])
 def test_temporal_metrics(self):
  a=[r for r in D['metrics'] if r['threshold']==10 and r['scope']=='all' and r['year']==2024 and r['task']=='entry']
  self.assertEqual(len(a),2);self.assertEqual(a[0]['n'],403873);self.assertEqual(a[0]['events'],912)
  self.assertGreater(next(r['ap'] for r in a if r['model']=='baseline'),next(r['ap'] for r in a if r['model']=='graph'))
  self.assertTrue(all(r['year']!=2024 or r['task']=='entry' for r in D['metrics']))
 def test_examples(self):
  self.assertEqual(len(D['graph_examples']),4);self.assertTrue(all(r['path_count']>0 for r in D['graph_examples']))
  self.assertEqual(len(D['top_graph_calibration']),2)
 def test_build(self):
  b=(R/'build_site.py').read_text()
  for f in ('entry-graph.js','entry-graph-data.json','entry-graph-events.csv'):
   self.assertIn(f,b);self.assertTrue((R/'site'/f).exists())
  self.assertIn('id="entry-graph-panel"',(R/'site/business-structure.html').read_text())
if __name__=='__main__':unittest.main()
