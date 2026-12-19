'use strict';
((root)=>{
// Frozen specification: metric definition, unit, domain and meaningful scale in native units.
// All scores have a fixed 50-point peer parity baseline; the comparison never ranks leaders.
const specs=[
 ['pcgrowth','NY.GDP.PCAP.KD.ZG','mean','income',3,'Real GDP per-person growth','ՀՆԱ իրական աճ մեկ շնչի հաշվով','%'],
 ['consumption','NE.CON.PRVT.PC.KD.ZG','mean','income',3,'Real household consumption per-person growth','Տնային տնտեսությունների իրական սպառման աճ','%'],
 ['productivity','SL.GDP.PCAP.EM.KD','pct','income',3,'Output per employed person growth','Մեկ զբաղվածի արտադրողականության աճ','%'],
 ['jobless','SL.UEM.TOTL.ZS','down','work',1,'Unemployment reduction','Գործազրկության նվազում','pp/yr'],
 ['employment','SL.EMP.TOTL.SP.ZS','up','work',1,'Employment-to-population gain','Զբաղվածության մակարդակի աճ','pp/yr'],
 ['life','SP.DYN.LE00.IN','up','health',0.3,'Life expectancy improvement','Կյանքի սպասվող տևողության աճ','yr/yr'],
 ['child','SH.DYN.MORT','pctdown','health',3,'Under-five mortality reduction','Մինչև հինգ տարեկանների մահացության նվազում','%/yr'],
 ['poverty','SI.POV.UMIC','down','poverty',2,'International poverty-rate reduction','Միջազգային աղքատության մակարդակի նվազում','pp/yr'],
 ['inflation','FP.CPI.TOTL.ZG','price','prices',3,'Inflation distance from 3% (lower is better)','Գնաճի մոտիկությունը 3% հղման մակարդակին','pp'],
 // Descriptive only: a larger number is not automatically better, or the indicator duplicates an outcome.
 ['gdp','NY.GDP.MKTP.KD.ZG','mean',null,null,'Real GDP growth','ՀՆԱ իրական աճ','%'],
 ['pc','NY.GDP.PCAP.KD','last',null,null,'Real GDP per person (constant USD)','Իրական ՀՆԱ մեկ շնչի հաշվով','USD'],
 ['ppp','NY.GDP.PCAP.PP.KD','last',null,null,'Real GDP per person (PPP)','Իրական ՀՆԱ մեկ շնչի հաշվով (ԳՀՊ)','int. $'],
 ['nationalpoverty','SI.POV.NAHC','last',null,null,'National poverty rate','Ազգային աղքատության մակարդակ','%'],
 ['gini','SI.POV.GINI','last',null,null,'Gini inequality index','Ջինի անհավասարության գործակից','0–100'],
 ['cpi','FP.CPI.TOTL.ZG','mean',null,null,'CPI inflation','Սպառողական գների գնաճ','%'],
 ['deflator','NY.GDP.DEFL.KD.ZG','mean',null,null,'GDP deflator inflation','ՀՆԱ դեֆլյատորի գնաճ','%'],
 ['investment','NE.GDI.FTOT.ZS','mean',null,null,'Gross fixed investment / GDP','Հիմնական կապիտալի ներդրումներ / ՀՆԱ','%'],
 ['exports','NE.EXP.GNFS.ZS','mean',null,null,'Exports / GDP','Արտահանում / ՀՆԱ','%'],
 ['exportgrowth','NE.EXP.GNFS.KD.ZG','mean',null,null,'Real export growth','Իրական արտահանման աճ','%'],
 ['imports','NE.IMP.GNFS.ZS','mean',null,null,'Imports / GDP','Ներմուծում / ՀՆԱ','%'],
 ['debt','GC.DOD.TOTL.GD.ZS','last',null,null,'Central government debt / GDP','Կենտրոնական կառավարության պարտք / ՀՆԱ','%'],
 ['balance','GC.BAL.CASH.GD.ZS','mean',null,null,'Central government cash balance / GDP','Կենտրոնական կառավարության դրամական հաշվեկշիռ / ՀՆԱ','%'],
 ['tax','GC.TAX.TOTL.GD.ZS','mean',null,null,'Tax revenue / GDP','Հարկային եկամուտներ / ՀՆԱ','%'],
 ['military','MS.MIL.XPND.GD.ZS','mean',null,null,'Military expenditure / GDP','Ռազմական ծախսեր / ՀՆԱ','%'],
 ['population','SP.POP.TOTL','last',null,null,'Population','Բնակչություն','people'],
 ['migration','SM.POP.NETM','mean',null,null,'Net migration per year','Տարեկան զուտ միգրացիա','people'],
 ['fertility','SP.DYN.TFRT.IN','last',null,null,'Fertility rate','Պտղաբերության գործակից','births/woman'],
 ['education','SE.SEC.ENRR','mean',null,null,'Secondary enrolment (gross)','Միջնակարգ կրթության ընդգրկվածություն','%'],
 ['healthspend','SH.XPD.CHEX.GD.ZS','mean',null,null,'Health expenditure / GDP','Առողջապահության ծախսեր / ՀՆԱ','%']
].map(([id,series,type,domain,scale,en,hy,unit])=>({id,series,type,domain,scale,en,hy,unit}));
const domains={income:{en:'Income & productivity',hy:'Եկամուտներ և արտադրողականություն'},work:{en:'Employment',hy:'Զբաղվածություն'},health:{en:'Health',hy:'Առողջապահություն'},poverty:{en:'Poverty reduction',hy:'Աղքատության նվազում'},prices:{en:'Price stability',hy:'Գների կայունություն'}};
const defaultWeights=Object.fromEntries(Object.keys(domains).map(k=>[k,1]));
const full=['AZE','BLR','EST','GEO','KAZ','KGZ','LVA','LTU','MDA','RUS','TJK','TKM','UKR','UZB'];
const cohorts={region:{codes:full,min:8,en:'All 14 other former Soviet republics',hy:'Նախկին ԽՍՀՄ մյուս 14 հանրապետությունները'},near:{codes:['AZE','GEO','MDA'],min:2,en:'Georgia, Azerbaijan, Moldova',hy:'Վրաստան, Ադրբեջան, Մոլդովա'},world:{codes:['WLD'],min:1,en:'World aggregate',hy:'Համաշխարհային ցուցանիշ'}};
const number=x=>typeof x==='number'&&Number.isFinite(x);
const mean=a=>a.length?a.reduce((s,v)=>s+v,0)/a.length:null;
function median(a){a=[...a].sort((a,b)=>a-b);return a.length?(a[Math.floor((a.length-1)/2)]+a[Math.ceil((a.length-1)/2)])/2:null}
function annual(values,m,y){
 const v=values?.[y],p=values?.[y-1];if(!number(v))return null;
 if(m.type==='mean'||m.type==='last')return v;
 if(m.type==='price')return -Math.abs(v-3); // common reference, not a monetary-policy target claim
 if(!number(p))return null;
 if(m.type==='up'||m.type==='down')return (v-p)*(m.type==='down'?-1:1);
 return p>0?(v/p-1)*100*(m.type==='pctdown'?-1:1):null;
}
function peerValue(panel,m,y,cohort){
 const c=cohorts[cohort]||cohorts.region,vals=c.codes.map(k=>annual(panel?.data?.[k]?.[m.series],m,y)).filter(number);
 return {value:vals.length>=c.min?median(vals):null,n:vals.length};
}
function series(panel,national,record){
 if(panel?.data?.ARM)return panel.data.ARM;
 const o={};for(const s of record.historical||[])o[s.id]={...s.values};for(const s of national.series||[])o[s.id]={...o[s.id],...s.values};return o;
}
function yearRows(panel,arm,m,from,through,cohort){
 const years=[];for(let y=from;y<=through;y++){
 const v=annual(arm[m.series],m,y),b=peerValue(panel,m,y,cohort);
 years.push({year:y,value:v,peer:b.value,peerN:b.n,gap:number(v)&&number(b.value)?v-b.value:null,raw:arm[m.series]?.[y]??null});
 }return years;
}
function scaleScore(gap,scale){return number(gap)&&number(scale)&&scale>0?50+50*Math.tanh(gap/scale):null}
function assess(record,national,panel,start,end,weights=defaultWeights,cohort='region'){
 const arm=series(panel,national,record),last=panel?2025:Math.max(...Object.values(arm).flatMap(s=>Object.keys(s).map(Number))),endObserved=Math.min(end,last);
 const eras=record.eras.map(e=>({...e,from:Math.max(e.start,start),through:Math.min(e.end,endObserved),metrics:{},domains:{}})).filter(e=>e.from<=e.through);
 for(const e of eras)for(const m of specs){
   const rows=yearRows(panel,arm,m,e.from,e.through,cohort),raw=rows.filter(r=>number(r.value)),paired=rows.filter(r=>number(r.gap));
   // Latest levels are descriptive only. No interpolation or comparing uneven endpoints for scores.
   const observed=m.type==='last'?raw.at(-1)?.value??null:mean(raw.map(r=>r.value));
   const covered=paired.length>=Math.max(3,Math.ceil(rows.length*.6));
   e.metrics[m.id]={observed,n:raw.length,total:rows.length,last:raw.at(-1)?.year??null,paired:paired.length,armMatched:mean(paired.map(r=>r.value)),benchmark:mean(paired.map(r=>r.peer)),gap:mean(paired.map(r=>r.gap)),score:covered&&m.domain?scaleScore(mean(paired.map(r=>r.gap)),m.scale):null,covered,rows};
 }
 const eligible=eras.filter(e=>e.through-e.from+1>=3);
 const common=specs.filter(m=>m.domain&&eligible.length>=2&&eligible.every(e=>number(e.metrics[m.id].score)));
 const domainKeys=Object.keys(domains).filter(d=>common.some(m=>m.domain===d));
 for(const e of eras){
  let num=0,den=0;
  for(const d of domainKeys){
   const score=mean(common.filter(m=>m.domain===d).map(m=>e.metrics[m.id].score).filter(number));
   e.domains[d]=eligible.includes(e)?score:null;
   const w=Math.max(0,Number(weights[d])||0);if(eligible.includes(e)&&number(score)&&w){num+=w*score;den+=w}
  }
  e.score=eligible.includes(e)&&den&&domainKeys.filter(d=>(Number(weights[d])||0)>0).length>=2?num/den:null;
 }
 return {eras,common:common.map(m=>m.id),domainKeys,cohort,eligible:eligible.length,last:endObserved,arm,panel:!!panel};
}
const api={specs,domains,defaultWeights,cohorts,annual,peerValue,yearRows,scaleScore,assess};if(typeof module!=='undefined')module.exports=api;else root.APWMacro=api;
})(typeof globalThis!=='undefined'?globalThis:this);
