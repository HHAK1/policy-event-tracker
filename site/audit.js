'use strict';
let saved;try{saved=localStorage.getItem('apw-language')}catch{}
const lang = (new URLSearchParams(location.search).get('lang')||saved)==='en'?'en':'hy';
try{localStorage.setItem('apw-language',lang)}catch{}
document.querySelector('.language-switch a[lang="'+lang+'"]').setAttribute('aria-current','page');
document.documentElement.lang = lang;
const hy = {
  title:'Իրական հայտարարությունների հավաքածուի աուդիտ',
  intro:'Որքա՞ն անկախ փաստական նյութ ունենք ժամանակային համեմատության մոդելի համար։',
  coverage:'Աղբյուրների ընդգրկում և փոխկախվածություն',
  explain:'Աղբյուրների խմբում միավորվում են նույն նույնացուցիչով, տեքստի նույն հեշով կամ լեզվի հատվածը հեռացնելուց հետո նույն պաշտոնական հղումով փաստաթղթերը։ Տարբեր հղումներով և տեքստերով թարգմանությունները կամ մոտ կրկնությունները կարող են չհայտնաբերվել։',
  dependence:'Ընդհանուր աղբյուրների խմբեր ունեցող զույգերը կազմում են կապակցված բաղադրիչներ։ Տարբեր բաղադրիչները կարելի է առանձնացնել՝ առանց հայտնի աղբյուրների խմբերի համընկնման։',
  temporal:'Ժամանակային թեստավորման հնարավորությունը',
  split:'Յուրաքանչյուր սահմանային ամսաթվի համար ուսուցման զույգի երկու աղբյուրներն էլ պետք է դրանից առաջ հրապարակված լինեն, իսկ թեստային զույգինը՝ այդ օրը կամ ավելի ուշ։ Սահմանը հատող զույգերը բացառվում են։ Ամսաթվերը հրապարակման օրերն են, ոչ թե խոսքի ստուգված ամսաթվերը։',
  date:'Սահմանային ամսաթիվ', train:'Ուսուցման զույգեր', test:'Թեստային զույգեր', excluded:'Բացառված', shared:'Ընդհանուր խմբեր',
  diagnostic:'Սրանք հնարավորության գնահատումներ են, ոչ թե ընտրված թեստային հավաքածու։ Դրանք չեն հաստատում դասերի հավասարակշռություն, լիարժեք անկախություն կամ մոդելի արդյունավետություն։',
  next:'Հաջորդ հետազոտական քայլերը',
  collect:'Հավաքել ավելի շատ տարբեր սկզբնաղբյուրներ յուրաքանչյուր ժամանակաշրջանից՝ ներառելով տարբեր դերակատարների և հաստատությունների։ Զույգերի ընտրությունից առաջ խմբավորել թարգմանություններն ու մոտ կրկնությունները։',
  review:'Անկախ դասակարգել փորձնական զույգերը ըստ խոսողի, հայտարարության տեսակի, դիրքորոշման, համադրելիության և կապի։ Նոր փաստաթղթեր առանձնացնել ապագա թեստի համար։',
  eval:'Լուծել տարաձայնությունները, ամրագրել ժամանակային թեստային բաժանումը առանց աղբյուրների խմբերի համընկնման և համեմատել բազային, բառային ու բազմալեզու մոդելները։ Հրապարակել ընդգրկումն ու անորոշության դեպքերը, ոչ թե անձնական ազնվության միավորներ։',
  workspace:'Անկախ գնահատման աշխատանքային հարթակ',speech:'Ընդլայնված սկզբնաղբյուրների շտեմարան',json:'Աուդիտի JSON',methods:'Վերարտադրելի մեթոդաբանություն',
};
const labels = {
  pairs:['Candidate pairs','Թեկնածու զույգեր'],
  urls:['Distinct source URLs','Տարբեր աղբյուրների հղումներ'],
  families:['Heuristic source families','Աղբյուրների մոտավոր խմբեր'],
  components:['Connected components','Կապակցված բաղադրիչներ'],
  maximum:['Largest component (pairs)','Ամենամեծ բաղադրիչը (զույգեր)'],
};
const msg=(en,arm)=>lang==='en'?en:arm;
if(lang==='hy') for(const node of document.querySelectorAll('[data-t]')) node.textContent=hy[node.dataset.t];
for (const id of ['home','review','speech']) document.getElementById(id).href += '?lang='+lang;
const version=new URL(document.currentScript.src).searchParams.get('v')||'dev';
function element(tag,text){const n=document.createElement(tag);n.textContent=text;return n;}
function metric(key,value){const a=document.createElement('article');a.append(element('span',labels[key][lang==='en'?0:1]),element('strong',value));return a;}
fetch('data/corpus_audit.json?v='+encodeURIComponent(version)).then(r=>{if(!r.ok)throw Error('Unavailable');return r.json()}).then(a=>{
  const n=a.component_pair_counts[0];
  document.getElementById('finding').textContent=a.retain_all_disjoint_split_possible
    ? msg('Multiple known source components exist. Check near-duplicates before splitting.','Կան աղբյուրների մի քանի հայտնի բաղադրիչներ։ Բաժանումից առաջ ստուգել մոտ կրկնությունները։')
    : msg('All '+a.pair_count+' pairs form one connected source component. Keeping every pair while creating a source-family-disjoint train/test split is impossible under these links.','Բոլոր '+a.pair_count+' զույգերը կազմում են մեկ կապակցված բաղադրիչ։ Այս կապերի դեպքում հնարավոր չէ պահպանել բոլոր զույգերը՝ առանց ուսուցման և թեստային աղբյուրների խմբերի համընկնման։');
  document.getElementById('metrics').replaceChildren(metric('pairs',a.pair_count),metric('urls',a.source_urls),metric('families',a.source_families),metric('components',a.component_pair_counts.length),metric('maximum',n));
  document.getElementById('components').append(element('p',msg('Pairs per component: ','Զույգերն ըստ բաղադրիչի՝ ')+a.component_pair_counts.join(', ')));
  for(const s of a.temporal_splits){
    const row=document.createElement('tr');
    for(const value of [s.cutoff,s.train_pairs,s.test_pairs,s.excluded_pairs,s.shared_families])row.append(element('td',value));
    document.getElementById('splits').append(row);
  }
  document.getElementById('packet').textContent='Packet SHA-256: '+a.packet_id;
}).catch(()=>{document.getElementById('finding').textContent=msg('Audit unavailable.','Աուդիտն անհասանելի է։');});
