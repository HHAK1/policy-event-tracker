'use strict';
(()=>{
const $=id=>document.getElementById(id);
let saved;try{saved=localStorage.getItem('apw-language')}catch{}
const lang=(new URLSearchParams(location.search).get('lang')||saved)==='en'?'en':'hy';
try{localStorage.setItem('apw-language',lang)}catch{}
const T=(en,hy)=>lang==='hy'?hy:en;
document.documentElement.lang=lang;$('lang-'+lang).setAttribute('aria-current','page');
if(lang==='hy')document.querySelectorAll('[data-hy]').forEach(x=>x.textContent=x.dataset.hy);
document.querySelectorAll('a[href$=".html"]').forEach(a=>{let u=new URL(a.href);if(u.origin===location.origin){u.searchParams.set('lang',lang);a.href=u.href}});
const v=new URL(document.currentScript.src).searchParams.get('v')||'dev';
const get=async name=>{const r=await fetch('data/'+name+'?v='+encodeURIComponent(v));if(!r.ok)throw Error(name+' unavailable');return r.json()};
const fmt=n=>Number(n).toLocaleString('en-US');
const pct=(n,d)=>d?100*n/d:0;
const rate=(n,d)=>d?pct(n,d).toFixed(1)+'%':'—';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const offices={pm:T('Prime minister','Վարչապետ'),president:T('President','Նախագահ')};
const languages={en:T('English','Անգլերեն'),hy:T('Armenian','Հայերեն')};
const sections={'press-release':T('Press releases','Մամուլի հաղորդագրություն'),'statements-and-messages':T('Statements/messages','Հայտարարություններ/ուղերձներ'),'interviews-and-press-conferences':T('Interviews/press conferences','Հարցազրույցներ/ասուլիսներ')};
const states={positive_cue:T('Positive cue','Դրական ազդակ'),critical_cue:T('Critical cue','Քննադատական ազդակ'),mixed_cues:T('Mixed cues','Խառը ազդակներ'),ambiguous:T('Ambiguous / withheld','Անորոշ / ձեռնպահ'),no_cue:T('No cue detected','Ազդակ չի գտնվել')};
const statusLabels={extracted:T('Extracted','Մշակված'),no_article_container:T('No valid article body','Հոդվածի տեքստ չկա'),error:T('Retrieval error','Ստացման սխալ'),host_blocked:T('Access limited','Մուտքը սահմանափակ է'),robots_disallowed:T('Robots excluded','Robots սահմանափակում')};
const methods={majority:T('Majority baseline','Մեծամասնության հիմք'),word_tfidf:T('Word TF-IDF','Բառային TF-IDF'),char_tfidf:T('Character TF-IDF','Նիշային TF-IDF'),char_masked:T('Character · cues masked','Նիշային · առանց ժանրային բառերի')};
let report,genre,publications,entityNames,filtered=[],contexts=[],limit=12;
const empty=s=>'<div class="d-no-results">'+esc(s)+'</div>';
const options=(id,entries,selected)=>{const s=$(id);s.replaceChildren(...entries.map(([value,name])=>{let o=document.createElement('option');o.value=value;o.textContent=name;return o}));s.value=selected};
const all=T('All','Բոլորը');
const name=id=>entityNames.get(id)?.[lang]||id;
const bar=(n,style='')=>'<div class="d-track '+style+'"><span style="width:'+Math.min(100,Math.max(0,n))+'%"></span></div>';
const row=(label,n,d,style='')=>'<div class="d-row"><span>'+esc(label)+'</span>'+bar(pct(n,d),style)+'<strong>'+fmt(n)+'</strong></div>';
const kpis=(id,values)=>$(id).innerHTML=values.map(([a,b,c])=>'<article><span>'+esc(a)+'</span><strong>'+esc(b)+'</strong>'+(c?'<small>'+esc(c)+'</small>':'')+'</article>').join('');
function renderCoverage(){
 const s=report.summary;
 $('hero-documents').textContent=fmt(s.documents);$('hero-paragraphs').textContent=fmt(s.paragraphs);$('hero-contexts').textContent=fmt(s.contexts);
 $('status').textContent=T('Actual measured extraction · pre-2024 development sample · no independently reviewed stance labels yet.','Փաստացի մշակման արդյունք · մինչև 2024 թ. ընտրանք · անկախ ստուգված դիրքորոշումներ դեռ չկան։');
 kpis('coverage-kpis',[[T('Selected families','Ընտրված ընտանիքներ'),fmt(report.selected)],[T('Retained documents','Պահպանված փաստաթղթեր'),fmt(s.documents),rate(s.documents,report.selected)],[T('Body-only entity pairs','Միայն տեքստում հայտնաբերված զույգեր'),fmt(s.body_only)],[T('Anchor / body overlap','Վերնագրի և տեքստի համընկնում'),fmt(s.anchor_overlap),rate(s.anchor_overlap,s.anchor_entities)]]);
 $('status-bars').innerHTML=Object.entries(report.statuses).map(([k,n])=>row(statusLabels[k]||k,n,report.selected,k==='extracted'?'':'muted')).join('')+row(T('Exact-hash exclusions','Հեշով բացառված կրկնօրինակներ'),report.duplicate_exclusions,report.selected,'muted');
 const max=Math.max(1,...Object.values(report.by_language).map(x=>Math.max(x.anchor_entities,x.body_entities)));
 $('body-comparison').innerHTML=Object.entries(report.by_language).map(([l,x])=>'<div class="d-pair"><span>'+esc(languages[l])+'</span><span class="d-stack">'+bar(pct(x.anchor_entities,max),'muted')+bar(pct(x.body_entities,max))+'</span><strong>'+fmt(x.anchor_entities)+'<br>'+fmt(x.body_entities)+'</strong></div>').join('');
 const rows=[...Object.entries(report.by_office).map(([k,x])=>[offices[k],x]),...Object.entries(report.by_language).map(([k,x])=>[languages[k],x]),[T('Anchor entity stratum','Անուն պարունակող վերնագրեր'),report.by_stratum.anchor_entity],[T('No anchor entity stratum','Առանց անունների վերնագրեր'),report.by_stratum.no_anchor_entity]];
 $('sample-table').innerHTML='<table class="atlas-table"><thead><tr><th>'+T('Sample group','Ընտրանքի խումբ')+'</th><th>'+T('Documents','Փաստաթուղթ')+'</th><th>'+T('Paragraphs','Պարբերություն')+'</th><th>'+T('Anchor matches','Վերնագրի զույգեր')+'</th><th>'+T('Body matches','Տեքստի զույգեր')+'</th><th>'+T('Body-only','Միայն տեքստ')+'</th></tr></thead><tbody>'+rows.map(([k,x])=>'<tr><td>'+esc(k)+'</td>'+[x.documents,x.paragraphs,x.anchor_entities,x.body_entities,x.body_only].map(n=>'<td>'+fmt(n)+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
}
function initialize(r,g,p){
 report=r;genre=g;publications=new Map(p.map(r=>[r.source,r]));
 entityNames=new Map(r.entities.map(x=>[x.id,x]));
 renderCoverage();
 const counts=new Map();
 for(const d of r.documents)for(const c of d.contexts)counts.set(c.entity,(counts.get(c.entity)||0)+1);
 let entities=r.entities.slice().sort((a,b)=>(counts.get(b.id)||0)-(counts.get(a.id)||0)||a.id.localeCompare(b.id));
 options('entity',[['all',all],...entities.map(e=>[e.id,e[lang]+' ('+fmt(counts.get(e.id)||0)+')'])],'all');
 options('context-language',[['all',all],...Object.entries(languages)],'all');options('office',[['all',all],...Object.entries(offices)],'all');
 options('section',[['all',all],...Object.entries(sections)],'all');options('cue-filter',[['all',all],...Object.entries(states)],'all');
 const ys=r.documents.map(d=>Number(d.publication_date.slice(0,4))),min=Math.min(...ys),max=Math.max(...ys);
 const years=Array.from({length:max-min+1},(_,i)=>[String(min+i),String(min+i)]);
 options('from',years,String(min));options('through',years,String(max));
 for(const id of ['entity','context-language','office','section','from','through'])$(id).onchange=()=>{
   if(Number($('from').value)>Number($('through').value)){if(id==='from')$('through').value=$('from').value;else $('from').value=$('through').value}
   $('cue-filter').value='all';limit=12;renderContexts();
 };
 $('reset-context').onclick=()=>{for(const id of ['entity','context-language','office','section','cue-filter'])$(id).value='all';$('from').value=String(min);$('through').value=String(max);limit=12;renderContexts()};
 $('cue-filter').onchange=()=>{limit=12;renderContexts()};$('context-more').onclick=()=>{limit+=12;renderRecords()};
 $('genre-language').value=lang;options('genre-method',Object.entries(methods),'char_tfidf');
 $('genre-language').onchange=renderGenre;$('genre-method').onchange=renderGenre;
 renderContexts();renderGenre();
}
function renderContexts(){
 const target=$('entity').value,language=$('context-language').value,office=$('office').value,section=$('section').value,from=$('from').value,through=$('through').value;
 filtered=report.documents.filter(d=>(language==='all'||d.language===language)&&(office==='all'||d.office===office)&&(section==='all'||d.section===section)&&d.publication_date.slice(0,4)>=from&&d.publication_date.slice(0,4)<=through);
 contexts=filtered.flatMap(d=>d.contexts.filter(c=>target==='all'||c.entity===target).map(c=>({...c,doc:d})));
 const counts=Object.fromEntries(Object.keys(states).map(k=>[k,contexts.filter(c=>c.state===k).length]));
 const unique=new Set(contexts.map(c=>c.doc.source)).size,clear=counts.positive_cue+counts.critical_cue+counts.mixed_cues;
 kpis('context-kpis',[[T('Filtered documents','Ընտրված փաստաթղթեր'),fmt(filtered.length)],[T('Documents with target context','Դերակատարի համատեքստով փաստաթուղթ'),fmt(unique)],[T('Entity–sentence contexts','Անուն–նախադասություն համատեքստեր'),fmt(contexts.length)],[T('Cues not withheld','Չբացառված բառային ազդակներ'),fmt(clear),rate(clear,contexts.length)]]);
 $('cue-bars').innerHTML=Object.entries(states).map(([state,label])=>'<button class="d-context-button" data-state="'+state+'" aria-pressed="'+($('cue-filter').value===state)+'">'+row(label,counts[state],Math.max(1,contexts.length),state==='critical_cue'?'critical':state==='mixed_cues'?'mixed':state)+'</button>').join('');
 $('cue-bars').querySelectorAll('button').forEach(b=>b.onclick=()=>{$('cue-filter').value=$('cue-filter').value===b.dataset.state?'all':b.dataset.state;limit=12;renderContexts()});
 const years=new Map();for(const c of contexts){let yr=c.doc.publication_date.slice(0,4);years.set(yr,(years.get(yr)||0)+1)}
 const yr=Array.from(years).sort();const ymax=Math.max(1,...yr.map(x=>x[1]));$('context-years').innerHTML=yr.length?yr.map(([y,n])=>row(y,n,ymax)).join(''):empty(T('No contexts in this selection.','Այս ընտրանքում համատեքստ չկա։'));
 renderRecords();
}
function title(url){return publications.get(url)?.headline?.slice(0,140)||T('Open original publication','Բացել սկզբնաղբյուրը')}
function renderRecords(){
 const state=$('cue-filter').value;
 const rows=contexts.filter(c=>state==='all'||c.state===state).sort((a,b)=>b.doc.publication_date.localeCompare(a.doc.publication_date)||a.doc.source.localeCompare(b.doc.source)||a.paragraph-b.paragraph||a.sentence-b.sentence||a.entity.localeCompare(b.entity));
 $('context-status').textContent=fmt(rows.length)+T(' context locators · article extraction paragraph / sentence ordinals, not original web page paragraph numbers.',' համատեքստ · մշակված հոդվածի պարբերության և նախադասության հերթական համար։');
 $('context-list').innerHTML=rows.length?rows.slice(0,limit).map(c=>'<article class="d-context-entry"><div><div class="d-location">'+esc(c.doc.publication_date)+' · '+esc(languages[c.doc.language])+'</div><p>'+esc(offices[c.doc.office])+'</p><p>P'+c.paragraph+' · S'+c.sentence+'</p></div><div><a href="'+esc(c.doc.source)+'" target="_blank" rel="noopener noreferrer">'+esc(title(c.doc.source))+'</a><p>'+esc(name(c.entity))+' · '+esc(sections[c.doc.section])+'</p><span class="cue-badge '+c.state+'">'+esc(states[c.state])+'</span>'+c.cue_ids.map(x=>'<span class="cue-badge">'+esc(x)+'</span>').join('')+'<p class="micro">'+T('Retained article body hash: ','Հոդվածի հեշ՝ ')+esc(c.doc.text_sha256.slice(0,16))+'…</p></div></article>').join(''):empty(T('No matching context locators. Change the filters.','Համապատասխան համատեքստ չկա։ Փոխեք զտիչները։'));
 $('context-more').hidden=rows.length<=limit;
}
function renderGenre(){
 const l=genre.languages.find(x=>x.language===$('genre-language').value);
 const s=l.splits;
 kpis('genre-kpis',[[T('Training','Ուսուցում'),fmt(s.train.n),s.train.earliest.slice(0,4)+'–2019'],[T('Validation','Վավերացում'),fmt(s.validation.n),'2020–2021'],[T('Temporal test','Ժամանակային թեստ'),fmt(s.test.n),'2022–2023'],[T('Duplicate anchors excluded','Բացառված կրկնօրինակներ'),fmt(Object.values(l.duplicate_excluded).reduce((a,b)=>a+b,0))]]);
 $('genre-bars').innerHTML=Object.entries(methods).map(([key,label])=>{let a=l.results.find(x=>x.method===key&&x.split==='validation'),b=l.results.find(x=>x.method===key&&x.split==='test');return '<div class="d-pair"><span>'+esc(label)+'</span><span class="d-stack">'+bar(a.macro_f1*100,'muted')+bar(b.macro_f1*100)+'</span><strong>'+(a.macro_f1*100).toFixed(1)+'%<br>'+(b.macro_f1*100).toFixed(1)+'%</strong></div>'}).join('');
 const r=l.results.find(x=>x.method===$('genre-method').value&&x.split==='test'),cm=r.confusion;
 const a=T('Statements','Հայտարարություններ'),b=T('Interviews','Հարցազրույցներ');
 $('genre-confusion').innerHTML='<p class="d-legend">'+T('Rows = archive label · Columns = prediction','Տող՝ արխիվի պիտակ · Սյուն՝ կանխատեսում')+'</p><div class="d-matrix"><div></div><div>'+a+'</div><div>'+b+'</div><div>'+a+'</div><div class="diag">'+cm[0][0]+'</div><div class="off">'+cm[0][1]+'</div><div>'+b+'</div><div class="off">'+cm[1][0]+'</div><div class="diag">'+cm[1][1]+'</div></div>';
 $('genre-metric').textContent=T('Accuracy ','Ճշգրտություն ')+(r.accuracy*100).toFixed(1)+'% · Macro F1 '+(r.macro_f1*100).toFixed(1)+'% · '+T('Balanced accuracy ','Հավասարակշռված ճշգրտություն ')+(r.balanced_accuracy*100).toFixed(1)+'%';
 $('genre-errors').innerHTML=r.errors.length?r.errors.slice(0,8).map(e=>'<article class="d-genre-error"><time>'+e.date+'</time><a href="'+esc(e.source)+'" target="_blank" rel="noopener noreferrer">'+esc(title(e.source))+'</a><div>'+esc(sections[e.actual])+' → '+esc(sections[e.predicted])+'</div></article>').join(''):'<p class="micro">'+T('No test errors for this model.','Այս մոդելի թեստային սխալ չկա։')+'</p>';
}
Promise.all([get('discourse.json'),get('genre-benchmark.json'),get('publications.json')]).then(([r,g,p])=>initialize(r,g,p)).catch(e=>$('status').textContent=T('Research data unavailable in this build. ','Հետազոտական տվյալները հասանելի չեն այս տարբերակում։ ')+e.message);
})();
