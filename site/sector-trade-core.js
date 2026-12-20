'use strict';
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.APWSectorTrade=api;})(typeof window!=='undefined'?window:globalThis,function(){
 const chapters=['10','27','30','31','71','84','85','87'];
 const row=(d,c)=>d?.status==='retained'?d.rows.find(r=>r[0]===c):null;
 const dataFor=(data,c,y,f)=>data.detail[c]?.years[String(y)]?.[f];
 function stress(d,c,q,expansion){
   const target=row(d,c);if(!target||!Number.isFinite(d.world)||d.world<=0)return null;
   const others=d.rows.filter(r=>r[0]!==c).reduce((s,r)=>s+r[2],0);
   const exposed=q*target[2],replacement=Math.min(exposed,expansion*others);
   return {exposed,others,replacement,remaining:Math.max(0,exposed-replacement),fraction:exposed/d.world,
           required:others>0?exposed/others:null,world:d.world};
 }
 function overlap(a,b){
   if(a?.status!=='retained'||b?.status!=='retained')return null;
   const bm=new Map(b.rows.map(r=>[r[0],r[3]]));
   const observed=a.rows.reduce((s,r)=>s+(bm.has(r[0])?Math.min(r[3],bm.get(r[0])):0),0);
   return {low:observed,high:Math.min(1,observed+1-a.coverage+1-b.coverage)};
 }
 function basket(data,y,f,c,q,expansion){
   const items=chapters.map(k=>({code:k,metrics:stress(dataFor(data,k,y,f),c,q,expansion)}));
   const observed=items.filter(x=>x.metrics),sum=key=>observed.reduce((t,x)=>t+x.metrics[key],0);
   return {items,n:observed.length,exposed:sum('exposed'),replacement:sum('replacement'),remaining:sum('remaining'),world:sum('world')};
 }
 function matrix(data,y,f){
   const ds=chapters.map(c=>[c,dataFor(data,c,y,f)]),totals=new Map();
   for(const [c,d] of ds)if(d?.status==='retained')for(const [iso,,v] of d.rows)totals.set(iso,(totals.get(iso)||0)+v);
   const countries=[...totals].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])).slice(0,9).map(r=>r[0]);
   return {countries,rows:ds.map(([code,d])=>({code,d,cells:countries.map(c=>row(d,c)?.[3]??null)}))};
 }
 return {chapters,row,dataFor,stress,overlap,basket,matrix};
});
