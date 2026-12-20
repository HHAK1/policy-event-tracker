'use strict';
const assert=require('node:assert/strict'),zlib=require('node:zlib'),fs=require('node:fs'),path=require('node:path');
const C=require('../site/autonomy-core.js'),d=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(__dirname,'../data/sector_trade.json.gz'))));
const approx=(a,b,t=1e-8)=>assert.ok(Math.abs(a-b)<t,`${a} vs ${b}`);
const p=C.network(d,2024,'industrial','history',3),e=C.network(d,2024,'essential','history',3);
const initial=C.evaluate(p,1,.25,'b'),neutral=C.optimize(p,.1),target=C.optimize(p,.1,'RUS');
approx(initial.worst,.37989110050773334);approx(C.evaluate(neutral.products,1,.25).worst,.18862108308292083);
approx(C.evaluate(target.products,1,.25).worst,.3997559905839949);
approx(C.requiredMultiple(e,.5),25.583508452167763);
assert.equal(C.requirements(e,.5).feasible,false);
for(const year of d.detail_years)for(const basket of Object.keys(C.BASKETS))for(const mode of ['current','history']){
 const a=C.network(d,year,basket,mode,3);let previous=1;
 for(const budget of [0,.01,.1,.25,.5,1]){
  const n=C.optimize(a,budget),m=C.evaluate(n.products,1,.25);
  assert.ok(n.limit<=previous+1e-8);previous=n.limit;
  assert.ok(n.moving<=budget*n.total+1e-5);
  for(const p of n.products){approx(p.lanes.reduce((v,l)=>v+l.x,0),1);for(const l of p.lanes){assert.ok(l.x>=-1e-10);assert.ok(l.x<=l.u+1e-9);assert.ok(l.x<=n.limit+1e-9)}}
  approx(m.worst,C.shortage(n.limit,1,.25),1e-7);
  const lower=C.requirements(a,Math.max(0,n.limit-1e-7));assert.ok(!lower.feasible||lower.moving>budget*n.total+1e-5);
 }
}
const a=C.network(d,2021,'essential','history',3),same=C.network(d,2021,'essential','current',3);
assert.deepEqual(a,same);
const bt=C.backtest(d,'industrial','history',3);
assert.deepEqual(bt.map(x=>x.year),[2022,2023,2024,2025]);
assert.ok(bt[0].aboveShare>.20);
for(const v of bt){assert.ok(v.unseenShare+v.aboveShare<=1);assert.equal(v.year,v.from+1)}
// Changing future observations cannot change the prior-envelope network.
const altered=structuredClone(d);altered.detail['84'].years['2025'].M.rows[0][2]*=10;
assert.deepEqual(C.network(altered,2024,'industrial','history',3),p);
// Exact two-lane case: .9/.1 with caps .9/.3 => target lower bound .7;
// only 5% shift budget gives .85; a generous budget cannot pass .7.
const toy=[{code:'toy',d:100,world:100,lanes:[{country:'A',b:.9,u:.9,peak:90},{country:'B',b:.1,u:.3,peak:10}]}];
approx(C.optimize(toy,.05).limit,.85);approx(C.optimize(toy,1).limit,.7);
assert.equal(C.requirements(toy,.65).feasible,false);
console.log('Strategic autonomy optimization: all years, baskets, budgets, leakage and analytic fixtures passed');
