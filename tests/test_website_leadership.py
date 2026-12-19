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
const assert=require('node:assert/strict'), C=require('./site/leadership-core.js'), M=require('./site/macro-comparison.js'), P=require('./data/policy_record.json'), N=require('./data/national_indicators.json'), fs=require('node:fs'), zlib=require('node:zlib');
const panel=JSON.parse(zlib.gunzipSync(fs.readFileSync('data/macro_panel.json.gz')));
const s=M.assess(P,N,panel,1999,2026);
assert.equal(s.eras.length,3); assert.equal(s.common.length,9); assert.equal(s.domainKeys.length,5);
assert.ok(s.eras.every(e=>e.score>=0&&e.score<=100));
assert.deepEqual(s.eras.map(e=>Math.round(e.score)),[57,46,65]);
assert.equal(M.assess(P,N,panel,2019,2026).eras[0].score,null);
assert.ok(M.assess(P,N,null,1999,2026).eras.every(e=>e.score===null));
assert.ok(M.assess(P,N,panel,1999,2026,{income:1}).eras.every(e=>e.score===null));
assert.equal(M.scaleScore(0,3),50);
assert.ok(M.scaleScore(3,3)>M.scaleScore(1,3));
assert.ok(M.scaleScore(-3,3)<M.scaleScore(-1,3));
assert.equal(M.scaleScore(null,3),null);
const job=M.specs.find(m=>m.id==='jobless');
assert.equal(M.annual({2008:5,2009:4},job,2009),1);
assert.equal(M.annual({2009:4},job,2009),null);
const m=M.specs.find(m=>m.id==='pcgrowth');
assert.equal(M.peerValue({data:{GEO:{[m.series]:{2009:4}}}},m,2009,'region').value,null);
assert.equal(M.peerValue({data:{GEO:{[m.series]:{2009:4}},AZE:{[m.series]:{2009:2}}}},m,2009,'near').value,3);
assert.equal(s.eras[1].metrics.pcgrowth.rows[0].year,2009);
assert.ok(s.eras[1].metrics.pcgrowth.rows.every(r=>r.year!==2018));
for(const cohort of Object.keys(M.cohorts)){
 const result=M.assess(P,N,panel,1999,2026,M.defaultWeights,cohort);
 assert.ok(result.common.length>=7);
 assert.ok(result.eras.every(e=>Number.isFinite(e.score)));
}
const t=C.trajectory(P,1999,2026);assert.equal(t.actors.pashinyan.changed,2);assert.equal(t.actors.pashinyan.n,5);assert.equal(t.actors.pashinyan.consistency,60);
assert.equal(C.trajectory(P,2022,2022).actors.pashinyan.consistency,null);
assert.equal(C.trade(P,2025,2025).length,1);assert.equal(C.trade(P,2025,2025)[0].russia,2916413.8);
assert.ok(C.projects(P,2023,2024).every(p=>!p.overdue));assert.equal(C.projects(P,2023,2025)[0].days,160);

console.log(JSON.stringify(s.eras.map(e=>({id:e.id,score:e.score}))));
"""
  subprocess.run(['node','-e',script],cwd=ROOT,check=True)
 def test_dom_contract(self):
  html=(ROOT/'site/index.html').read_text();js=(ROOT/'site/political-map.js').read_text()
  for id in ('leadership-comparison','leadership-impacts','policy-trajectories','project-outcomes','trade-comparison'):
   self.assertIn('id="'+id+'"',html)
  self.assertIn('leadership-core.js',html);self.assertIn('leadership-ui.js',html);self.assertIn('macro-comparison.js',html);self.assertIn('macro-ui.js',html)
  self.assertIn('APWLeadershipUI.render(P,W,...range(),active,lang)',js)
if __name__=='__main__':unittest.main()
