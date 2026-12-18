'use strict';
(()=>{
const $=id=>document.getElementById(id);
let saved;try{saved=localStorage.getItem('apw-language')}catch{}
const params=new URLSearchParams(location.search),lang=(params.get('lang')||saved)==='en'?'en':'hy';
try{localStorage.setItem('apw-language',lang)}catch{}
const T=(en,hy)=>lang==='hy'?hy:en;
document.documentElement.lang=lang;$('lang-'+lang).setAttribute('aria-current','page');
if(lang==='hy')document.querySelectorAll('[data-hy]').forEach(x=>x.textContent=x.dataset.hy);
document.querySelectorAll('a[href$=".html"]').forEach(a=>{let u=new URL(a.href);if(u.origin===location.origin){u.searchParams.set('lang',lang);a.href=u.href}});
const v=new URL(document.currentScript.src).searchParams.get('v')||'dev';
const get=async name=>{const r=await fetch('data/'+name+'?v='+encodeURIComponent(v));if(!r.ok)throw Error(name);return r.json()};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const fmt=n=>Number(n).toLocaleString('en-US'), pct=(n,d)=>d?(n/d*100).toFixed(1)+'%':'—';
const txt=x=>x?.[lang]??'';
const href=u=>{try{const p=new URL(u);return p.protocol==='https:'?esc(p.href):'#'}catch{return '#'}};
const link=(u,label)=>'<a target="_blank" rel="noopener noreferrer" href="'+href(u)+'">'+esc(label)+'</a>';
const empty=(s=T('No records in this selection.','Այս ընտրանքում գրառումներ չկան։'))=>'<p class="empty">'+esc(s)+'</p>';
const status={supported:T('Supported','Հաստատված'),contradicted:T('Contradicted','Հակասող ապացույց'),conflicting_evidence:T('Conflicting evidence','Հակասական ապացույցներ'),insufficient_evidence:T('Insufficient evidence','Անբավարար ապացույցներ'),completion_documented:T('Completion documented','Կատարումը փաստագրված'),reported_departure:T('Departure reported','Շեղում է արձանագրվել'),progress_documented:T('Progress documented','Առաջընթացը փաստագրված'),mixed_outcome_reported:T('Mixed outcome reported','Խառը արդյունք'),outstanding_reported:T('Outstanding reported','Չկատարված է արձանագրվել')};
const timing={not_applicable:T('No applicable deadline','Կիրառելի վերջնաժամկետ չկա'),on_time:T('Within deadline','Ժամկետի սահմաններում'),after_deadline:T('After deadline','Ժամկետից հետո'),deadline_passed_unresolved:T('Deadline passed; unresolved','Ժամկետն անցել է, չպարզված'),deadline_not_passed:T('Deadline not passed','Ժամկետը չի անցել'),timing_unresolved:T('Timing unresolved','Ժամկետը չի պարզվել')};
const rel={aligned_in_scope:T('Aligned within scope','Համընկնող'),refinement:T('Refinement','Հստակեցում'),different_scope:T('Different scope','Տարբեր շրջանակ'),different_act:T('Different speech act','Տարբեր խոսքային գործողություն'),candidate_reversal:T('Candidate reversal','Հնարավոր շրջադարձ'),unresolved:T('Unresolved','Չպարզված')};
const acts={normative_position:T('Normative position','Նորմատիվ դիրքորոշում'),factual_claim:T('Factual claim','Փաստական պնդում'),commitment:T('Commitment','Հանձնառություն'),forecast:T('Forecast','Կանխատեսում'),procedural:T('Procedural','Ընթացակարգային'),other:T('Other','Այլ'),no_stance:T('No stance','Դիրքորոշում չկա')};
const stance={support:T('Support','Աջակցություն'),oppose:T('Oppose','Դեմ'),conditional:T('Conditional','Պայմանական'),mixed:T('Mixed','Խառը'),no_stance:T('No stance','Դիրքորոշում չկա'),unclear:T('Unclear','Անորոշ')};
const scope={individual:T('Individual attribution','Անհատական վերագրում'),joint:T('Joint commitment','Համատեղ հանձնառություն'),institutional:T('Institutional scope','Ինստիտուցիոնալ շրջանակ')};
const erel={progress:T('Progress','Առաջընթաց'),target_completed:T('Target completed','Նպատակը կատարված'),legal_effect:T('Legal effect','Իրավական ուժ'),corroborates:T('Corroborates','Հաստատում է'),contradicts:T('Contradicts','Հակասում է'),context:T('Context','Համատեքստ'),outstanding:T('Outstanding','Չկատարված'),reported_departure:T('Departure reported','Շեղում'),mixed_outcome:T('Mixed outcome','Խառը արդյունք')};
const op={pm:T('Prime minister','Վարչապետ'),president:T('President','Նախագահ')};
const roles={legal_authority:T('Legal authority','Իրավասու մարմին'),implementer:T('Implementer','Իրականացնող'),mediator:T('Mediator','Միջնորդ'),counterparty:T('Counterparty','Մյուս կողմ'),observer:T('Observer','Դիտորդ'),statistical_authority:T('Statistical authority','Վիճակագրական մարմին'),same_party:T('Same party','Նույն կողմ')};
const options=(id,items,preferred)=>{let select=$(id);let old=preferred??select.value;select.replaceChildren(...items.map(([value,label])=>new Option(label,value)));if(items.some(x=>x[0]===old))select.value=old};
const kpi=(l,n,note='')=>'<article><span>'+esc(l)+'</span><strong>'+esc(n)+'</strong>'+(note?'<small>'+esc(note)+'</small>':'')+'</article>';
const bars=(items,denom,click=false)=>items.length?'<div class="profile-bars">'+items.map(([label,n,id,color])=>'<div class="profile-bar"><div>'+(click&&id?'<button data-actor="'+esc(id)+'">'+esc(label)+'</button>':'<span>'+esc(label)+'</span>')+'<b>'+fmt(n)+'</b></div><div class="track"><span style="width:'+Math.min(100,denom?100*n/denom:0).toFixed(2)+'%;background:'+(color||'#29796e')+'"></span></div></div>').join('')+'</div>':empty();
const tally=(rows,key)=>Object.entries(rows.reduce((acc,r)=>(acc[r[key]]=(acc[r[key]]||0)+1,acc),{})).sort((a,b)=>b[1]-a[1]);
let data,ret,entity,actorMap,statementMap,caseMap;
const name=id=>entity[id]?.[lang]||id;
let yearsAll=[],activeCases=[];
const filters=()=>({actor:$('actor').value,language:$('archive-lang').value,office:$('office').value,start:Number($('start').value),end:Number($('end').value)});
const yr=(date,f)=>Number(date.slice(0,4))>=f.start&&Number(date.slice(0,4))<=f.end;
const archiveMatch=(c,f)=>c.year>=f.start&&c.year<=f.end&&(f.office==='all'||c.office===f.office)&&c.language===f.language;
const bodyMatch=(c,f)=>yr(c.date,f)&&(f.office==='all'||c.office===f.office)&&(f.language==='all'||c.language===f.language);
const sourceLine=r=>'<div class="profile-meta">'+esc(r.date)+' · '+esc(op[r.office]||r.language||'')+'</div>'+link(r.source,T('Open original record','Բացել սկզբնաղբյուրը'));
function profile(){
 const f=filters();if(f.start>f.end){$('end').value=String(f.start);f.end=f.start}
 const a=actorMap[f.actor],p=data.profiles[f.actor];if(!a||!p)return;
 const q=()=>{const u=new URL(location.href);u.searchParams.set('actor',a.id);u.searchParams.set('lang',lang);history.replaceState(null,'',u.href);for(const l of ['en','hy']){let next=new URL(u);next.searchParams.set('lang',l);$('lang-'+l).href=next.href}};q();
 const den=data.archive.cells.filter(c=>archiveMatch(c,f));
 const rows=(data.archive.profiles[a.id]||[]).filter(c=>archiveMatch(c,f));
 const matched=rows.reduce((s,r)=>s+r.matched,0),total=den.reduce((s,r)=>s+r.total,0);
 const stm=p.statement_ids.map(i=>statementMap[i]).filter(s=>yr(s.publication_date,f));
 const cases=p.case_ids.map(i=>caseMap[i]).filter(c=>yr(c.date,f));
 const body=p.body_documents.filter(c=>bodyMatch(c,f));
 $('profile-heading').innerHTML='<div class="profile-initial">'+esc(a[lang].split(' ').slice(0,2).map(s=>s[0]).join(''))+'</div><div><h3>'+esc(a[lang])+'</h3><p>'+esc(a.archive_rule?T('Name-rule coverage in Armenian official archives','Անվան կանոնների ծածկույթը պաշտոնական արխիվներում'):T('Documentary profile only; no archive name rule','Միայն փաստաթղթային էջ․ անվան որոնման կանոն չկա'))+'</p></div>';
 $('profile-kpis').innerHTML=kpi(T('Archive family mentions','Արխիվի հիշատակումներ'),a.archive_rule?fmt(matched):'—',a.archive_rule?pct(matched,total)+' · '+fmt(total):T('Not measured','Չի չափվել'))+kpi(T('Body-sample documents','Ընտրանքի փաստաթղթեր'),a.archive_rule?fmt(body.length):'—',T('Article-body sample only','Միայն հոդվածների ընտրանք'))+kpi(T('Attributed statements','Վերագրված հայտարարություններ'),fmt(stm.length),T('Provisional readings','Նախնական ընթերցումներ'))+kpi(T('Linked documentary cases','Փաստագրված դեպքեր'),fmt(cases.length),T('Not all promises','Ոչ բոլոր խոստումները'));
 if(a.archive_rule){
   const yearData=yearsAll.filter(y=>y>=f.start&&y<=f.end).map(y=>({y,total:den.filter(r=>r.year===y).reduce((s,r)=>s+r.total,0),n:rows.filter(r=>r.year===y).reduce((s,r)=>s+r.matched,0)}));
   $('years').innerHTML=yearData.map(r=>'<div class="trend-row" title="'+esc(r.n+'/'+r.total)+'"><span>'+r.y+'</span><div class="track"><span style="width:'+(r.total?100*r.n/r.total:0).toFixed(2)+'%"></span></div><small>'+pct(r.n,r.total)+'</small></div>').join('');
   const terms={};for(const r of rows)for(const [id,n] of Object.entries(r.neighbors))terms[id]=(terms[id]||0)+n;
   $('neighbors').innerHTML=bars(Object.entries(terms).sort((a,b)=>b[1]-a[1]).slice(0,10).map(([id,n])=>[name(id),n,actorMap[id]?id:null]),matched,true);
   const pairedRows=(data.archive.profiles[a.id]||[]).filter(c=>archiveMatch(c,{...f,language:'all'}));
   const pd=data.archive.cells.filter(c=>archiveMatch(c,{...f,language:'all'})).reduce((s,r)=>s+r.paired_total,0);
   let counts={both:0,en_only:0,hy_only:0};for(const r of pairedRows)for(const k in counts)counts[k]+=r.paired[k]||0;
   let union=counts.both+counts.en_only+counts.hy_only;
   $('paired').innerHTML='<p><b>'+fmt(pd)+'</b> '+esc(T('paired families in selection','երկլեզու ընտանիք ընտրանքում'))+'</p>'+bars([[T('Matched both','Երկուսում էլ'),counts.both],[T('English only','Միայն անգլերեն'),counts.en_only,null,'#8ba6b7'],[T('Armenian only','Միայն հայերեն'),counts.hy_only,null,'#b99551']],union)+ '<p class="micro">'+esc(T('Overlap among matched families','Համընկնում հիշատակումների միջև'))+': <b>'+pct(counts.both,union)+'</b> ('+fmt(counts.both)+'/'+fmt(union)+')</p>';
   const discord=pairedRows.flatMap(r=>r.discordant).sort((a,b)=>b.date.localeCompare(a.date)).slice(0,3);
   $('discordant').innerHTML=discord.length?'<details><summary>'+esc(T('Inspect mismatches','Դիտել տարբերությունները'))+'</summary>'+discord.map(r=>'<p class="micro">'+r.date+' · '+esc(r.state==='en_only'?T('English only','Միայն անգլերեն'):T('Armenian only','Միայն հայերեն'))+'<br>'+link(r.en,'EN')+' · '+link(r.hy,'HY')+'</p>').join('')+'</details>':'';
   const ex=rows.flatMap(r=>r.examples).sort((a,b)=>b.date.localeCompare(a.date)).slice(0,15);
   $('archive-examples').innerHTML=ex.length?'<div class="source-stack">'+ex.map(r=>'<div>'+esc(r.date)+' · '+esc(r.language.toUpperCase())+' · '+link(r.source,T('Original publication','Բնօրինակ հրապարակում'))+'</div>').join('')+'</div>':empty();
 }else for(const id of ['years','neighbors','paired','archive-examples'])$(id).innerHTML=empty(T('No archive rule for this actor.','Այս գործչի համար արխիվի կանոն չկա։'));
 if(!a.archive_rule)$('discordant').innerHTML='';
 const targets=[...new Map(stm.map(s=>[s.target_id,s['target_'+lang]])).entries()];
 options('target',[['all',T('All targets','Բոլոր թեմաները')],...targets]);
 renderStatements(stm,p);
 activeCases=cases;
 options('case',cases.length?cases.map(c=>[c.id,c.date+' · '+txt(c.title)]):[['',T('No cases','Դեպքեր չկան')]]);
 renderCase();
}
function renderStatements(stm,p){
 const target=$('target').value;
 const s=stm.filter(x=>target==='all'||x.target_id===target);
 const ids=new Set(s.map(x=>x.statement_id));
 const ps=data.pairs.filter(x=>p.pair_ids.includes(x.id)&&ids.has(x.a)&&ids.has(x.b));
 $('acts').innerHTML=bars(tally(s,'speech_act').map(([k,n])=>[acts[k]||k,n]),s.length);
 $('relations').innerHTML=bars(tally(ps,'relation').map(([k,n])=>[rel[k]||k,n]),ps.length);
 const statementCard=x=>'<article class="profile-record"><div class="profile-meta">'+esc(x.publication_date)+' · '+esc(acts[x.speech_act]||x.speech_act)+' · '+esc(stance[x.stance]||x.stance)+'</div><h4>'+esc(x['target_'+lang])+'</h4><p>'+esc(x['paraphrase_'+lang])+'</p><p class="micro">'+esc(lang==='hy'?'Scope note (EN): '+x.scope:x.scope)+'</p>'+link(x.source,T('Original Armenian source','Հայերեն սկզբնաղբյուր'))+' · <span class="micro">'+esc(T('Provisional','Նախնական'))+'</span></article>';
 $('statement-list').innerHTML=s.length?s.slice().reverse().map(statementCard).join(''):empty();
 $('pairs').innerHTML=ps.length?ps.map(r=>'<div class="profile-record"><span class="chip">'+esc(rel[r.relation]||r.relation)+'</span><p>'+esc(txt(r.note))+'</p><div class="pair-grid">'+statementCard(statementMap[r.a])+statementCard(statementMap[r.b])+'</div></div>').join(''):empty(T('No scope-screened pairs in this selection.','Այս ընտրանքում համեմատվող զույգեր չկան։'));
}
function renderCase(){
 const c=caseMap[$('case').value];if(!c){$('case-content').innerHTML=empty(T('No documentary cases in this actor/date selection.','Ընտրված գործչի և ժամանակահատվածի համար դեպքեր չկան։'));return}
 const a=c.actors.map(x=>data.actors.find(y=>y.en===x)?.[lang]||x).join(' · ');
 $('case-content').innerHTML='<div class="case-top"><div><div class="profile-meta">'+esc(c.date)+' · '+esc(scope[c.scope])+' · '+esc(c.release==='v20'?T('Expanded case register','Ընդլայնված դեպքերի մատյան'):T('Prior case','Նախկին դեպք'))+'</div><h3>'+esc(txt(c.title))+'</h3><p>'+esc(txt(c.statement))+'</p><p class="micro">'+esc(a)+'</p>'+link(c.anchor.url,c.anchor.publisher+' · '+c.anchor.document_date)+'<p class="micro">'+esc(c.anchor.locator)+'</p></div><div class="case-card"><dl><dt>'+esc(T('Criterion','Չափանիշ'))+'</dt><dd>'+esc(txt(c.criterion))+'</dd><dt>'+esc(T('Conditions','Պայմաններ'))+'</dt><dd>'+esc(txt(c.conditions))+'</dd><dt>'+esc(T('Limit','Սահմանափակում'))+'</dt><dd>'+esc(txt(c.limit))+'</dd></dl></div></div><div class="case-replay"><div class="replay-summary"><div><span class="micro">'+esc(T('Evidence available by','Ապացույցները հասանելի մինչև'))+'</span><br><b id="replay-date"></b></div><span class="case-chip" id="replay-status"></span></div><label for="replay" class="micro">'+esc(T('Move through recorded evidence milestones','Շարժվել ապացույցների ժամանակային փուլերով'))+'</label><input id="replay" type="range" min="0" max="'+(c.history.length-1)+'" step="1" value="'+(c.history.length-1)+'"><p class="micro" id="replay-timing"></p><div id="case-evidence" class="evidence-track"></div></div>';
 const render=()=>{let h=c.history[Number($('replay').value)];$('replay-date').textContent=h.as_of;$('replay-status').textContent=status[h.assessment.status]||h.assessment.status;$('replay-timing').textContent=(timing[h.assessment.timing]||h.assessment.timing)+' · '+h.evidence_count+' '+T('visible evidence records','տեսանելի ապացույցներ')+(c.deadline?' · '+T('Deadline','Վերջնաժամկետ')+': '+c.deadline:'');let ev=c.evidence.filter(e=>e.source.document_date<=h.as_of&&(!e.event_date||e.event_date<=h.as_of));$('case-evidence').innerHTML=ev.length?ev.map(e=>'<article class="evidence-item"><div class="profile-meta">'+esc(erel[e.relation]||e.relation)+' · '+esc(roles[e.role]||e.role)+' · '+esc(T('Published','Հրապարակվել է'))+' '+esc(e.source.document_date)+'</div><p>'+esc(txt(e.note))+'</p><p class="micro">'+esc(T('Event date','Իրադարձության օր'))+': '+esc(e.event_date||T('Exact date unknown','Ճշգրիտ օրը անհայտ է'))+' · '+esc(e.source.locator)+'</p>'+link(e.source.url,e.source.publisher)+'</article>').join(''):empty(T('No eligible evidence published by this milestone.','Այս փուլում հրապարակված համապատասխան ապացույց չկա։'));};
 $('replay').addEventListener('input',render);render();
}
function renderRetrieval(){
 const l=$('retrieval-lang').value,r=ret.results[l],m=r.methods;
 $('retrieval-kpis').innerHTML=kpi(T('Queries','Հարցումներ'),m.word.queries,T('Provisional paraphrases','Նախնական ամփոփումներ'))+kpi(T('Archive candidates','Արխիվի թեկնածուներ'),fmt(r.candidates))+kpi(T('Queries with source indexed','Ինդեքսավորված աղբյուրով հարցումներ'),m.word.indexed,fmt(new Set(m.word.details.map(x=>x.family)).size)+' '+T('distinct source families','տարբեր աղբյուրների ընտանիք'))+kpi(T('Independent relevance labels','Անկախ պիտակներ'),0);
 $('retrieval-bars').innerHTML=bars([[T('Word · full index','Բառային · ամբողջ ինդեքս'),m.word.hits['10'],null,'#527d91'],[T('Word · year & office','Բառային · տարի և կառույց'),m.word.narrowed_hits['10']],[T('Character · full index','Նիշային · ամբողջ ինդեքս'),m.char.hits['10'],null,'#527d91'],[T('Character · year & office','Նիշային · տարի և կառույց'),m.char.narrowed_hits['10']]],m.word.indexed);
 $('retrieval-table').innerHTML='<table class="profile-benchmark"><thead><tr><th>'+T('Method','Մեթոդ')+'</th><th>Hit@5</th><th>Hit@10</th><th>MRR</th></tr></thead><tbody>'+['word','char'].flatMap(k=>[false,true].map(n=>'<tr><td>'+esc((k==='word'?T('Word','Բառային'):T('Character','Նիշային'))+(n?T(' · narrowed',' · նեղացված'):''))+'</td><td>'+pct((n?m[k].narrowed_hits:m[k].hits)['5'],m[k].indexed)+'</td><td>'+pct((n?m[k].narrowed_hits:m[k].hits)['10'],m[k].indexed)+'</td><td>'+(n?m[k].narrowed_mrr:m[k].mrr).toFixed(3)+'</td></tr>')).join('')+'</tbody></table>';
 options('query',m.word.details.map(x=>[x.id,x.date+' · '+x.query.slice(0,90)]));renderQuery();
}
function renderQuery(){
 const m=ret.results[$('retrieval-lang').value].methods,id=$('query').value;
 const a=m.word.details.find(x=>x.id===id),b=m.char.details.find(x=>x.id===id);if(!a||!b)return;
 const desc=x=>'<p><b>'+esc(x.rank??T('No nonzero match','Ոչ զրոյական համընկնում չկա'))+'</b> '+esc(T('full-index rank','ամբողջ ինդեքսում դիրք'))+' · <b>'+esc(x.narrowed_rank??'—')+'</b> '+esc(T('metadata-assisted rank','նեղացված դիրք'))+' ('+fmt(x.narrowed_candidates)+' '+esc(T('candidates','թեկնածու'))+')</p><div class="source-stack">'+x.top.map((s,i)=>'<div>'+String(i+1)+'. '+esc(s.date)+' · '+link(s.source,T('Retrieved publication','Գտնված հրապարակում'))+' · '+esc(s.score.toFixed(3))+'</div>').join('')+'</div>';
 $('query-detail').innerHTML='<div class="query-box"><p>'+esc(a.query)+'</p>'+link(a.known_source||a.source,T('Known source family','Հայտնի սկզբնաղբյուր'))+'<div class="pair-grid"><div class="profile-record"><h4>'+T('Word TF-IDF','Բառային TF-IDF')+'</h4>'+desc(a)+'</div><div class="profile-record"><h4>'+T('Character TF-IDF','Նիշային TF-IDF')+'</h4>'+desc(b)+'</div></div></div>';
}
Promise.all([get('accountability.json'),get('known-source.json')]).then(([d,r])=>{
 data=d;ret=r;entity=Object.fromEntries(d.entities.map(x=>[x.id,x]));actorMap=Object.fromEntries(d.actors.map(x=>[x.id,x]));statementMap=Object.fromEntries(d.statements.map(x=>[x.statement_id,x]));caseMap=Object.fromEntries(d.cases.map(x=>[x.id,x]));
 $('hero-cases').textContent=fmt(d.counts.total);$('hero-actors').textContent=fmt(d.counts.profiles);$('hero-editions').textContent=fmt(d.archive.editions);
 $('status').textContent=T('Research snapshot · '+fmt(d.archive.families)+' URL families · '+d.counts.new+' new documentary cases · no independently adjudicated statements.','Հետազոտական տվյալներ · '+fmt(d.archive.families)+' URL ընտանիք · '+d.counts.new+' նոր դեպք · անկախ ստուգված հայտարարություններ չկան։');
 yearsAll=[...new Set(d.archive.cells.map(c=>c.year))].sort((a,b)=>a-b);
 options('actor',d.actors.map(a=>[a.id,a[lang]]),actorMap[params.get('actor')]?params.get('actor'):'pashinyan');
 options('start',yearsAll.map(y=>[String(y),String(y)]),String(yearsAll[0]));options('end',yearsAll.map(y=>[String(y),String(y)]),String(yearsAll.at(-1)));
 ['actor','archive-lang','office','start','end'].forEach(id=>$(id).addEventListener('change',profile));
 $('target').addEventListener('change',()=>{let f=filters(),p=data.profiles[f.actor];renderStatements(p.statement_ids.map(i=>statementMap[i]).filter(s=>yr(s.publication_date,f)),p)});
 $('case').addEventListener('change',renderCase);
 $('reset').addEventListener('click',()=>{$('archive-lang').value='all';$('office').value='all';$('start').value=String(yearsAll[0]);$('end').value=String(yearsAll.at(-1));profile()});
 $('neighbors').addEventListener('click',e=>{let id=e.target.dataset.actor;if(id&&actorMap[id]){$('actor').value=id;profile()}});
 $('retrieval-lang').addEventListener('change',renderRetrieval);$('query').addEventListener('change',renderQuery);
 profile();renderRetrieval();
}).catch(e=>{console.error(e);$('status').textContent=T('Research data unavailable; no results displayed.','Տվյալներն անհասանելի են․ արդյունքներ չեն ցուցադրվում։')});
})();
