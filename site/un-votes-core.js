'use strict';
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.APWUNVotes=factory()})(typeof window==='undefined'?globalThis:window,()=>{
 const classes=['Y','N','A'],index={Y:0,N:1,A:2};
 function select(data,lo,hi,topic='all'){return data.ballots.filter(r=>+r[0].slice(0,4)>=lo&&+r[0].slice(0,4)<=hi&&(topic==='all'||r[4].includes(topic)))}
 function pair(rows,a,b){
  const matrix=Array.from({length:3},()=>[0,0,0]);let aCast=0,bCast=0,aNonvote=0,bNonvote=0;
  for(const r of rows){const x=r[5][a],y=r[5][b],i=index[x],j=index[y];if(i!==undefined)aCast++;if(j!==undefined)bCast++;if(x==='X')aNonvote++;if(y==='X')bNonvote++;if(i!==undefined&&j!==undefined)matrix[i][j]++}
  const n=matrix.flat().reduce((s,v)=>s+v,0),same=classes.reduce((s,_,i)=>s+matrix[i][i],0),opposed=matrix[0][1]+matrix[1][0],abstentionDiff=n-same-opposed;
  const agreement=n?same/n:null;
  const expected=n?matrix.reduce((s,row,i)=>s+row.reduce((p,v)=>p+v,0)*matrix.reduce((p,r)=>p+r[i],0),0)/n**2:null;
  const kappa=n&&expected<1-1e-12?(agreement-expected)/(1-expected):null;
  return {n,matrix,same,opposed,abstentionDiff,agreement,expected,kappa,aCast,bCast,aNonvote,bNonvote,total:rows.length};
 }
 function ranking(rows,codes,anchor='ARM'){const a=codes.indexOf(anchor);return codes.map((code,i)=>({code,...pair(rows,a,i)})).filter(x=>x.code!==anchor).sort((a,b)=>(b.kappa??-2)-(a.kappa??-2)||b.n-a.n||a.code.localeCompare(b.code))}
 function graph(rows,codes,focal,threshold=.2,min=20){
  const edges=[],map=new Map();for(let i=0;i<focal.length;i++)for(let j=i+1;j<focal.length;j++){
    const a=focal[i],b=focal[j],p=pair(rows,codes.indexOf(a),codes.indexOf(b));
    if(p.n>=min&&p.kappa!==null&&Math.abs(p.kappa)>=threshold){const e={a,b,...p,sign:p.kappa>=0?1:-1};edges.push(e);map.set(a+':'+b,e.sign);map.set(b+':'+a,e.sign)}
  }
  let balanced=0,unbalanced=0;for(let i=0;i<focal.length;i++)for(let j=i+1;j<focal.length;j++)for(let k=j+1;k<focal.length;k++){const a=focal[i],b=focal[j],c=focal[k],x=map.get(a+':'+b),y=map.get(b+':'+c),z=map.get(a+':'+c);if(x&&y&&z){if(x*y*z===1)balanced++;else unbalanced++}}
  return {edges,positive:edges.filter(x=>x.sign>0).length,negative:edges.filter(x=>x.sign<0).length,balanced,unbalanced};
 }
 function profiles(rows,codes,anchor,countryA,countryB,lo,hi){
  const a=codes.indexOf(anchor),b=codes.indexOf(countryA),c=codes.indexOf(countryB),out=[];
  for(let year=lo;year<=hi;year++){const subset=rows.filter(r=>+r[0].slice(0,4)===year);out.push({year,A:pair(subset,a,b),B:pair(subset,a,c)})}
  return out;
 }
 function relative(rows,a,b,c){
  let both=0,onlyA=0,onlyB=0,neither=0;
  for(const r of rows){const x=r[5][a],y=r[5][b],z=r[5][c];if([x,y,z].some(v=>index[v]===undefined))continue;const m=x===y,n=x===z;if(m&&n)both++;else if(m)onlyA++;else if(n)onlyB++;else neither++}
  const n=both+onlyA+onlyB+neither;return {n,both,onlyA,onlyB,neither,gap:n?(onlyA-onlyB)/n:null};
 }
 // Exact-title recurring-resolution analysis. The same three cast-vote
 // denominator is used throughout. No fuzzy text or ideological labels.
 function familyKey(title){return title.normalize('NFKC').trim().replace(/\s+/gu,' ').toLowerCase()}
 function agendaChange(before,after,anchor,a,b){
  const valid=r=>[anchor,a,b].every(i=>index[r[5][i]]!==undefined);
  const gap=r=>Number(r[5][anchor]===r[5][a])-Number(r[5][anchor]===r[5][b]);
  const group=rs=>{const m=new Map();for(const r of rs.filter(valid)){
   const key=familyKey(r[3]);if(!m.has(key))m.set(key,[]);m.get(key).push(r);
  }return m};
  const avg=rs=>rs.length?rs.reduce((sum,r)=>sum+gap(r),0)/rs.length:null;
  const x=group(before),y=group(after),all0=[...x.values()].flat(),all1=[...y.values()].flat();
  const common=[...x.keys()].filter(k=>y.has(k)).sort(),n0=common.reduce((n,k)=>n+x.get(k).length,0),n1=common.reduce((n,k)=>n+y.get(k).length,0);
  const raw0=avg(all0),raw1=avg(all1),rawDelta=raw0===null||raw1===null?null:raw1-raw0;
  const result={total0:before.length,total1:after.length,n0:all0.length,n1:all1.length,matched0:n0,matched1:n1,familyCount:common.length,families0:x.size,families1:y.size,raw0,raw1,rawDelta,within:null,mix:null,residual:null,matchedGap0:null,matchedGap1:null,equalFamilyChange:null,families:[]};
  if(!common.length)return result;
  result.families=common.map(key=>{
   const r0=x.get(key),r1=y.get(key),g0=avg(r0),g1=avg(r1),w0=r0.length/n0,w1=r1.length/n1;
   return {key,title:r1[0][3],n0:r0.length,n1:r1.length,g0,g1,w0,w1,within:(w0+w1)/2*(g1-g0),mix:(g0+g1)/2*(w1-w0),rows0:r0,rows1:r1};
  });
  const sum=f=>result.families.reduce((n,r)=>n+f(r),0);
  result.within=sum(r=>r.within);
  result.mix=sum(r=>r.mix);
  result.matchedGap0=sum(r=>r.w0*r.g0);
  result.matchedGap1=sum(r=>r.w1*r.g1);
  result.equalFamilyChange=sum(r=>r.g1-r.g0)/common.length;
  result.residual=rawDelta-(result.matchedGap1-result.matchedGap0);
  return result;
 }
 function distribution(rows,i){const c={Y:0,N:0,A:0,X:0,'-':0};for(const r of rows)c[r[5][i]]++;return c}
 return {select,pair,ranking,graph,profiles,relative,distribution,familyKey,agendaChange};
});
