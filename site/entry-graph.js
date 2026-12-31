(()=>{'use strict';const $=id=>document.getElementById(id);if(!$('eg-status'))return;
const pct=x=>(100*x).toFixed(2)+'%',num=x=>Number(x).toLocaleString('en-US'),fmt=x=>Number(x).toFixed(3);
function cell(tag,v){const e=document.createElement(tag);e.textContent=v;return e}
function row(values){const e=document.createElement('tr');values.forEach(v=>e.append(cell('td',v)));return e}
function fill(id,entries,fn){const t=$(id);t.replaceChildren();entries.forEach(r=>t.append(row(fn(r))))}
function bar(box,label,x,max,color){const b=cell('div',label);b.style.margin='6px 0';const t=document.createElement('div');t.style.cssText='height:9px;background:rgba(127,127,127,.15);border-radius:3px;overflow:hidden';const e=document.createElement('div');e.style.cssText='height:9px;background:'+color+';width:'+Math.min(100,x/max*100)+'%';t.append(e);b.append(t);box.append(b)}
function path(d){
 const q=d.graph_examples[Number($('eg-example').value)||0],box=$('eg-path');box.replaceChildren();if(!q)return;
 const desc=cell('p',q.year+' · '+q.hs+' → '+q.country+' · '+(q.entered?'threshold crossed':'threshold not crossed')+' · recorded $'+num(q.actual_usd_thousand*1000));box.append(desc);
 const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 640 185');svg.setAttribute('role','img');svg.setAttribute('aria-label','Observed three-hop path from '+q.hs+' to '+q.country+', candidate direct edge dashed');svg.style.width='100%';
 const add=(name,attrs,text)=>{const e=document.createElementNS(ns,name);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v));if(text)e.textContent=text;svg.append(e);return e};
 const nodes=[[80,55,q.hs,'Product'],[255,55,q.intermediate_country,'Market'],[415,55,q.intermediate_hs,'Product'],[560,55,q.country,'Candidate market']];
 for(let i=0;i<3;i++)add('line',{x1:nodes[i][0]+15,y1:55,x2:nodes[i+1][0]-15,y2:55,stroke:'#8198ad','stroke-width':3});
 add('path',{d:'M 80 75 Q 320 177 560 75',fill:'none',stroke:'#c79854','stroke-width':2,'stroke-dasharray':'7 5'});
 nodes.forEach(([x,y,a,b],i)=>{add('circle',{cx:x,cy:y,r:13,fill:i%2?'#df9e4b':'#2999b5'});add('text',{x,y:y-23,'text-anchor':'middle',fill:'currentColor','font-size':11},a.length>23?a.slice(0,20)+'…':a);add('text',{x,y:y+30,'text-anchor':'middle',fill:'currentColor','font-size':11},b)});
 add('text',{x:320,y:155,'text-anchor':'middle',fill:'currentColor','font-size':12},'Candidate edge (not previously active)');box.append(svg);
 box.append(cell('small','Products: '+q.product+'; intermediate '+q.intermediate_product+'. '+q.path_count+' distinct three-hop paths; model score '+pct(q.predicted)+' (not calibrated).'));
}
function render(d){
 const [th,s]=$('eg-spec').value.split('|'),task=$('eg-task').value;
 const q=d.metrics.filter(r=>r.threshold===Number(th)&&r.scope===s&&r.task===task),chart=$('eg-metrics');chart.replaceChildren();
 const max=Math.max(.001,...q.map(r=>r.ap),...q.map(r=>r.prevalence));for(const y of [...new Set(q.map(r=>r.year))]){chart.append(cell('h4',y+(y===2022?' · validation':' · holdout')));const a=q.filter(r=>r.year===y);bar(chart,'Observed event frequency '+pct(a[0].prevalence),a[0].prevalence,max,'#8894a0');a.forEach(r=>bar(chart,(r.model==='baseline'?'Conventional baseline':'Baseline + graph')+' · AP '+pct(r.ap),r.ap,max,r.model==='baseline'?'#2999b5':'#df9e4b'))}
 fill('eg-ranks',q,r=>[r.year+' · '+r.model,num(r.n),num(r.events),fmt(r.auc),r.top100_hits??'—',r.top100_precision==null?'—':pct(r.top100_precision)]);
 fill('eg-audit',d.audit.filter(r=>r.threshold===Number(th)&&r.scope===s),r=>[r.year,num(r.candidates),num(r.entries),num(r.all_entries),r.durable==null?'Censored':pct(r.durable/r.entries)+' ('+num(r.durable)+')']);
 $('eg-status').textContent='Frozen model fit · '+q.length+' model/year comparisons';$('eg-body').hidden=false;
}
fetch('entry-graph-data.json').then(r=>{if(!r.ok)throw Error('fetch');return r.json()}).then(d=>{
 for(const [i,r] of d.graph_examples.entries()){const o=cell('option',r.year+' · '+r.hs+' → '+r.country+' · '+(r.entered?'entry':'non-entry'));o.value=String(i);$('eg-example').append(o)}
 $('eg-example').addEventListener('change',()=>path(d));path(d);
 fill('eg-nonlinear',d.nonlinear_sensitivity,r=>[r.year,r.model.replaceAll('_',' '),pct(r.ap),fmt(r.auc),r.top100_hits]);
 fill('eg-domestic',d.domestic_estimates.filter(r=>r.prior_controls),r=>[{real_next:'Next-year real volume',jobs_next:'Next-year employment',hhi_change:'Contemporaneous destination HHI change'}[r.outcome],r.scope==='all'?'All markets':'Exclude Russia',fmt(r.beta),fmt(r.lo)+' to '+fmt(r.hi),r.n]);
 ['eg-spec','eg-task'].forEach(id=>$(id).addEventListener('change',()=>render(d)));render(d);
}).catch(()=>{$('eg-status').textContent='Data unavailable; download research source below.'});
})();
