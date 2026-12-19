'use strict';
((root)=>{
function merged(record, national){
 const map={};
 for(const s of record.historical)map[s.id]={...s.values};
 for(const s of national.series)map[s.id]={...map[s.id],...Object.fromEntries(Object.entries(s.values).filter(([,v])=>Number.isFinite(v)))};
 return map;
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
const api={merged,trajectory,trade,projects};if(typeof module!=='undefined')module.exports=api;else root.APWLeadership=api;
})(typeof globalThis!=='undefined'?globalThis:this);
