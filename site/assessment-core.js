'use strict';
((root)=>{
const fields=[
 ['economy',30,'Socioeconomic outcomes','Սոցիալ-տնտեսական արդյունքներ'],
 ['institutions',20,'Institutions & civil rights','Ինստիտուտներ և քաղաքացիական իրավունքներ'],
 ['conflict',15,'Conflict exposure','Հակամարտության ազդեցություն'],
 ['stability',5,'Political stability & violence risk','Քաղաքական կայունություն'],
 ['humanitarian',15,'Territory, displacement & detainees','Տարածք, տեղահանում և գերիներ'],
 ['delivery',5,'Commitment delivery','Խոստումների կատարում'],
 ['claims',5,'Factual claim accuracy','Փաստական պնդումների ճշտություն'],
 ['consistency',5,'Policy consistency','Քաղաքական հետևողականություն']
].map(([id,weight,en,hy])=>({id,weight,en,hy}));
const dimensions={va:'Voice & accountability',ge:'Government effectiveness',rq:'Regulatory quality',rl:'Rule of law',cc:'Control of corruption',pv:'Political stability / absence of violence'};
const mean=a=>a.length?a.reduce((s,v)=>s+v,0)/a.length:null, finite=Number.isFinite;
const full=()=>Object.fromEntries(fields.map(f=>[f.id,f.weight]));
const transform=x=>50+50*Math.tanh(x/10);
function annual(M,record,national,d){
 const panel=national.macroPanel;
 const macro=M.assess(record,national,panel,1999,2025), metrics=M.specs.filter(m=>macro.common.includes(m.id));
 const out={};
 for(let y=1999;y<=2026;y++){
   let metricScores=metrics.map(m=>({m,score:M.scaleScore(M.yearRows(panel,macro.arm,m,y,y,'region')[0].gap,m.scale)}));
   let es=metricScores.every(m=>finite(m.score))&&metrics.length?mean(macro.domainKeys.map(k=>mean(metricScores.filter(x=>x.m.domain===k).map(x=>x.score)))):null;
   let gv={}, detail={};for(const k of Object.keys(dimensions)){const r=d.governance[k]?.[y];gv[k]=r&&finite(r.peer)?transform(r.score-r.peer):null;detail[k]=r||null}
   const ks=['va','ge','rq','rl','cc'], ins=ks.every(k=>finite(gv[k]))?mean(ks.map(k=>gv[k])):null;
   const intensity=d.conflictIntensity[y];
   const deaths=['Armenia','Azerbaijan'].map(k=>d.annualViolence[k]?.[y]?.total);
   const populations=['ARM','AZE'].map(k=>panel?.data?.[k]?.['SP.POP.TOTL']?.[y]);
   const rate=deaths.every(finite)&&populations.every(v=>finite(v)&&v>0)?1e5*(deaths[0]+deaths[1])/(populations[0]+populations[1]):null;
   const violence=finite(rate)?100*Math.pow(.5,rate/10):null;
   const conflict=finite(intensity)&&finite(violence)?((100-50*intensity)+violence)/2:null;
   out[y]={economy:es,institutions:ins,stability:gv.pv,conflict,humanitarian:null,delivery:null,claims:null,consistency:null,governance:detail,intensity,violenceRate:rate,violenceScore:violence};
 }
 return out;
}
function combine(values,weights=full()){
 const total=fields.reduce((s,f)=>s+Math.max(0,+weights[f.id]||0),0);let known=0,covered=0;const rows=fields.map(f=>{let w=total?100*Math.max(0,+weights[f.id]||0)/total:0,v=values[f.id],points=finite(v)?w*v/100:null;if(points!==null){known+=points;covered+=w}return {...f,weight:w,value:v,points}});
 return {rows,low:total?known:null,high:total?known+100-covered:null,coverage:total?covered:0};
}
function eraValues(annual,from,to){
 const years=Object.keys(annual).map(Number).filter(y=>y>=from&&y<=to&&y<=2025),out={};
 for(const f of fields){const vals=years.map(y=>annual[y][f.id]).filter(finite);out[f.id]=years.length>=3&&vals.length>=Math.max(3,Math.ceil(years.length*.6))?mean(vals):null;out[f.id+'N']=vals.length}return out;
}
const api={fields,dimensions,full,annual,combine,eraValues};if(typeof module!=='undefined')module.exports=api;else root.APWAssessment=api;
})(typeof globalThis!=='undefined'?globalThis:this);
