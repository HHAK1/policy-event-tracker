'use strict';
let saved;try{saved=localStorage.getItem('apw-language')}catch{}
const lang=(new URLSearchParams(location.search).get('lang')||saved)==='en'?'en':'hy';
try{localStorage.setItem('apw-language',lang)}catch{}
document.documentElement.lang=lang;
document.querySelector('.language-switch a[lang="'+lang+'"]').setAttribute('aria-current','page');
const hy={
 title:'Քաղաքական ելույթների սկզբնաղբյուրների շտեմարան',intro:'Առաջին ժամանակային փորձարկման համընկնող աղբյուրներից դուրս շերտավորված ընտրանք։',
 notice:'Մշակված փաստաթղթերը թեկնածուներ են, ոչ թե անձանց վերագրված ստուգված հայտարարություններ։ Խոսողները, խոսքի ամսաթվերը, քաղաքական թիրախներն ու պնդումները պահանջում են անկախ ստուգում։',
 coverage:'Հավաքագրում և տեքստի առանձնացում',packet:'Ընտրանքի փաթեթ',results:'Արդյունքների JSON',period:'Հրապարակման ժամանակաշրջան',selected:'Ընտրված',accepted:'Առանձնացված և պահպանված',yield:'Պահպանման բաժին (մշակված/ընտրված)',reserve:'Առաջարկվող բաժին',
 reserveNote:'Մինչև պիտակավորումը առաջարկվում է 2024 թ. հրապարակման սահմանագիծը․ ավելի վաղ փաստաթղթերը՝ մշակման համար, ուշ փաստաթղթերը՝ ապագա գնահատման համար։ Նախքան վերջնական բաժանումը պետք է ստուգել կրկնությունները, խոսքի իրական ամսաթվերը և դասերի ընդգրկումը։',
 browse:'Դիտել սկզբնաղբյուրները',institution:'Աղբյուրի հաստատություն',language:'Լեզու',search:'Որոնել հղման նույնացուցիչով',more:'Ցուցադրել ավելին',review:'Փաստաթղթերի անկախ դասակարգում',
 instructions:'Յուրաքանչյուր գնահատողի համար ներբեռնեք դատարկ ձևաթուղթ։ Կարդացեք սկզբնաղբյուրը, առանձնացրեք հատվածը, ստուգեք խոսողին, նշեք խոսքի իրական ամսաթիվը (եթե հայտնի է), քաղաքական թիրախը, պնդումը, դիրքորոշումն ու հայտարարության տեսակը։ Մի պատճենեք ամբողջ ելույթները։ Անհասանելի կամ անորոշ դեպքերը նշեք բացահայտ։ Մի ենթադրեք խոսողին ըստ հրապարակող հաստատության։',
 download:'Ներբեռնել մշակման ձևաթուղթը',reserveSheet:'Առանձին գնահատման պահուստի ձևաթուղթ',paired:'Առկա 60 զույգերի գնահատում',method:'Հետազոտության մեթոդաբանություն'
};
const names={
 pre2016:['Before 2016','Մինչև 2016'],pre_2018:['2016–May 2018','2016–2018 մայիս'],prewar:['May 2018–Sep 2020','2018 մայիս–2020 սեպտեմբեր'],war:['2020 war period','2020 թ. պատերազմի շրջան'],postwar:['Nov 2020–Sep 2023','2020 նոյեմբեր–2023 սեպտեմբեր'],artsakh_crisis:['Late 2023','2023 թ. վերջ'],recent:['2024 onward','2024-ից'],other:['Other','Այլ'],
 en:['English','Անգլերեն'],hy:['Armenian','Հայերեն'],pm:['Prime Minister archive','Վարչապետի արխիվ'],president:['President archive','Նախագահի արխիվ'],
 'statements-and-messages':['Statements and messages','Հայտարարություններ և ուղերձներ'],'interviews-and-press-conferences':['Interviews and press conferences','Հարցազրույցներ և ասուլիսներ']
};
const msg=(en,arm)=>lang==='en'?en:arm;
const name=k=>names[k]?.[lang==='en'?0:1]||k;
const $=id=>document.getElementById(id);
if(lang==='hy') for(const node of document.querySelectorAll('[data-t]'))node.textContent=hy[node.dataset.t];
for (const id of ['home','pairlink']) $(id).href+='?lang='+lang;
const version=new URL(document.currentScript.src).searchParams.get('v')||'dev';
const load=p=>fetch('data/'+p+'?v='+encodeURIComponent(version)).then(r=>{if(!r.ok)throw Error('Unavailable');return r.json()});
function el(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;}
function metric(label,value){const a=el('article');a.append(el('span',label),el('strong',value));return a;}
function options(id,values){const sel=$(id);sel.append(new Option(msg('All','Բոլորը'),''));for(const v of values)sel.append(new Option(name(v),v));}
Promise.all([load('speech_inventory_packet.json'),load('speech_inventory.json')]).then(([p,r])=>{
 if(p.packet_id!==r.packet_id)throw Error('Packet mismatch');
 $('provenance').textContent=msg('Archive run ','Արխիվի փորձարկում ')+p.archive_run+' · ';const run=el('a',msg('Verified extraction run ','Հաստատված տեքստի առանձնացման փորձարկում ')+r.run_id);run.href='https://github.com/HHAK1/policy-event-tracker/actions/runs/'+r.run_id;$('provenance').append(run);
 $('metrics').replaceChildren(
   metric(msg('Eligible archive URLs','Համապատասխան արխիվային հղումներ'),p.archive_candidates),
   metric(msg('URL families selected','Ընտրված աղբյուրների խմբեր'),r.selected),
   metric(msg('Extracted documents','Առանձնացված փաստաթղթեր'),r.extracted),
   metric(msg('Retained distinct candidates','Պահպանված տարբեր թեկնածուներ'),r.distinct_candidates),
   metric(msg('Retained paragraphs','Պահպանված պարբերությունների քանակ'),r.paragraphs));
 $('status').textContent=msg('Exact hash exclusions: ','Նույն հեշով բացառված՝ ')+r.exact_hash_exclusions+' · '+msg('Human verified speakers: 0','Անկախ ստուգված խոսողներ՝ 0')+' · '+msg('Processed but not extracted: ','Մշակված, բայց չառանձնացված՝ ')+(r.processed-r.extracted)+' · '+msg('Pending source reports: ','Սպասվող աղբյուրներ՝ ')+r.pending;
 $('breakdown').replaceChildren(...['pm','president'].map(k=>metric(name(k),r.by_office[k]||0)),...['hy','en'].map(k=>metric(name(k),r.by_language[k]||0)));
 const order=['pre2016','pre_2018','prewar','war','postwar','artsakh_crisis','recent','other'];
 for(const key of order){
   const selected=p.rows.filter(x=>x.period===key).length;if(!selected)continue;const processed=p.rows.filter(x=>x.period===key&&r.completed_offices.includes(x.office)).length;
   const retained=r.by_period[key]||0;const tr=el('tr');for(const v of [name(key),selected,retained,processed?(100*retained/processed).toFixed(1)+'% ('+processed+'/'+selected+')':'—',key==='recent'?msg('Evaluation reserve','Գնահատման պահուստ'):msg('Development','Մշակում')])tr.append(el('td',v));$('periods').append(tr);
 }
 const rows=r.rows.slice().sort((a,b)=>b.publication_date.localeCompare(a.publication_date)||a.source.localeCompare(b.source));
 options('p',order.filter(k=>rows.some(x=>x.period===k)));options('o',['pm','president']);options('l',['hy','en']);
 let limit=30;
 function render(){
   const query=$('q').value.trim().toLowerCase();
   const filtered=rows.filter(x=>(!$('p').value||x.period===$('p').value)&&(!$('o').value||x.office===$('o').value)&&(!$('l').value||x.language===$('l').value)&&(!query||x.source.toLowerCase().includes(query)));
   $('count').textContent=msg('Matching documents: ','Համապատասխան փաստաթղթեր՝ ')+filtered.length+' / '+rows.length;
   $('documents').replaceChildren();
   for(const x of filtered.slice(0,limit)){
     const a=el('article');a.className='record';const link=el('a',x.source.split('/').filter(Boolean).at(-1).replaceAll('-',' '));link.href=x.source;link.target='_blank';link.rel='noopener noreferrer';
     const details=el('p',x.publication_date+' · '+name(x.office)+' · '+name(x.language)+' · '+name(x.section)+' · '+x.paragraph_count+' '+msg('paragraphs','պարբերություն'));
     details.className='note';a.append(el('h3'),details);a.firstChild.append(link);$('documents').append(a);
   }
   $('more').hidden=filtered.length<=limit;
 }
 for(const id of ['p','o','l','q'])$(id).addEventListener(id==='q'?'input':'change',()=>{limit=30;render()});
 $('more').addEventListener('click',()=>{limit+=30;render()});render();
 $('fingerprint').textContent='Packet SHA-256: '+p.packet_id+' · '+msg('Source metadata only; review labels deliberately blank.','Միայն աղբյուրների մետատվյալներ։ Գնահատման պիտակները դատարկ են։');
}).catch(()=>{$('status').textContent=msg('Collection unavailable.','Տվյալներն անհասանելի են։')});
