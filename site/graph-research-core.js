'use strict';
((root)=>{
function factorial(n){let out=1;for(let i=2;i<=n;i++)out*=i;return out}
function votingGame(groups,quota){
 const g=groups.filter(x=>x.seats>0),n=g.length,total=g.reduce((s,x)=>s+x.seats,0);
 if(!Number.isInteger(quota)||quota<1||quota>total||n>18)throw Error('Invalid quota or parliamentary size');
 const swings=Array(n).fill(0),shapley=Array(n).fill(0),winning=[],minimal=[];
 for(let mask=0;mask<2**n;mask++){
   let size=0,seats=0,ids=[];for(let i=0;i<n;i++)if(mask&(1<<i)){size++;seats+=g[i].seats;ids.push(g[i].id)}
   if(seats>=quota){const critical=g.every((x,i)=>!(mask&(1<<i))||seats-x.seats<quota);const c={ids,seats,excess:seats-quota};winning.push(c);if(critical)minimal.push(c)}
   else for(let i=0;i<n;i++)if(!(mask&(1<<i))&&seats+g[i].seats>=quota){swings[i]++;shapley[i]+=factorial(size)*factorial(n-size-1)/factorial(n)}
 }
 const sum=swings.reduce((a,b)=>a+b,0);
 return {total,quota,winning:winning.length,coalitions:2**n,minimal:minimal.sort((a,b)=>a.seats-b.seats||a.ids.join().localeCompare(b.ids.join())),
  parties:g.map((x,i)=>({...x,seatShare:100*x.seats/total,swings:swings[i],banzhaf:sum?100*swings[i]/sum:0,shapley:100*shapley[i],veto:total-x.seats<quota,solo:x.seats>=quota}))}
}
function selectEdges(w,mode,focus,limit=28){
 let all=w.edges.filter(e=>mode==='backbone'?e.supported:e.observed>=3);
 if(focus!=='all')all=all.filter(e=>e.a===focus||e.b===focus);
 return all.slice().sort((a,b)=>mode==='backbone'?a.q_by-b.q_by||b.observed-a.observed:b.fractional-a.fractional||b.observed-a.observed).slice(0,limit);
}
const api={votingGame,selectEdges};if(typeof module!=='undefined')module.exports=api;else root.APWGraphCore=api;
})(typeof globalThis!=='undefined'?globalThis:this);
