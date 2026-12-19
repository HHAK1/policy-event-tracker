'use strict';
((root)=>{
function merged(record, national){
 const map={};
 for(const s of record.historical)map[s.id]={...s.values};
 for(const s of national.series)map[s.id]={...map[s.id],...Object.fromEntries(Object.entries(s.values).filter(([,v])=>Number.isFinite(v)))};
 return map;
}
const metrics=[
 {id:'growth',series:'NY.GDP.MKTP.KD.ZG',type:'mean',en:'Real GDP growth',hy:'ՀՆԱ իրական աճ',unit:'%',direction:1},
 {id:'jobs',series:'SL.UEM.TOTL.ZS',type:'change',en:'Unemployment reduction per year',hy:'Գործազրկության տարեկան նվազում',unit:'pp/yr',direction:-1},
 {id:'health',series:'SP.DYN.LE00.IN',type:'change',en:'Life expectancy gain per year',hy:'Կյանքի տևողության տարեկան աճ',unit:'yr/yr',direction:1}
];
function observations(values,start,end){
 return Object.entries(values||{}).map(([year,v])=>({year:+year,v})).filter(x=>x.year>=start&&x.year<=end&&Number.isFinite(x.v)).sort((a,b)=>a.year-b.year);
}
function measure(values,metric,start,end){
 const rows=observations(values,start,end);
 if(rows.length<3)return {value:null,n:rows.length,start:rows[0]?.year,end:rows.at(-1)?.year};
 const first=rows[0],last=rows.at(-1);
 const v=metric.type==='mean'?rows.reduce((s,x)=>s+x.v,0)/rows.length:(last.v-first.v)/(last.year-first.year)*metric.direction;
 return {value:v,n:rows.length,start:first.year,end:last.year,first:first.v,last:last.v};
}
function eraScores(record,national,start,end,weights={growth:1,jobs:1,health:1}){
 const series=merged(record,national),eras=record.eras.map(e=>({...e,from:Math.max(start,e.start),through:Math.min(end,e.end),metrics:{}})).filter(e=>e.from<=e.through);
 for(const e of eras)for(const m of metrics)e.metrics[m.id]=measure(series[m.series],m,e.from,e.through);
 // Exactly the same set of qualifying metrics for all eras with sufficient data.
 const eligible=eras.filter(e=>metrics.some(m=>(weights[m.id]||0)>0&&e.metrics[m.id].value!==null));
 const common=metrics.filter(m=>(weights[m.id]||0)>0&&eligible.length>=2&&eligible.every(e=>e.metrics[m.id].value!==null));
 const weight=common.reduce((a,m)=>a+weights[m.id],0);
 for(const e of eras){
  e.score=null;e.compared=0;
  if(!eligible.includes(e)||!weight)continue;
  let points=0;
  for(const m of common){
   const v=e.metrics[m.id].value;let n=0;
   for(const other of eligible)if(other!==e){const dif=v-other.metrics[m.id].value;n+=Math.abs(dif)<1e-9?.5:dif>0?1:0}
   const percentile=100*n/(eligible.length-1);e.metrics[m.id].percentile=percentile;points+=weights[m.id]*percentile;
  }
  e.score=points/weight;e.compared=common.length;
 }
 return {eras,common:common.map(m=>m.id),cohort:eligible.length};
}
function trajectory(record,start,end){
 const rows=record.observations.filter(o=>+o.date.slice(0,4)>=start&&+o.date.slice(0,4)<=end).sort((a,b)=>a.date.localeCompare(b.date)||a.id.localeCompare(b.id));
 const groups={};for(const r of rows.filter(x=>x.compare)){const k=r.actor+'|'+r.topic;(groups[k]??=[]).push(r)}
 const pairs=[];for(const rs of Object.values(groups))for(let i=1;i<rs.length;i++){const a=rs[i-1],b=rs[i];if(a.date!==b.date)pairs.push({a,b,changed:a.direction!==b.direction})}
 const actors={};for(const e of (record.actors||record.eras)){const ps=pairs.filter(p=>p.a.actor===e.id);actors[e.id]={n:ps.length,changed:ps.filter(p=>p.changed).length,consistency:ps.length?100*ps.filter(p=>!p.changed).length/ps.length:null}}
 return {rows,pairs,actors};
}
function trade(record,start,end){return record.trade.rows.filter(r=>r.year>=start&&r.year<=end).map(r=>({...r,russiaShare:100*r.russia/r.total,euShare:100*r.eu/r.total}))}
function projects(record,start,end){return record.projects.filter(p=>+p.announced.slice(0,4)<=end&&p.milestones.some(m=>+m.date.slice(0,4)>=start&&+m.date.slice(0,4)<=end)).map(p=>{const milestones=p.milestones.filter(m=>+m.date.slice(0,4)<=end),last=milestones.at(-1);const overdue=last.date>p.deadline;return {...p,milestones,overdue,days:overdue?Math.round((Date.parse(last.date)-Date.parse(p.deadline))/86400000):null}})}
const api={metrics,merged,observations,measure,eraScores,trajectory,trade,projects};if(typeof module!=='undefined')module.exports=api;else root.APWLeadership=api;
})(typeof globalThis!=='undefined'?globalThis:this);
