"""Integrity checks for the time-linked leadership comparison."""
import json, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class LeadershipTests(unittest.TestCase):
 def setUp(self):
  self.record=json.loads((ROOT/'data/policy_record.json').read_text())
 def test_provenance(self):
  r=self.record; topics={t['id']:t for t in r['topics']};actors={a['id'] for a in r['actors']}
  self.assertEqual(len({o['id'] for o in r['observations']}),len(r['observations']))
  for o in r['observations']:
   self.assertIn(o['actor'],actors); self.assertIn(o['direction'],topics[o['topic']]['directions'])
   self.assertTrue(o['source'].startswith('https://'));self.assertEqual(set(o['note']),{'en','hy'})
  for x in r['trade']['rows']:self.assertGreaterEqual(x['total'],x['russia']+x['eu'])
 def test_javascript_scoring(self):
  script="""
const assert=require('node:assert/strict'), C=require('./site/leadership-core.js'), P=require('./data/policy_record.json'), N=require('./data/national_indicators.json');
const s=C.eraScores(P,N,1999,2026);
assert.equal(s.eras.length,3); assert.equal(s.cohort,3); assert.equal(s.common.length,3);
assert.ok(s.eras.every(e=>e.score>=0&&e.score<=100)); assert.ok(Math.abs(s.eras.reduce((a,e)=>a+e.score,0)-150)<1e-8);
assert.equal(C.eraScores(P,N,2019,2026).eras[0].score,null);
assert.equal(C.eraScores(P,N,1999,2026,{growth:0,jobs:0,health:0}).common.length,0);
assert.deepEqual(C.eraScores(P,N,1999,2026,{growth:1,jobs:0,health:0}).common,['growth']);
const t=C.trajectory(P,1999,2026);assert.equal(t.actors.pashinyan.changed,2);assert.equal(t.actors.pashinyan.n,5);assert.equal(t.actors.pashinyan.consistency,60);
assert.equal(C.trajectory(P,2022,2022).actors.pashinyan.consistency,null);
assert.equal(C.trade(P,2025,2025).length,1);assert.equal(C.trade(P,2025,2025)[0].russia,2916413.8);
assert.ok(C.projects(P,2023,2024).every(p=>!p.overdue));assert.equal(C.projects(P,2023,2025)[0].days,160);
assert.equal(C.measure({2010:3,2011:2},C.metrics[0],2010,2011).value,null);
console.log(JSON.stringify(s.eras.map(e=>({id:e.id,score:e.score,metrics:e.metrics}))));
"""
  subprocess.run(['node','-e',script],cwd=ROOT,check=True)
 def test_dom_contract(self):
  html=(ROOT/'site/index.html').read_text();js=(ROOT/'site/political-map.js').read_text()
  for id in ('leadership-comparison','leadership-impacts','policy-trajectories','project-outcomes','trade-comparison'):
   self.assertIn('id="'+id+'"',html)
  self.assertIn('leadership-core.js',html);self.assertIn('leadership-ui.js',html)
  self.assertIn('APWLeadershipUI.render(P,W,...range(),active,lang)',js)
if __name__=='__main__':unittest.main()
