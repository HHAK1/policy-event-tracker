/* Exact feasibility frontier for a disclosed product–country trade network.
   Current USD accounting, not an estimate of supplier capacity or welfare. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.APWAutonomy=api})(typeof globalThis!=='undefined'?globalThis:this,()=>{
'use strict';
const BASKETS={essential:['1001','2711','31','3004'],industrial:['84','85','87'],broad:['10','27','30','31','84','85','87'],all:['10','27','30','31','71','84','85','87']};
const sum=xs=>xs.reduce((a,b)=>a+b,0), clamp=(x,lo=0,hi=1)=>Math.max(lo,Math.min(hi,x));
function network(data,year,basket,mode,multiplier,flow='M'){
 if(!BASKETS[basket]||!['current','history'].includes(mode)||!Number.isFinite(multiplier)||multiplier<1||!['M','X'].includes(flow))throw Error('Invalid network settings');
 return BASKETS[basket].map(code=>{
  const product=data.detail[code],o=product?.years?.[String(year)]?.[flow];
  if(o?.status!=='retained'||!(o.world>0))throw Error('Missing product observation '+code);
  const base=new Map(o.rows.filter(r=>r[2]>0).map(r=>[r[0],{country:r[0],name:r[1],base:r[2],peak:r[2],current:true}]));
  if(mode==='history')for(const y of data.detail_years.filter(y=>y<year)){
   const obs=product.years[String(y)]?.[flow];
   if(obs?.status!=='retained')continue;
   for(const [country,name,v] of obs.rows)if(v>0){
    const l=base.get(country);
    if(l)l.peak=Math.max(l.peak,v);
    else base.set(country,{country,name,base:0,peak:v,current:false});
   }
  }
  const lanes=[...base.values()].sort((a,b)=>a.country.localeCompare(b.country)),d=sum(lanes.map(l=>l.base));
  if(!(d>0)||d>o.world*1.0000001)throw Error('Unusable denominator '+code);
  return {code,label:product.label,d,world:o.world,coverage:d/o.world,lanes:lanes.map(l=>({...l,b:l.base/d,u:Math.min(1,l.peak*multiplier/d)}))};
 });
}
// Limit the share of every monitored lane (all partners or a single target).
// At z, minimal switched value equals sum of positive excesses of baseline shares.
// Feasibility iff total capped capacity reaches one. This is both necessary and sufficient.
function requirements(products,z,target='ALL'){
 const rows=products.map(p=>{
  const limits=p.lanes.map(l=>target==='ALL'||l.country===target?Math.min(l.u,z):l.u);
  const capacity=sum(limits),moving=sum(p.lanes.map((l,i)=>Math.max(0,l.b-limits[i])));
  return {code:p.code,limits,capacity,moving,deficit:Math.max(0,1-capacity)};
 });
 return {rows,feasible:rows.every(r=>r.capacity>=1-1e-12),moving:sum(rows.map((r,i)=>r.moving*products[i].d)),total:sum(products.map(p=>p.d))};
}
function maxShare(products,target='ALL'){return Math.max(0,...products.flatMap(p=>p.lanes.filter(l=>target==='ALL'||l.country===target).map(l=>l.b)))}
function allocate(products,z,target='ALL'){
 const req=requirements(products,z,target);
 if(!req.feasible)throw Error('Infeasible allocation');
 return products.map((p,i)=>{
  const {limits}=req.rows[i],x=p.lanes.map((l,j)=>Math.min(l.b,limits[j])),left=Math.max(0,1-sum(x));
  const headroom=limits.map((u,j)=>Math.max(0,u-x[j])),head=sum(headroom);
  if(left>1e-9&&head<=0)throw Error('Insufficient capacity');
  // Deterministic minimum-change allocation: distribute released mass in
  // proportion to unused allowable headroom. There can be many optima.
  if(head>0)for(let j=0;j<x.length;j++)x[j]+=left*headroom[j]/head;
  return {...p,lanes:p.lanes.map((l,j)=>({...l,x:x[j]}))};
 });
}
function optimize(products,budget,target='ALL'){
 if(!Number.isFinite(budget)||budget<0||budget>1)throw Error('Invalid switch budget');
 const total=sum(products.map(p=>p.d)),initial=maxShare(products,target);
 let lo=0,hi=initial;
 const feasible=z=>{const r=requirements(products,z,target);return r.feasible&&r.moving<=budget*total+1e-8};
 if(!feasible(hi))throw Error('Baseline infeasible');
 for(let i=0;i<60;i++){let mid=(lo+hi)/2;if(feasible(mid))hi=mid;else lo=mid;}
 const rows=allocate(products,hi,target);
 return {limit:hi,lower:lo,initial,total,moving:sum(rows.map(p=>p.d*sum(p.lanes.map(l=>Math.max(0,l.b-l.x))))),products:rows};
}
function shortage(share,q,k){return Math.max(0,q*share-k*(1-share))}
function evaluate(products,q,k,field='x'){
 if(q<0||q>1||k<0||!Number.isFinite(q)||!Number.isFinite(k))throw Error('Invalid shock');
 const partners=[...new Set(products.flatMap(p=>p.lanes.map(l=>l.country)))].sort();
 const perProduct=products.map(p=>{
  const lanes=p.lanes.map(l=>({country:l.country,share:l[field],gap:shortage(l[field],q,k)})).sort((a,b)=>b.share-a.share||a.country.localeCompare(b.country));
  return {code:p.code,d:p.d,coverage:p.coverage,max:lanes[0].share,worst:lanes[0].country,gap:lanes[0].gap,russia:lanes.find(l=>l.country==='RUS')?.share??0};
 });
 const total=sum(products.map(p=>p.d));
 const shocks=partners.map(country=>{
  const gaps=products.map(p=>shortage(p.lanes.find(l=>l.country===country)?.[field]??0,q,k));
  return {country,loss:sum(gaps.map((g,i)=>g*products[i].d)),worst:Math.max(...gaps),gaps};
 }).sort((a,b)=>b.loss-a.loss||a.country.localeCompare(b.country));
 return {perProduct,shocks,worst:Math.max(...perProduct.map(p=>p.gap)),basketWorst:shocks[0].loss/total,basketPartner:shocks[0].country,russia:sum(perProduct.map(p=>p.russia*p.d))/total,total};
}
// Find the capacity multiplier required to achieve a universal share ceiling,
// on the candidate lanes only, even with unlimited switching budget.
function requiredMultiple(products,z,target='ALL'){
 if(z<0||z>1)throw Error('Invalid share ceiling');
 const feasible=m=>products.every(p=>sum(p.lanes.map(l=>Math.min(l.peak*m/p.d,target==='ALL'||l.country===target?z:1)))>=1-1e-12);
 if(feasible(1))return 1;
 if(!feasible(1e9))return null;
 let lo=1,hi=1e9;for(let i=0;i<65;i++){const m=(lo+hi)/2;if(feasible(m))hi=m;else lo=m}return hi;
}
function frontier(products,budgets,q,k,target='ALL'){
 return budgets.map(b=>{const sol=optimize(products,b,target),metrics=evaluate(sol.products,q,k);
 return {budget:b,moving:sol.moving,limit:sol.limit,worst:metrics.worst,basketWorst:metrics.basketWorst,russia:metrics.russia}});
}
// Chronological lane-envelope diagnostic. Test t+1 actual named flows against
// t-only (or expanding history through t) lane values; never use future data.
function backtest(data,basket,mode,multiplier,flow='M'){
 const years=data.detail_years.slice().sort((a,b)=>a-b),results=[];
 for(let i=1;i<years.length;i++){
  const year=years[i],base=network(data,years[i-1],basket,mode,multiplier,flow);
  const actual=network(data,year,basket,'current',1,flow);
  const parts=actual.map((p,j)=>{
   const caps=new Map(base[j].lanes.map(l=>[l.country,l.peak*multiplier]));
   let unseen=0,above=0;
   for(const l of p.lanes){if(!caps.has(l.country))unseen+=l.base;else above+=Math.max(0,l.base-caps.get(l.country))}
   return {code:p.code,total:p.d,unseen,above};
  });
  const total=sum(parts.map(p=>p.total)),unseen=sum(parts.map(p=>p.unseen)),above=sum(parts.map(p=>p.above));
  results.push({from:years[i-1],year,total,unseen,above,unseenShare:unseen/total,aboveShare:above/total,parts});
 }
 return results;
}
return {BASKETS,network,requirements,allocate,optimize,shortage,evaluate,requiredMultiple,frontier,backtest};
});
