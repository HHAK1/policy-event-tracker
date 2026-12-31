const assert=require('node:assert/strict'),fs=require('fs'),vm=require('vm');
const {evaluate}=require('../site/policy-evaluation.js');
const a={n:120,loss:10,sd:3,limit:4,grant:3,fac:.5,admin:20},v=evaluate(a);
assert.equal(v.retained,108);assert.equal(v.total,360);assert.equal(v.arms[0].budget,380);assert.equal(v.arms[1].jobYears,20);assert.ok(Math.abs(v.mde-1.25863926161)<1e-10);
assert.ok(evaluate({...a,n:240}).mde<v.mde);assert.ok(evaluate({...a,loss:20}).mde>v.mde);assert.equal(evaluate({...a,limit:8}).arms[0].jobYears,47.5);
for(const bad of [{n:10.1},{loss:90},{sd:0},{limit:0},{fac:-1}])assert.throws(()=>evaluate({...a,...bad}));
const data=JSON.parse(fs.readFileSync('site/business-panel-data.json'));
class E{constructor(){this.value='';this.style={};this.textContent='';this.innerHTML='';this.events={};this.hidden=false;}replaceChildren(...a){this.children=a}addEventListener(n,f){this.events[n]=f}appendChild(){}click(){}remove(){}}
const nodes={},el=id=>nodes[id]??=new E();for(const [k,val] of Object.entries(a))el('pe-'+k).value=String(val);
const ctx={document:{getElementById:el,createElement:()=>new E(),body:new E()},Option:class{constructor(t,v){this.value=v;this.text=t}},fetch:async()=>({ok:true,json:async()=>data}),URL:{createObjectURL:()=> 'blob:test',revokeObjectURL(){}},Blob:class{constructor(a){ctx.brief=a[0]}},setTimeout:()=>{},window:{print(){ctx.printed=true}},console};
vm.createContext(ctx);vm.runInContext(fs.readFileSync('site/policy-evaluation.js','utf8'),ctx);
setImmediate(()=>{assert.equal(el('pe-content').hidden,false);assert.match(el('pe-comparison').innerHTML,/380.00m AMD/);assert.match(el('pe-sector-metrics').innerHTML,/83,386/);el('pe-sector').value='E';el('pe-sector').events.change();assert.match(el('pe-sector-warning').textContent,/Exceeds/);assert.match(el('pe-comparison').innerHTML,/Not comparable/);el('pe-limit').value='';el('pe-limit').events.input();assert.equal(el('pe-error').hidden,false);el('pe-limit').value='8';el('pe-limit').events.input();el('pe-notes').value='Check payroll';el('pe-download').events.click();assert.match(ctx.brief,/Check payroll/);assert.match(ctx.brief,/47.5/);el('pe-print').events.click();assert.equal(ctx.printed,true); console.log('PASS model, invalid inputs, sector switch, export, print')});
