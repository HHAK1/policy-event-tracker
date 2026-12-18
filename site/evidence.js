'use strict';
(function(){
const $=id=>document.getElementById(id);
const ver=new URL(document.currentScript.src).searchParams.get('v')||'dev';
let preferred;try{preferred=localStorage.getItem('apw-language')}catch(_){}
const lang=(new URLSearchParams(location.search).get('lang')||preferred)==='en'?'en':'hy';
try{localStorage.setItem('apw-language',lang)}catch(_){}
document.documentElement.lang=lang;
$(lang).setAttribute('aria-current','page');
$('home').href='index.html?lang='+lang;
const words={
legal_effect:["Statutory effective date","Իրավական ուժի մեջ մտնելու օր"],minimum_wage:["Minimum wage","Նվազագույն աշխատավարձ"],constitutional_governance:["Constitutional governance","Սահմանադրական կառավարում"],elections:["Elections","Ընտրություններ"],"Government of Armenia":["Government of Armenia","ՀՀ կառավարություն"],"Ruben Sargsyan":["Ruben Sargsyan","Ռուբեն Սարգսյան"],
observer:["Independent observer","Անկախ դիտորդ"],election_quality:["Election quality","Ընտրությունների որակ"],economic_diplomacy:["Economic diplomacy","Տնտեսական դիվանագիտություն"],mixed_outcome:["Mixed documented outcome","Խառը փաստագրված արդյունք"],mixed_outcome_reported:["Mixed outcome reported","Խառը արդյունք է արձանագրվել"],
eyebrow:['DOCUMENTARY RESEARCH','ՓԱՍՏԱԹՂԹԱՅԻՆ ՀԵՏԱԶՈՏՈՒԹՅՈՒՆ'],
heading:['Statements, commitments & outcomes','Հայտարարություններ, հանձնառություններ և արդյունքներ'],
intro:['Follow a specific statement from original source to documented evidence. Evaluate the exact proposition or undertaking, not the person.','Հետևեք կոնկրետ հայտարարությանը սկզբնաղբյուրից մինչև փաստագրված արդյունք։ Գնահատեք կոնկրետ պնդումը կամ հանձնառությունը, ոչ անձին։'],
notice:['Purposively selected documentary pilot; single researcher coding, not independent gold labels, not a representative sample or a politician rating. Each finding has a historical observation cutoff.','Նպատակային ընտրված փորձնական փաստաթղթային ուսումնասիրություն՝ մեկ հետազոտողի դասակարգմամբ։ Սա անկախ ստուգված կամ ներկայացուցչական ընտրանք և անձանց վարկանիշ չէ։ Յուրաքանչյուր արդյունք ունի դիտարկման ավարտի պատմական ամսաթիվ։'],
browse:['Evidence register','Փաստերի գրանցամատյան'],
guide:['Filter by actor, topic, record type or assessment. Shared commitments do not imply individual responsibility.','Զտեք ըստ դերակատարի, թեմայի, գրառման տեսակի կամ գնահատման։ Համատեղ հանձնառությունները չեն ենթադրում անհատական պատասխանատվություն։'],
download:['Download research JSON','Ներբեռնել հետազոտական JSON-ը'],actor:['Actor','Դերակատար'],topic:['Topic','Թեմա'],kind:['Statement type','Հայտարարության տեսակ'],assessment:['Assessment','Գնահատում'],
method:['How to interpret this register','Ինչպես մեկնաբանել գրանցամատյանը'],
limits:['Source evidence is manually linked and scoped. A factual claim is supported only by relevant counterparty, mediator, authoritative legal records, or relevant statistical assessments, not repetition by the same party. A commitment is assessed against its specified target and deadline; an unknown event date remains unknown. Evidence of a missed deadline is not evidence of deceptive intent. Do not rank politicians from this selected sample.','Փաստաթղթերը կապակցված են ձեռքով՝ հստակ շրջանակով։ Փաստական պնդումը հաստատվում է համապատասխան մյուս կողմի, միջնորդի իրավական կամ վիճակագրական աղբյուրների միջոցով, ոչ նույն կողմի կրկնությամբ։ Հանձնառությունը համեմատվում է կոնկրետ նպատակի և ժամկետի հետ․ անհայտ ամսաթիվը մնում է անհայտ։ Ժամկետի խախտումը խաբեության ապացույց չէ։ Այս ընտրանքով քաղաքական գործիչներին մի դասակարգեք։'],
protocol:['Research protocol and reproducible code','Հետազոտության արձանագրություն և վերարտադրելի կոդ'],review:['Independent statement review','Հայտարարությունների անկախ ստուգում'],
all:['All','Բոլորը'],cases:['cases','դեպք'],loading:['Loading documentary register…','Բեռնվում է փաստաթղթային գրանցամատյանը…'],failed:['Register could not load.','Գրանցամատյանը չի բեռնվել։'],empty:['No cases match these filters.','Համապատասխան դեպքեր չկան։'],
factual_claim:['Factual claim','Փաստական պնդում'],commitment:['Commitment / institutional target','Հանձնառություն / ինստիտուցիոնալ նպատակ'],
individual:['Individual statement','Անհատական հայտարարություն'],joint:['Joint undertaking','Համատեղ հանձնառություն'],institutional:['Institutional programme','Ինստիտուցիոնալ ծրագիր'],
supported:['Supported by documents','Փաստաթղթերով հաստատված'],contradicted:['Contradicted by documents','Փաստաթղթերով հակասված'],conflicting_evidence:['Conflicting evidence','Հակասական ապացույցներ'],insufficient_evidence:['Insufficient evidence','Անբավարար ապացույցներ'],
completion_documented:['Target completion documented','Նպատակի կատարումը փաստագրված է'],progress_documented:['Progress documented','Առաջընթացը փաստագրված է'],outstanding_reported:['Outstanding reported','Չլուծված հարց է արձանագրվել'],reported_departure:['Policy departure reported','Քաղաքական ուղղության փոփոխություն է արձանագրվել'],
on_time:['Documented on time','Փաստագրված է ժամկետում'],after_deadline:['Documented after deadline','Փաստագրված է ժամկետից հետո'],timing_unresolved:['Exact timing unresolved','Ճշգրիտ ժամկետն անհայտ է'],deadline_passed_unresolved:['Deadline passed; completion unresolved','Ժամկետն անցել է․ կատարումը պարզված չէ'],deadline_not_passed:['Deadline not passed at cutoff','Դիտարկման ավարտին ժամկետը չէր անցել'],
statement:['Original proposition (paraphrase)','Սկզբնական պնդումը (վերապատում)'],criterion:['What is tested','Ինչն է ստուգվում'],conditions:['Scope and conditions','Շրջանակն ու պայմանները'],limit:['Interpretation and limits','Մեկնաբանություն և սահմանափակումներ'],cutoff:['Observation ends','Դիտարկման ավարտ'],deadline:['Stated deadline','Նշված վերջնաժամկետ'],no_deadline:['No exact date','Հստակ ամսաթիվ չկա'],days:['days','օր'],evidence:['Documentary evidence','Փաստաթղթային ապացույցներ'],anchor:['Original source','Սկզբնաղբյուր'],docdate:['Document date','Փաստաթղթի ամսաթիվ'],eventdate:['Event date','Իրադարձության ամսաթիվ'],unknown:['Exact event date not coded','Ճշգրիտ ամսաթիվը նշված չէ'],
corroborates:['Corroborates','Հաստատում է'],contradicts:['Contradicts','Հակասում է'],context:['Context only','Միայն համատեքստ'],target_completed:['Documents target completion','Փաստագրում է նպատակի կատարումը'],progress:['Documents progress','Փաստագրում է առաջընթացը'],outstanding:['Outstanding issue reported','Արձանագրում է չլուծված հարցը'],
'statistical_authority':['Statistical assessment','Վիճակագրական գնահատում'],economic_statistics:['Economic statistics','Տնտեսական վիճակագրություն'],constitutional_history:['Constitutional history','Սահմանադրական պատմություն'],education_pay:['Teacher pay','Ուսուցիչների վարձատրություն'],'Vahagn Khachaturyan':['Vahagn Khachaturyan','Վահագն Խաչատուրյան'],same_party:['Same party','Նույն կողմը'],counterparty:['Counterparty','Մյուս կողմը'],mediator:['Mediator','Միջնորդ'],legal_authority:['Legal authority','Իրավական աղբյուր'],implementer:['Implementing institution','Իրականացնող կառույց'],
karabakh_security:['Karabakh security','Ղարաբաղի անվտանգություն'],cepa:['CEPA','ՀԸԳՀ'],border_normalisation:['Border delimitation','Սահմանազատում'],euma:['EU monitoring','ԵՄ դիտորդական առաքելություն'],csto:['CSTO','ՀԱՊԿ'],visa:['Visa liberalisation','Վիզաների ազատականացում'],accession_law:['EU accession law','ԵՄ անդամակցության գործընթացի օրենք'],
'Serzh Sargsyan':['Serzh Sargsyan','Սերժ Սարգսյան'],'Nikol Pashinyan':['Nikol Pashinyan','Նիկոլ Փաշինյան'],'Ilham Aliyev':['Ilham Aliyev','Իլհամ Ալիև'],'Government of Armenia':['Government of Armenia','ՀՀ կառավարություն'],'Armenia and Azerbaijan border commissions':['Armenia and Azerbaijan border commissions','Հայաստանի և Ադրբեջանի սահմանային հանձնաժողովներ']
};
const t=k=>words[k]?.[lang==='en'?0:1]||k;
document.querySelectorAll('[data-t]').forEach(e=>e.textContent=t(e.dataset.t));
function el(tag,txt='',cls=''){const e=document.createElement(tag);e.textContent=txt;if(cls)e.className=cls;return e}
function local(v){return v[lang]}
function link(source){const a=el('a',source.publisher);const u=new URL(source.url);if(u.protocol==='https:'){a.href=u.href;a.target='_blank';a.rel='noopener noreferrer'}return a}
function sourceBlock(parent,s){const p=el('p','', 'evidence-source');p.append(link(s),document.createTextNode(' · '+t('docdate')+': '+s.document_date+' · '+s.locator));parent.append(p)}
function field(parent,k,v){const d=el('div','','evidence-field');d.append(el('h4',t(k)),el('p',v));parent.append(d)}
function renderCard(c){
 const a=el('article','','evidence-case');a.id=c.id;
 const top=el('div','','evidence-case-head');
 top.append(el('span',t(c.kind)+' · '+t(c.scope),'evidence-kicker'),el('span',t(c.assessment.status),'evidence-status'));
 a.append(top,el('h3',local(c.title)),el('p',c.actors.map(t).join(' · ')+' · '+t(c.topic),'note'),
 el('p',c.date+' · '+t('cutoff')+': '+c.cutoff,'note'));
 if(c.kind==='commitment'){
 const timing=c.assessment.timing==='not_applicable'?'': ' · '+t(c.assessment.timing)+(c.assessment.days_from_deadline!==null?' ('+Math.abs(c.assessment.days_from_deadline)+' '+t('days')+')':'');
 a.append(el('p',t('deadline')+': '+(c.deadline||t('no_deadline'))+timing,'evidence-deadline'));
 }
 const main=el('div','','evidence-fields');field(main,'statement',local(c.statement));field(main,'criterion',local(c.criterion));field(main,'conditions',local(c.conditions));field(main,'limit',local(c.limit));a.append(main);
 const origin=el('div','','evidence-origin');origin.append(el('h4',t('anchor')));sourceBlock(origin,c.anchor);a.append(origin,el('h4',t('evidence')));
 const list=el('ol','','evidence-events');
 for(const e of c.evidence){const li=el('li');li.append(el('p',t(e.relation)+' · '+t(e.role),'evidence-kicker'),el('p',local(e.note)),el('p',e.event_date?t('eventdate')+': '+e.event_date:t('unknown'),'note'));sourceBlock(li,e.source);list.append(li)}
 a.append(list);return a;
}
function opts(id,values){const e=$(id);e.replaceChildren(new Option(t('all'),''),...values.sort().map(v=>new Option(t(v),v)))}
$('results').textContent=t('loading');
fetch('data/evidence_register.json?v='+encodeURIComponent(ver)).then(r=>{if(!r.ok)throw Error('HTTP '+r.status);return r.json()}).then(data=>{
 const rows=data.cases;opts('actor',[...new Set(rows.flatMap(r=>r.actors))]);opts('topic',[...new Set(rows.map(r=>r.topic))]);opts('kind',[...new Set(rows.map(r=>r.kind))]);opts('status',[...new Set(rows.map(r=>r.assessment.status))]);
 function draw(){const sel=rows.filter(c=>(!$('actor').value||c.actors.includes($('actor').value))&&(!$('topic').value||c.topic===$('topic').value)&&(!$('kind').value||c.kind===$('kind').value)&&(!$('status').value||c.assessment.status===$('status').value));$('results').textContent=sel.length+' / '+rows.length+' '+t('cases');$('case-list').replaceChildren(...sel.map(renderCard));if(!sel.length)$('case-list').append(el('p',t('empty')))}
 ['actor','topic','kind','status'].forEach(id=>$(id).addEventListener('change',draw));$('fingerprint').textContent='Snapshot '+data.snapshot_date+' · SHA-256 '+data.input_sha256;draw();const requested=new URLSearchParams(location.search).get('case');if(requested){const target=document.getElementById(requested);if(target){target.scrollIntoView({block:'start'});target.style.outline='2px solid #337b67';target.style.scrollMarginTop='1rem'}}
}).catch(e=>{$('results').textContent=t('failed');console.error(e)});
})();
