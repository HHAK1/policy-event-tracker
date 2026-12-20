'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),zlib=require('node:zlib'),path=require('node:path');
const ROOT=path.join(__dirname,'..'),report=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(ROOT,'data/political_economy.json.gz'))));
const els=new Map();
class Element {constructor(){this.innerHTML='';this.value='';this.textContent=''} querySelectorAll(){return []} querySelector(){return this.innerHTML.includes('gr-header')?{}:null} }
function get(id){if(!els.has(id))els.set(id,new Element());return els.get(id)}
const context={window:{},document:{getElementById:get,querySelector:()=>({src:'political-economy-ui.js?v=test'})},fetch:async()=>({ok:true,json:async()=>report}),console};
vm.runInNewContext(fs.readFileSync(path.join(ROOT,'site/political-economy-ui.js'),'utf8'),context);
(async()=>{
 await context.window.APWPoliticalEconomyUI.render('en');
 assert.match(get('pe-headline').innerHTML,/-5.57 pp/);
 assert.match(get('pe-metrics').innerHTML,/RUS 55.0%/);
 assert.match(get('pe-synth').innerHTML,/38.7%/);
 assert.match(get('pe-stress').innerHTML,/\$2.31bn/);
 get('pe-flow').onchange({target:{value:'exports'}});
 assert.match(get('pe-metrics').innerHTML,/ARE 40.2%/);
 get('pe-year').onchange({target:{value:'2025'}});
 assert.match(get('pe-metrics').innerHTML,/RUS 35.0%/);
 get('pe-partner').onchange({target:{value:'RUS'}});
 get('pe-shock').oninput({target:{value:'50'}});
 assert.equal(get('pe-shock-label').textContent,'50%');
 get('pe-spec').onchange({target:{value:'restricted'}});
 assert.match(get('pe-synth').innerHTML,/57.4%/);
 await context.window.APWPoliticalEconomyUI.render('hy');
 assert.match(get('political-economy-workspace').innerHTML,/Ռազմավարական ինքնուրույնություն/);
 for(const id of ['pe-metrics','pe-chart','pe-concentration','pe-change','pe-stress','pe-synth','pe-synth-path','pe-donors','pe-placebos']) assert.doesNotMatch(get(id).innerHTML,/NaN|undefined/);
 console.log('Political Economy renderer and controls passed');
})().catch(err=>{console.error(err);process.exitCode=1});
