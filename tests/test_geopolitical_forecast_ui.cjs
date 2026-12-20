'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),zlib=require('node:zlib'),path=require('node:path');
const ROOT=path.join(__dirname,'..'),read=n=>JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(ROOT,'data/'+n+'.json.gz'))));
const forecast=read('geopolitical_forecast'),latent=read('geopolitical_latent'),els=new Map();
class Element {constructor(){this.innerHTML='';this.value='';this.textContent=''} querySelectorAll(){return []} querySelector(){return this.innerHTML.includes('gr-header')?{}:null} insertAdjacentHTML(where,html){this.innerHTML+=html}}
function get(id){if(!els.has(id))els.set(id,new Element());return els.get(id)}
const context={window:{},document:{getElementById:get,querySelector:()=>({src:'geopolitical-forecast-ui.js?v=test'})},fetch:async url=>({ok:true,json:async()=>url.includes('latent')?latent:forecast}),console};
vm.runInNewContext(fs.readFileSync(path.join(ROOT,'site/geopolitical-forecast-ui.js'),'utf8'),context);
(async()=>{
 await context.window.APWForecastUI.render('en');
 assert.match(get('mf-score').innerHTML,/n=519/);
 assert.match(get('mf-null').innerHTML,/32/);
 assert.match(get('mf-ballot-detail').innerHTML,/Original roll-call/);
 get('mf-split').onchange({target:{value:'validation'}});
 assert.match(get('mf-score').innerHTML,/n=294/);
 assert.doesNotMatch(get('mf-scope').innerHTML,/2025/);
 get('mf-split').onchange({target:{value:'test'}});
 get('mf-scope').onchange({target:{value:'novel'}});
 assert.match(get('mf-score').innerHTML,/n=157/);
 get('mf-ballot-year').onchange({target:{value:'2021'}});
 assert.match(get('mf-ballot-detail').innerHTML,/2021/);
 get('mf-model').onchange({target:{value:'boosted_text'}});
 get('mf-edge-year').onchange({target:{value:'2024'}});
 get('mf-latent-year').onchange({target:{value:'2023'}});
 get('mf-panel-key').onchange({target:{value:'broad_trade_to_vote'}});
 await context.window.APWForecastUI.render('hy');
 assert.match(get('geopolitical-forecast-workspace').innerHTML,/Կարո՞ղ է ցանցը/);
 for(const id of ['mf-score','mf-null','mf-calibration','mf-ballot-detail','mf-panel-detail'])assert.doesNotMatch(get(id).innerHTML,/NaN|undefined/);
 console.log('Mechanism Lab renderer and controls passed');
})().catch(err=>{console.error(err);process.exitCode=1});
