'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),zlib=require('node:zlib'),path=require('node:path');
const ROOT=path.join(__dirname,'..'),report=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(ROOT,'data/sector_trade.json.gz'))));
const els=new Map();
class Element {constructor(){this.innerHTML='';this.value='';this.textContent=''} querySelector(){return this.innerHTML.includes('gr-header')?{}:null}}
function get(id){if(!els.has(id))els.set(id,new Element());return els.get(id)}
const context={window:{APWAutonomy:require('../site/autonomy-core.js')},document:{getElementById:get,querySelector:()=>({src:'autonomy-ui.js?v=test'})},fetch:async()=>({ok:true,json:async()=>report}),console};
vm.runInNewContext(fs.readFileSync(path.join(ROOT,'site/autonomy-ui.js'),'utf8'),context);
(async()=>{
 await context.window.APWAutonomyUI.render('en');
 assert.match(get('au-bench').innerHTML,/38.0% → 18.9%/);
 assert.match(get('au-bench').innerHTML,/38.0% → 40.0%/);
 assert.match(get('au-results').innerHTML,/18.9%/);
 get('au-basket').onchange({target:{value:'essential'}});
 assert.match(get('au-feasible').innerHTML,/25.58×/);
 assert.match(get('au-feasible').innerHTML,/Infeasible/);
 get('au-mode').onchange({target:{value:'current'}});
 get('au-year').onchange({target:{value:'2025'}});
 get('au-budget').oninput({target:{value:'20'}});
 get('au-multiple').oninput({target:{value:'5'}});
 get('au-q').oninput({target:{value:'50'}});
 get('au-k').oninput({target:{value:'10'}});
 get('au-target').oninput({target:{value:'40'}});
 assert.equal(get('au-target-label').textContent,'40%');
 assert.match(get('au-backtest').innerHTML,/2024 → 2025/);
 await context.window.APWAutonomyUI.render('hy');
 assert.match(get('autonomy-workspace').innerHTML,/դիմակայունությունը/);
 for(const id of ['au-results','au-chart','au-products','au-shocks','au-feasible','au-backtest'])assert.doesNotMatch(get(id).innerHTML,/NaN|undefined|Scenario unavailable/);
 console.log('Autonomy lab UI passed');
})().catch(err=>{console.error(err);process.exitCode=1});
