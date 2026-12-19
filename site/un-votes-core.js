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
 function distribution(rows,i){const c={Y:0,N:0,A:0,X:0,'-':0};for(const r of rows)c[r[5][i]]++;return c}
 return {select,pair,ranking,graph,profiles,relative,distribution};
});
