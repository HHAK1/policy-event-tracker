'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),zlib=require('node:zlib'),path=require('node:path');
const ROOT=path.join(__dirname,'..'),report=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(ROOT,'data/sector_trade.json.gz'))));
report.provenance=Object.fromEntries(Object.entries(report.raw).map(([y,q])=>[y,Object.fromEntries(Object.entries(q).map(([c,a])=>[c,Object.fromEntries(Object.entries(a).filter(([k])=>k!=='rows'))]))]));delete report.raw;
const els=new Map();
class Element {constructor(){this.innerHTML='';this.value='';this.textContent=''} querySelectorAll(){return []} querySelector(){return this.innerHTML.includes('gr-header')?{}:null}}
function get(id){if(!els.has(id))els.set(id,new Element());return els.get(id)}
const context={window:{APWSectorTrade:require('../site/sector-trade-core.js')},document:{getElementById:get,querySelector:()=>({src:'sector-trade-ui.js?v=test'})},fetch:async()=>({ok:true,json:async()=>report}),console};
vm.runInNewContext(fs.readFileSync(path.join(ROOT,'site/sector-trade-ui.js'),'utf8'),context);
(async()=>{
 await context.window.APWSectorTradeUI.render('en');
 assert.match(get('st-agg').innerHTML,/55.0%/);assert.match(get('st-agg').innerHTML,/23.8%/);
 assert.match(get('st-composition').innerHTML,/\+14.54 pp/);
 get('st-flow').onchange({target:{value:'X'}});
 assert.match(get('st-agg').innerHTML,/54.7%/);
 get('st-flow').onchange({target:{value:'M'}});
 get('st-product').onchange({target:{value:'7108'}});
 assert.match(get('st-commodity').innerHTML,/99.2%/);
 get('st-shock').oninput({target:{value:'50'}});
 assert.equal(get('st-shock-label').textContent,'50%');
 get('st-cap').oninput({target:{value:'100'}});
 assert.equal(get('st-cap-label').textContent,'100%');
 get('st-year').onchange({target:{value:'2025'}});
 assert.match(get('st-agg').innerHTML,/22.7%/);
 await context.window.APWSectorTradeUI.render('hy');
 assert.match(get('sector-trade-workspace').innerHTML,/Ռազմավարական կախվածություն/);
 for(const id of ['st-agg','st-composition','st-matrix','st-commodity','st-detail-trend','st-stress','st-basket'])assert.doesNotMatch(get(id).innerHTML,/NaN|undefined/);
 console.log('Trade dependence UI controls passed');
})().catch(err=>{console.error(err);process.exitCode=1});
