'use strict';
// Exercise the UI renderer and event handlers in a minimal DOM harness.
// This is a logic smoke test, not a visual browser test.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),zlib=require('node:zlib'),path=require('node:path');
const ROOT=path.join(__dirname,'..');
const report=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(ROOT,'data/geopolitical_regimes.json.gz'))));
const els=new Map();
class Element {
 constructor(){this.innerHTML='';this.value='';this.textContent=''}
 querySelectorAll(){return []}
 querySelector(){return this.innerHTML.includes('gr-header')?{}:null}
 insertAdjacentHTML(where,html){this.innerHTML+=html}
}
function get(id){if(!els.has(id))els.set(id,new Element());return els.get(id)}
const context={window:{},document:{getElementById:get,querySelector:()=>({src:'geopolitical-regimes-ui.js?v=test'})},fetch:async()=>({ok:true,json:async()=>report}),console};
vm.runInNewContext(fs.readFileSync(path.join(ROOT,'site/geopolitical-regimes-ui.js'),'utf8'),context);
(async()=>{
 await context.window.APWRegimesUI.render('en');
 assert.match(get('rg-overview').innerHTML,/2022/);
 assert.match(get('rg-change-body').innerHTML,/58.9%/);
 assert.match(get('rg-community-body').innerHTML,/117/);
 assert.match(get('rg-community-body').innerHTML,/0.784/);
 assert.match(get('rg-title-records').innerHTML,/22 title families/);
 get('rg-series').onchange({target:{value:'matched'}});
 get('rg-scan').onchange({target:{value:'5'}});
 assert.match(get('rg-change-body').innerHTML,/2013/);
 get('rg-mode').onchange({target:{value:'matched'}});
 assert.match(get('rg-community-body').innerHTML,/11/);
 get('rg-year').oninput({target:{value:'2018'}});
 assert.equal(get('rg-year-label').textContent,2018);
 get('rg-peer').onchange({target:{value:'FRA'}});
 assert.match(get('rg-peer-detail').innerHTML,/FRANCE · 2018/);
 get('rg-search').oninput({target:{value:'RUS'}});
 assert.match(get('rg-groups').innerHTML,/data-rg-peer="RUS"/);
 assert.doesNotMatch(get('rg-groups').innerHTML,/data-rg-peer="FRA"/);
 await context.window.APWRegimesUI.render('hy');
 assert.match(get('geopolitical-regimes-workspace').innerHTML,/Ե՞րբ փոխվեցին/);
 for(const id of ['rg-change-body','rg-community-body','rg-groups','rg-peer-detail','rg-heatmap','rg-title-records'])assert.doesNotMatch(get(id).innerHTML,/NaN|undefined/);
 console.log('Regime Lab renderer and controls passed');
})().catch(err=>{console.error(err);process.exitCode=1});
