'use strict';
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory(require('./un-votes-core.js'));else root.APWGeopolitical=factory(root.APWUNVotes)})(typeof window==='undefined'?globalThis:window,U=>{
 const present=v=>typeof v==='number'&&Number.isFinite(v);
 const val=(rows,code,flow)=>{const a=rows.filter(r=>r[1]===code&&r[3]===flow&&r[0]!==0);return a.length===1?a[0][4]:null};
 function tradeYear(data,year,code,flow='total'){
  const entry=data?.years?.[year];if(entry?.status!=='retained')return {value:null,world:null,share:null,x:null,m:null};
  const rows=entry.rows,x=val(rows,code,'X'),m=val(rows,code,'M'),wx=rows.find(r=>r[0]===0&&r[3]==='X')?.[4],wm=rows.find(r=>r[0]===0&&r[3]==='M')?.[4];
  const value=flow==='X'?x:flow==='M'?m:present(x)&&present(m)?x+m:null;
  const world=flow==='X'?wx:flow==='M'?wm:present(wx)&&present(wm)?wx+wm:null;
  return {value,world,share:present(value)&&world>0?value/world:null,x,m,wx,wm};
 }
 function allTrade(data,year,flow){
  const rows=data?.years?.[year]?.rows||[],names=new Map();
  for(const r of rows)if(r[0]!==0&&r[1])names.set(r[1],r[2]);
  return [...names].map(([code,name])=>({code,name,...tradeYear(data,year,code,flow)})).filter(r=>present(r.share)).sort((a,b)=>b.share-a.share||a.code.localeCompare(b.code));
 }
 function yearVotes(un,year,code){
  const a=un.country_codes.indexOf('ARM'),b=un.country_codes.indexOf(code);
  if(a<0||b<0)return {n:0,kappa:null,agreement:null,opposed:0,total:0};
  return U.pair(U.select(un,year,year),a,b);
 }
 function record(trade,un,attention,year,c,flow='total'){
  const t=tradeYear(trade,year,c.code,flow),v=yearVotes(un,year,c.code),a=attention.years[year],count=a?.counts[c.code]??null,n=a?.families||0;
  return {...c,trade:t.share,value:t.value,details:t,vote:v.n>=20?v.kappa:null,agreement:v.n>=20?v.agreement:null,votes:v.n,rawVote:v,attention:n&&present(count)?count/n:null,mentions:count,families:n};
 }
 function panel(trade,un,attention,year,flow){return attention.countries.map(c=>record(trade,un,attention,year,c,flow))}
 function ranks(values){
  const sorted=values.map((v,i)=>({v,i})).sort((a,b)=>b.v-a.v),out=[];
  for(let i=0;i<sorted.length;){let j=i+1;while(j<sorted.length&&sorted[j].v===sorted[i].v)j++;for(let k=i;k<j;k++)out[sorted[k].i]=(i+j+1)/2;i=j}return out;
 }
 function association(rows,a,b){
  const common=rows.filter(r=>present(r[a])&&present(r[b])),n=common.length;
  if(n<5)return {n,rho:null,overlap:null,common:common.map(r=>r.code)};
  const x=ranks(common.map(r=>r[a])),y=ranks(common.map(r=>r[b])),center=(n+1)/2;
  const dot=x.reduce((s,v,i)=>s+(v-center)*(y[i]-center),0),sx=x.reduce((s,v)=>s+(v-center)**2,0),sy=y.reduce((s,v)=>s+(v-center)**2,0);
  // Top quintile with boundary ties retained, not arbitrary name-breaking.
  const k=Math.max(1,Math.ceil(n/5)),top=key=>{const cutoff=common.map(r=>r[key]).sort((a,b)=>b-a)[k-1];return new Set(common.filter(r=>r[key]>=cutoff).map(r=>r.code))};
  const X=top(a),Y=top(b),intersection=[...X].filter(c=>Y.has(c)).length,union=new Set([...X,...Y]).size;
  return {n,rho:sx&&sy?dot/Math.sqrt(sx*sy):null,overlap:sx&&sy?intersection/union:null,common:common.map(r=>r.code),topA:[...X],topB:[...Y]};
 }
 function change(a,b){const diff=(x,y)=>present(x)&&present(y)?y-x:null;return {trade:diff(a.trade,b.trade),vote:diff(a.vote,b.vote),attention:diff(a.attention,b.attention)}}
 return {present,tradeYear,allTrade,yearVotes,record,panel,ranks,association,change};
});
