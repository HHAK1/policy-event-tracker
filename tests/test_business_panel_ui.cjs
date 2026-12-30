const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const data=JSON.parse(fs.readFileSync('site/business-panel-data.json'));
class E{constructor(){this.value='';this.children=[];this.style={};this.attrs={};this.textContent='';this.hidden=false;}append(...xs){this.children.push(...xs)}replaceChildren(...xs){this.children=xs}setAttribute(k,v){this.attrs[k]=String(v)}}
const nodes={},el=id=>nodes[id]??=new E();
const ctx={document:{getElementById:el,createElement:()=>new E(),createElementNS:()=>new E()},fetch:async()=>({ok:true,json:async()=>data}),console};
vm.createContext(ctx);vm.runInContext(fs.readFileSync('site/business-panel.js','utf8'),ctx);
setImmediate(()=>{assert.equal(el('bp-body').hidden,false);assert.equal(el('bp-rows').children.length,18);assert.equal(el('bp-values').children[0].children[1].textContent,'10.46 AMD m/person');assert.equal(el('bp-decomp').children[5].children[1].textContent,'+6.31%');el('bp-sensitivity').value='s96k';el('bp-sensitivity').onchange();assert.equal(el('bp-decomp').children[5].children[1].textContent,'+1.58%');el('bp-edition').value='2023-original';el('bp-edition').onchange();assert.match(el('bp-note').textContent,/coverage differs/);el('bp-activity').value='S95';el('bp-metric').value='investment';el('bp-metric').onchange();assert.equal(el('bp-values').children[0].children[1].textContent,'Not reported');console.log('PASS: history, edition switch, sensitivity, missing values')});
const {decompose,movement}=require('../site/business-panel.js');
for(const ex of [[],['S96'],['S96','K']]){const d=decompose(data.editions[1].rows,data.editions[3].rows,ex);assert.ok(Math.abs(d.within+d.between-d.change)<1e-10)}
assert.equal(movement(data.editions[1].rows[1],data.editions[3].rows[1]).jobs,6081);
