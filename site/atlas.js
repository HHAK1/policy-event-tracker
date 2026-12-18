'use strict';
(()=>{
const $=id=>document.getElementById(id);
let saved;try{saved=localStorage.getItem('apw-language')}catch{}
const lang=(new URLSearchParams(location.search).get('lang')||saved)==='en'?'en':'hy';
try{localStorage.setItem('apw-language',lang)}catch{}
const T=(en,hy)=>lang==='hy'?hy:en;
document.documentElement.lang=lang;$('lang-'+lang).setAttribute('aria-current','page');
if(lang==='hy')document.querySelectorAll('[data-hy]').forEach(x=>x.textContent=x.dataset.hy);
document.querySelectorAll('a[href$=".html"],a[href*=".html#"]').forEach(a=>{const u=new URL(a.href);if(u.origin===location.origin){u.searchParams.set('lang',lang);a.href=u.href}});
const v=new URL(document.currentScript.src).searchParams.get('v')||'dev';
const get=async name=>{const r=await fetch('data/'+name+'?v='+encodeURIComponent(v));if(!r.ok)throw Error(name+' unavailable');return r.json()};
const fmt=n=>Number(n).toLocaleString('en-US');
const percent=(n,d)=>d?100*n/d:0;
const rate=(n,d)=>d?percent(n,d).toFixed(1)+'%':'—';
const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const add=(m,key)=>m.set(key,(m.get(key)||0)+1);
const offices={pm:T('Prime minister','Վարչապետ'),president:T('President','Նախագահ')};
const sections={'press-release':T('Press releases','Մամուլի հաղորդագրություններ'),'statements-and-messages':T('Statements / speeches','Հայտարարություններ / ելույթներ'),'interviews-and-press-conferences':T('Interviews / press conferences','Հարցազրույցներ / ասուլիսներ')};
const languages={all:T('Both (family-level union)','Երկուսն էլ՝ ընտանիքներով'),hy:T('Armenian','Հայերեն'),en:T('English','Անգլերեն')};
let atlas,pubs,entities,topics,filtered=[],focal=[],edges=[],topic=null,pair=null,page=12,modelTopic=0;
const label=id=>(entities.get(id)||topics.get(id)||{})[lang]||id;
const entityKind=id=>entities.get(id)?.kind;
const opts=(id,entries,selected)=>{const node=$(id);node.replaceChildren(...entries.map(([value,name])=>{let o=document.createElement('option');o.value=value;o.textContent=name;return o}));node.value=selected};
const empty=text=>'<p class="atlas-empty">'+escape(text)+'</p>';
const bar=(n,archive=false)=>'<div class="track'+(archive?' archive':'')+'"><i style="width:'+Math.min(100,Math.max(0,n))+'%"></i></div>';
const svg=(body,view='0 0 640 360',aria='')=>'<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+view+'" role="img" aria-label="'+escape(aria)+'">'+body+'</svg>';
function initialize(a,p){
 atlas=a;pubs=new Map(p.map(r=>[r.source,r]));entities=new Map(a.entities.map(e=>[e.id,e]));topics=new Map(a.topics.map(e=>[e.id,e]));
 if(a.editions!==p.length||a.families_count!==a.families.length||a.families.some(f=>f.editions.some(e=>!pubs.has(e.source))))throw Error('Corpus mismatch');
 $('hero-families').textContent=fmt(a.families_count);$('hero-editions').textContent=fmt(a.editions);$('hero-period').textContent=a.earliest.slice(0,4)+'–'+a.latest.slice(0,4);
 $('atlas-status').textContent=T('Frozen official listing archive: ','Պաշտոնական հրապարակումների ֆիքսված արխիվ՝ ')+a.earliest+' — '+a.latest+' · '+fmt(a.paired_families)+T(' bilingual URL families; dates inferred from paths.',' երկլեզու հղումների ընտանիք։ Ամսաթվերը՝ հղումներից։');
 const years=Array.from({length:Number(a.latest.slice(0,4))-Number(a.earliest.slice(0,4))+1},(_,i)=>Number(a.earliest.slice(0,4))+i).map(y=>[String(y),String(y)]);
 opts('start-year',years,years[0][0]);opts('end-year',years,years.at(-1)[0]);opts('office',[['all',T('Both offices','Երկու կառույցները')],...Object.entries(offices)],'all');
 opts('edition-language',Object.entries(languages),'all');opts('section',[['all',T('All types','Բոլոր տեսակները')],...Object.entries(sections)],'all');
 opts('focus-entity',a.entities.map(e=>[e.id,e[lang]]),'pashinyan');$('model-language').value=lang;
 ['start-year','end-year','office','edition-language','section','focus-entity'].forEach(id=>$(id).addEventListener('change',()=>{if(Number($('start-year').value)>Number($('end-year').value)){if(id==='start-year')$('end-year').value=$('start-year').value;else $('start-year').value=$('end-year').value}pair=null;topic=null;page=12;render()}));
 $('reset-filters').onclick=()=>{$('start-year').value=years[0][0];$('end-year').value=years.at(-1)[0];$('office').value='all';$('edition-language').value='all';$('section').value='all';$('focus-entity').value='pashinyan';$('edge-sort').value='count';$('timeline-measure').value='rate';$('split-year').value='2023';$('source-search').value='';pair=null;topic=null;page=12;render()};
 $('split-year').onchange=renderPeriods;$('edge-sort').onchange=renderEdges;$('timeline-measure').onchange=renderTimeline;
 $('clear-selection').onclick=()=>{pair=null;topic=null;page=12;render()};
 $('source-search').oninput=()=>{page=12;renderSources()};$('source-order').onchange=()=>{page=12;renderSources()};$('source-more').onclick=()=>{page+=12;renderSources()};
 $('model-language').onchange=()=>{modelTopic=0;renderModels()};
 render();renderModels();
}
function compute(){
 const start=$('start-year').value,end=$('end-year').value,office=$('office').value,section=$('section').value,l=$('edition-language').value,focus=$('focus-entity').value;
 filtered=[];const counts=new Map(),co=new Map();
 for(const f of atlas.families){
  if(f.date.slice(0,4)<start||f.date.slice(0,4)>end||(office!=='all'&&f.office!==office)||(section!=='all'&&f.section!==section))continue;
  const editions=f.editions.filter(e=>l==='all'||e.language===l);if(!editions.length)continue;
  const es=new Set(editions.flatMap(e=>e.entities)),ts=new Set(editions.flatMap(e=>e.topics));
  for(const id of es)add(counts,id);
  if(es.has(focus))for(const id of es)if(id!==focus)add(co,id);
  filtered.push({...f,editions,es,ts});
 }
 focal=filtered.filter(f=>f.es.has(focus));
 edges=[...co].map(([id,count])=>({id,count,lift:focal.length?count*filtered.length/(focal.length*counts.get(id)):0})).sort((a,b)=>b.count-a.count||a.id.localeCompare(b.id));
}
function selectPair(id){pair=pair===id?null:id;topic=null;page=12;renderGraph();renderEdges();renderTimeline();renderTopics();renderSources()}
function selectTopic(id){topic=topic===id?null:id;pair=null;page=12;renderGraph();renderEdges();renderTimeline();renderTopics();renderSources()}
function bindPressed(root,selector,fn){root.querySelectorAll(selector).forEach(b=>b.onclick=()=>fn(b.dataset.id))}
function render(){
 compute();$('metric-families').textContent=fmt(filtered.length);$('metric-mentions').textContent=fmt(focal.length);
 $('metric-share').textContent=rate(focal.length,filtered.length)+T(' of filtered families',' ընտրված ընտանիքներից');
 $('metric-links').textContent=fmt(edges.length);const tagged=filtered.filter(f=>f.es.size||f.ts.size).length;
 $('metric-tags').textContent=fmt(tagged);$('metric-tag-share').textContent=rate(tagged,filtered.length);
 renderGraph();renderEdges();renderTimeline();renderTopics();renderSources();renderPeriods();
}
function renderGraph(){
 const root=$('network-chart'), focus=$('focus-entity').value;
 $('network-heading').textContent=label(focus);
 if(!edges.length){root.innerHTML=empty(T('No co-mentions for this entity in the selected archive.','Ընտրված արխիվում համատեղ հիշատակումներ չկան։'));return}
 const items=edges.slice(0,8),n=items.length;
 const cx=320,cy=170,rx=220,ry=112,max=items[0].count;
 const nodes=items.map((e,i)=>{let angle=-Math.PI/2+i*2*Math.PI/n;return {...e,x:cx+rx*Math.cos(angle),y:cy+ry*Math.sin(angle)}});
 let lines='',dots='';
 for(const e of nodes){
  let active=pair===e.id, color=active?'#ba7734':'#79aaa0';
  lines+='<line x1="'+cx+'" y1="'+cy+'" x2="'+e.x+'" y2="'+e.y+'" stroke="'+color+'" stroke-opacity="'+(active?1:.6)+'" stroke-width="'+(2+7*Math.sqrt(e.count/max))+'" stroke-linecap="round"/>';
  let fill=entityKind(e.id)==='person'?'#18796c':'#ad7136', words=label(e.id).split(' '), name=words.length>2?[words.slice(0,Math.ceil(words.length/2)).join(' '),words.slice(Math.ceil(words.length/2)).join(' ')]:[label(e.id)];
  dots+='<g class="node-interactive" role="button" tabindex="0" aria-label="'+escape(label(e.id)+', '+fmt(e.count)+' '+T('families','ընտանիք'))+'" aria-pressed="'+active+'" data-id="'+escape(e.id)+'"><title>'+escape(label(e.id)+' · '+fmt(e.count)+' · lift '+e.lift.toFixed(2))+'</title><circle cx="'+e.x+'" cy="'+e.y+'" r="'+(12+7*Math.sqrt(e.count/max))+'" fill="'+fill+'" stroke="'+(active?'#dca447':'white')+'" stroke-width="2"/><text text-anchor="middle" class="node-label" x="'+e.x+'" y="'+(e.y+32)+'">'+name.map((word,j)=>'<tspan x="'+e.x+'" dy="'+(j?15:0)+'">'+escape(word)+'</tspan>').join('')+'</text><text class="node-count" text-anchor="middle" x="'+e.x+'" y="'+(e.y+47+(name.length-1)*15)+'">'+fmt(e.count)+'</text></g>';
 }
 let center='<circle cx="'+cx+'" cy="'+cy+'" r="36" fill="#103f46" stroke="#fff" stroke-width="3"/><text text-anchor="middle" x="'+cx+'" y="'+(cy+4)+'" style="fill:white;font-size:15px;font-weight:700">'+fmt(focal.length)+'</text><text text-anchor="middle" class="node-label" x="'+cx+'" y="'+(cy+54)+'">'+escape(label(focus))+'</text>';
 root.innerHTML=svg(lines+dots+center,'0 0 640 365',T('Focus entity and top co-mentions','Ընտրված դերակատարն ու գլխավոր կապերը'));
 root.querySelectorAll('[data-id]').forEach(g=>{g.onclick=()=>selectPair(g.dataset.id);g.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();selectPair(g.dataset.id)}}});
}
function renderEdges(){
 const list=edges.slice().sort((a,b)=>$('edge-sort').value==='lift'?b.lift-a.lift||b.count-a.count:b.count-a.count);
 $('edge-table').innerHTML=list.length?list.map(e=>'<tr><td><button class="edge-button" data-id="'+escape(e.id)+'" aria-pressed="'+(pair===e.id)+'">'+escape(label(e.id))+'</button></td><td>'+fmt(e.count)+'</td><td>'+e.lift.toFixed(2)+(e.count<5?'*':'')+'</td></tr>').join(''):'<tr><td colspan="3">'+escape(T('No connections','Կապեր չկան'))+'</td></tr>';
 bindPressed($('edge-table'),'button',selectPair);
}
function selected(){return focal.filter(f=>(!pair||f.es.has(pair))&&(!topic||f.ts.has(topic)))}
function renderTimeline(){
 const root=$('timeline-chart'),from=Number($('start-year').value),to=Number($('end-year').value),mode=$('timeline-measure').value;
 const all=new Map(),a=new Map(),b=new Map();
 filtered.forEach(f=>add(all,Number(f.date.slice(0,4))));focal.forEach(f=>add(a,Number(f.date.slice(0,4))));selected().forEach(f=>add(b,Number(f.date.slice(0,4))));
 const years=Array.from({length:to-from+1},(_,i)=>from+i), records=years.map(y=>({y,total:all.get(y)||0,a:a.get(y)||0,b:b.get(y)||0}));
 const vals=(d,k)=>mode==='rate'?percent(d[k],d.total):d[k], max=Math.max(1,...records.map(d=>vals(d,'a')));
 const plotMax=mode==='rate'?Math.min(100,Math.max(5,Math.ceil(max/5)*5)):Math.max(4,Math.ceil(max/4)*4);
 let html='', W=900,H=236,left=48,top=17,bottom=H-38,step=(W-left-15)/years.length,barW=Math.min(40,step*.63);
 for(let i=0;i<=4;i++){let y=bottom-i/4*(bottom-top),n=plotMax*i/4;html+='<line x1="'+left+'" y1="'+y+'" x2="'+(W-12)+'" y2="'+y+'" stroke="#e0e9e7"/><text x="'+(left-7)+'" y="'+(y+4)+'" text-anchor="end">'+(mode==='rate'?n.toFixed(n%1?1:0)+'%':Math.round(n))+'</text>'}
 records.forEach((d,i)=>{let x=left+(i+.5)*step, h=d.total?vals(d,'a')/plotMax*(bottom-top):0,hm=d.total?vals(d,'b')/plotMax*(bottom-top):0;
  if(d.total){html+='<rect x="'+(x-barW/2)+'" y="'+(bottom-h)+'" width="'+barW+'" height="'+h+'" rx="2" fill="'+(pair||topic?'#acc9c3':'#18796c')+'"><title>'+d.y+': '+d.a+' / '+d.total+'</title></rect>';if(pair||topic)html+='<rect x="'+(x-barW*.35)+'" y="'+(bottom-hm)+'" width="'+barW*.7+'" height="'+hm+'" rx="2" fill="#18796c"><title>'+d.y+': '+d.b+' / '+d.total+'</title></rect>'}
  html+='<text x="'+x+'" y="'+(bottom+16)+'" text-anchor="middle" style="font-size:'+ (years.length>15?10:12)+'px">'+String(d.y)+(d.total>0&&d.total<20?'*':'')+'</text>';
 });
 root.innerHTML='<div class="plot-scroll">'+svg(html,'0 0 '+W+' '+H,T('Annual focus mentions','Տարեկան հիշատակումներ'))+'</div>';
 $('timeline-note').textContent=label($('focus-entity').value)+(pair?' + '+label(pair):topic?' / '+label(topic):'')+' · '+T('Share denominator = all filtered families in each year. Shaded bars show the focus; darker bars show the selected subset. * n < 20. Empty years are not interpolated.','Բաժնի հայտարարը տվյալ տարվա ընտրված բոլոր ընտանիքներն են։ Բաց գույնը՝ ընտրված դերակատարը, մուգը՝ ենթաբազմությունը։ * n < 20։');
}
function renderPeriods(){
 const from=Number($('start-year').value),to=Number($('end-year').value),control=$('split-year'),old=Number(control.value)||2023;
 if(from===to){control.replaceChildren();control.disabled=true;$('period-table').innerHTML='<tbody><tr><td>'+escape(T('Select at least two years.','Ընտրեք առնվազն երկու տարի։'))+'</td></tr></tbody>';return}
 control.disabled=false;const split=Math.max(from+1,Math.min(to,old));
 opts('split-year',Array.from({length:to-from},(_,i)=>[String(from+i+1),String(from+i+1)]),String(split));
 const a=focal.filter(f=>Number(f.date.slice(0,4))<split),b=focal.filter(f=>Number(f.date.slice(0,4))>=split);
 $('period-table').innerHTML='<thead><tr><th>'+escape(T('Co-mentioned entity','Համատեղ հիշատակված դերակատար'))+'</th><th>'+from+'–'+(split-1)+' (n='+fmt(a.length)+')</th><th>'+split+'–'+to+' (n='+fmt(b.length)+')</th><th>'+escape(T('Change (pp)','Փոփոխություն (տ.կ.)'))+'</th></tr></thead><tbody>'+edges.slice(0,10).map(e=>{let na=a.filter(f=>f.es.has(e.id)).length,nb=b.filter(f=>f.es.has(e.id)).length,diff=percent(nb,b.length)-percent(na,a.length);return '<tr><td>'+escape(label(e.id))+'</td><td>'+fmt(na)+' · '+rate(na,a.length)+'</td><td>'+fmt(nb)+' · '+rate(nb,b.length)+'</td><td>'+(a.length&&b.length?(diff>=0?'+':'')+diff.toFixed(1):'—')+'</td></tr>'}).join('')+'</tbody>';
}
function renderTopics(){
 const root=$('topic-bars');root.innerHTML=atlas.topics.map(t=>{let f=focal.filter(r=>r.ts.has(t.id)).length,a=filtered.filter(r=>r.ts.has(t.id)).length;return '<button class="topic-button" data-id="'+t.id+'" aria-pressed="'+(topic===t.id)+'"><span>'+escape(t[lang])+'</span><span class="double-track">'+bar(percent(f,focal.length))+bar(percent(a,filtered.length),true)+'</span><strong title="'+escape(f+' / '+focal.length+'; '+a+' / '+filtered.length)+'">'+rate(f,focal.length)+'<br>'+rate(a,filtered.length)+'</strong></button>'}).join('');
 bindPressed(root,'button',selectTopic);
 const years=Array.from({length:Number($('end-year').value)-Number($('start-year').value)+1},(_,i)=>Number($('start-year').value)+i);
 const buckets=new Map(years.map(y=>[y,[]]));filtered.forEach(r=>buckets.get(Number(r.date.slice(0,4))).push(r));
 $('topic-heatmap').innerHTML='<table class="atlas-table heatmap"><thead><tr><th>'+escape(T('Topic','Թեմա'))+'</th>'+years.map(y=>'<th title="'+buckets.get(y).length+' families">'+y+'</th>').join('')+'</tr></thead><tbody>'+atlas.topics.map(t=>'<tr><td>'+escape(t[lang])+'</td>'+years.map(y=>{let rows=buckets.get(y),n=rows.filter(r=>r.ts.has(t.id)).length,p=percent(n,rows.length);return '<td title="'+n+' / '+rows.length+'" style="background:rgba(22,121,108,'+(Math.min(.31,p/100*.65))+')">'+(rows.length?p.toFixed(0)+'%'+(rows.length<20?'*':''):'—')+'</td>'}).join('')+'</tr>').join('')+'</tbody></table>';
}
function renderSources(){
 const focus=$('focus-entity').value, q=$('source-search').value.trim().toLocaleLowerCase(),order=$('source-order').value;
 const rows=selected().filter(f=>!q||f.editions.some(e=>pubs.get(e.source).headline.toLocaleLowerCase().includes(q))).sort((a,b)=>(order==='desc'?b.date.localeCompare(a.date):a.date.localeCompare(b.date))||a.id.localeCompare(b.id));
 $('source-context').textContent=label(focus)+(pair?' + '+label(pair):topic?' / '+label(topic):'')+' · '+fmt(rows.length)+T(' matching URL families',' համապատասխան հղման ընտանիք')+' · '+T('Each edition shows its own matched tags.','Յուրաքանչյուր տարբերակ ցուցադրում է իր պիտակները։');
 $('source-list').innerHTML=rows.length?rows.slice(0,page).map(f=>'<article class="source-entry"><div><time>'+f.date+'</time><span class="source-meta">'+escape(offices[f.office])+' · '+escape(sections[f.section])+'</span></div><div>'+f.editions.map(e=>{let r=pubs.get(e.source);return '<div class="edition"><span class="source-meta">'+escape(languages[e.language])+'</span><a target="_blank" rel="noopener noreferrer" href="'+escape(e.source)+'">'+escape(r.headline.slice(0,180))+(r.headline.length>180?'…':'')+'</a><div class="chips">'+[...e.entities,...e.topics].map(t=>'<span>'+escape(label(t))+'</span>').join('')+'</div></div>'}).join('')+'</div></article>').join(''):empty(T('No matching source records. Try changing the filters.','Համապատասխան աղբյուր չկա։ Փոխեք զտիչները։'));
 $('source-more').hidden=rows.length<=page;
}
function renderModels(){
 const m=atlas.model.find(x=>x.language===$('model-language').value);
 if(!m){$('model-groups').innerHTML=empty(T('Model not available.','Մոդելը հասանելի չէ։'));return}
 const metrics=[[T('Edition anchors','Լեզվական տարբերակներ'),fmt(m.documents)],[T('Assigned anchors','Խմբավորված տարբերակներ'),fmt(m.assigned)],[T('TF-IDF features','TF-IDF հատկանիշներ'),fmt(m.features)],[T('Top-term stability','Բառերի կայունություն'),(m.mean_stability*100).toFixed(1)+'%']];
 $('model-metrics').innerHTML=metrics.map(([a,b])=>'<article><span>'+escape(a)+'</span><strong>'+b+'</strong></article>').join('');
 $('model-groups').innerHTML=m.topics.slice().sort((a,b)=>b.count-a.count).map(t=>'<button class="model-button" data-id="'+t.id+'" aria-pressed="'+(modelTopic===t.id)+'"><span>'+escape(t.terms.slice(0,2).join(' · '))+'</span>'+bar(percent(t.count,m.assigned))+'<strong>'+fmt(t.count)+'</strong></button>').join('');
 bindPressed($('model-groups'),'button',id=>{modelTopic=Number(id);renderModels()});
 const t=m.topics.find(t=>t.id===modelTopic)||m.topics[0];
 $('model-detail').innerHTML='<p class="micro">'+fmt(t.count)+T(' assigned editions · matched term overlap ',' խմբավորված տարբերակ · բառերի համընկնում՝ ')+(t.stability*100).toFixed(1)+'%</p><div class="model-terms">'+t.terms.map(w=>'<span>'+escape(w)+'</span>').join('')+'</div><ul class="model-examples">'+t.examples.map(e=>'<li><span class="source-meta">'+e.date+'</span> <a href="'+escape(e.source)+'" target="_blank" rel="noopener noreferrer">'+escape(pubs.get(e.source)?.headline.slice(0,160)||e.source)+'</a></li>').join('')+'</ul><p class="micro">'+escape(T('Convergence (two initializations): ','Զուգամիտում (երկու սկզբնավորում)՝ '))+m.converged.map(y=>y?T('yes','այո'):T('no','ոչ')).join(' / ')+' · '+fmt(m.unassigned)+T(' unassigned editions',' չխմբավորված տարբերակ')+' · '+T('Relative reconstruction error: ','Վերակառուցման հարաբերական սխալ՝ ')+m.relative_reconstruction_error.toFixed(3)+'</p>';
}
Promise.all([get('corpus-atlas.json'),get('publications.json')]).then(([a,p])=>initialize(a,p)).catch(e=>$('atlas-status').textContent=T('Archive analysis unavailable in this build. ','Արխիվի վերլուծությունն այս տարբերակում հասանելի չէ։ ')+e.message);
})();
