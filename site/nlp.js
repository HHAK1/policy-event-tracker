'use strict';
(function(){
const $=id=>document.getElementById(id);
let preferred;try{preferred=localStorage.getItem('apw-language')}catch(_){}
const lang=(new URLSearchParams(location.search).get('lang')||preferred)==='en'?'en':'hy';
try{localStorage.setItem('apw-language',lang)}catch(_){}
document.documentElement.lang=lang;
$(lang).setAttribute('aria-current','page');$('home').href='index.html?lang='+lang;
const words={
eyebrow:['COMPUTATIONAL POLITICAL SCIENCE','ՀԱՇՎՈՂԱԿԱՆ ՔԱՂԱՔԱԳԻՏՈՒԹՅՈՒՆ'],
title:['Multilingual NLP research lab','Բազմալեզու տեքստային վերլուծության լաբորատորիա'],
intro:['Can a classifier distinguish commitments from forecasts, and support from opposition, in Armenian and English?','Կարո՞ղ է դասակարգիչը հայերենով և անգլերենով տարբերել հանձնառությունը կանխատեսումից, իսկ աջակցությունը՝ ընդդիմությունից։'],
notice:['Controlled hypothetical examples only. These are not real political statements or evidence of politician-level accuracy. No real-speaker conclusions are published from this experiment.','Միայն վերահսկվող, հիպոթետիկ օրինակներ։ Դրանք իրական քաղաքական հայտարարություններ չեն և չեն ապացուցում գործիչների մակարդակով ճշգրտություն։ Փորձարկումից իրական խոսողների մասին եզրակացություններ չեն հրապարակվում։'],
benchmark:['Held-out scenario benchmark','Առանձնացված սցենարների փորձարկում'],
protocol:['Entire policy scenarios and both language versions stay together in training or testing.','Քաղաքականության ամբողջական սցենարներն ու երկու լեզվական տարբերակները միասին են մնում ուսուցման կամ թեստավորման խմբում։'],
run:['Verified model run','Հաստատված մոդելի փորձարկում'],results:['Results JSON','Արդյունքների JSON'],task:['Task','Առաջադրանք'],training:['Training language','Ուսուցման լեզու'],metric:['Metric','Չափանիշ'],
small:['Only 16 test examples per language and task; scores are descriptive. A repeated template or familiar cue can inflate performance.','Յուրաքանչյուր լեզվի և առաջադրանքի համար ընդամենը 16 թեստային օրինակ կա։ Թվերը նկարագրական են։ Կրկնվող ձևանմուշները կամ ծանոթ բառերը կարող են ուռճացնել արդյունքները։'],
errors:['Inspect model errors','Դիտել մոդելի սխալները'],model:['Model','Մոդել'],language:['Test language','Թեստի լեզու'],
matrixnote:['Rows are expected labels, columns are predictions. Numbers count held-out examples.','Տողերը սպասվող պիտակներն են, սյուները՝ կանխատեսումները։ Թվերն առանձնացված օրինակների քանակներն են։'],
samples:['Held-out examples','Առանձնացված օրինակներ'],method:['Research protocol','Հետազոտության արձանագրություն'],
details:['All cases were written as hypothetical scenarios, with researcher-authored translations. The fixed split holds out four scenarios. English-only training tests cross-language transfer; bilingual training tests both languages with equal label counts. The experiment is not an estimate of performance on political speeches.','Բոլոր դեպքերը գրվել են որպես հիպոթետիկ սցենարներ՝ հետազոտողի թարգմանություններով։ Ֆիքսված բաժանումն առանձնացնում է չորս սցենար։ Միայն անգլերենով ուսուցումը ստուգում է միջլեզվային փոխանցումը, երկլեզու ուսուցումը՝ երկու լեզուները հավասար պիտակների քանակով։ Սա քաղաքական ելույթների վրա արդյունավետության գնահատում չէ։'],
dataset:['Download challenge dataset','Ներբեռնել փորձնական տվյալները'],code:['Methods and reproducible code','Մեթոդներ և վերարտադրելի կոդ'],review:['Independent real-statement review','Իրական հայտարարությունների անկախ ստուգում'],
rows:['Bilingual example rows','Երկլեզու օրինակներ'],train_groups:['Training scenarios','Ուսուցման սցենարներ'],test_groups:['Held-out scenarios','Առանձնացված սցենարներ'],
speech_act:['Speech act','Հայտարարության տեսակ'],stance:['Target-specific stance','Կոնկրետ հարցի նկատմամբ դիրքորոշում'],
bilingual:['Armenian + English','Հայերեն + անգլերեն'],english_only:['English only','Միայն անգլերեն'],macro_f1:['Macro-F1','Macro-F1'],accuracy:['Accuracy','Ճշգրտություն'],
en:['English','Անգլերեն'],hy:['Armenian','Հայերեն'],majority:['Majority baseline','Մեծամասնության բազային մոդել'],word_tfidf:['Word TF-IDF + logistic regression','Բառային TF-IDF + լոգիստիկ ռեգրեսիա'],char_tfidf:['Character TF-IDF + logistic regression','Նիշային TF-IDF + լոգիստիկ ռեգրեսիա'],e5_logreg:['Multilingual E5 embeddings + logistic regression','Բազմալեզու E5 վեկտորներ + լոգիստիկ ռեգրեսիա'],
factual_claim:['Factual claim','Փաստական պնդում'],commitment:['Commitment','Հանձնառություն'],forecast:['Forecast','Կանխատեսում'],opinion:['Opinion / value judgment','Կարծիք / արժեքային դատողություն'],
support:['Support','Աջակցություն'],oppose:['Oppose','Դեմ'],conditional:['Conditional','Պայմանական'],no_stance:['No expressed stance','Դիրքորոշում չի արտահայտվել'],
target:['Target proposition','Թիրախային պնդում'],expected:['Expected','Սպասվող'],predicted:['Predicted','Կանխատեսված'],match:['Correct','Ճիշտ'],mismatch:['Mismatch','Անհամապատասխան'],failed:['Results unavailable.','Արդյունքներն անհասանելի են։'],loading:['Loading experiment…','Բեռնվում է փորձարկումը…'],train:['Training examples','Ուսուցման օրինակներ'],test:['Test per language','Թեստային օրինակներ մեկ լեզվում'],
};
const t=k=>words[k]?.[lang==='en'?0:1]||k;
document.querySelectorAll('[data-t]').forEach(e=>e.textContent=t(e.dataset.t));
function e(tag,txt='',cls=''){const n=document.createElement(tag);n.textContent=txt;if(cls)n.className=cls;return n}
function options(id,values){$(id).replaceChildren(...values.map(v=>new Option(t(v),v)))}
function metricCard(label,val){const a=e('article');a.append(e('span',t(label)),e('strong',String(val)));return a}
const ver=new URL(document.currentScript.src).searchParams.get('v')||'dev';
const get=name=>fetch('data/'+name+'?v='+encodeURIComponent(ver)).then(r=>{if(!r.ok)throw Error(r.status);return r.json()});
$('status').textContent=t('loading');
Promise.all([get('nlp_results.json'),get('nlp_challenge.json')]).then(([r,d])=>{
 const data=new Map(d.rows.map(row=>[row.id,row]));
 const methods=[...new Set(r.metrics.map(m=>m.method))];
 $('coverage').replaceChildren(metricCard('rows',r.rows),metricCard('train_groups',r.train_groups.length),metricCard('test_groups',r.test_groups.length));
 options('task',['speech_act','stance']);options('training',['bilingual','english_only']);options('metric',['macro_f1','accuracy']);options('model',methods);options('test-language',['en','hy']);$('model').value=methods[methods.length-1];
 function draw(){
  const task=$('task').value,training=$('training').value,metric=$('metric').value,model=$('model').value,language=$('test-language').value;
  const rows=r.metrics.filter(m=>m.task===task&&m.training===training);
  $('status').textContent=t('train')+': '+rows[0].train_n+' · '+t('test')+': '+rows[0].n;
  const chart=$('chart');chart.replaceChildren();
  for(const method of methods){const a=e('div','','nlp-method');a.append(e('h3',t(method)));for(const l of ['en','hy']){
   const m=rows.find(x=>x.method===method&&x.language===l);const bar=e('div','','nlp-bar');const track=e('div','','nlp-track');const fill=e('div','',l==='en'?'nlp-fill en':'nlp-fill hy');fill.style.width=(m[metric]*100)+'%';track.append(fill);bar.append(e('span',t(l)),track,e('strong',(100*m[metric]).toFixed(1)+'%'));a.append(bar)}
   chart.append(a);
  }
  const m=rows.find(x=>x.method===model&&x.language===language);
  const table=e('table','','tone-table nlp-matrix');const head=e('thead'),hr=e('tr');hr.append(e('th',t('expected')+' / '+t('predicted')),...m.labels.map(x=>e('th',t(x))));head.append(hr);table.append(head);const body=e('tbody');
  m.labels.forEach((label,i)=>{const tr=e('tr');tr.append(e('th',t(label)),...m.confusion[i].map((x,j)=>e('td',String(x),i===j?'nlp-diagonal':'')));body.append(tr)});table.append(body);$('confusion').replaceChildren(table);
  const selected=r.predictions.filter(p=>p.task===task&&p.training===training&&p.method===model&&p.language===language);selected.sort((a,b)=>Number(a.expected===a.predicted)-Number(b.expected===b.predicted)||a.id.localeCompare(b.id));
  const root=$('examples');root.replaceChildren();for(const p of selected){const row=data.get(p.id),a=e('article','','record nlp-example');if(row.target)a.append(e('p',t('target')+': '+row.target,'note'));a.append(e('p',row.text,'nlp-sentence'),e('p',t('expected')+': '+t(p.expected)+' · '+t('predicted')+': '+t(p.predicted),'note'),e('span',t(p.expected===p.predicted?'match':'mismatch'),p.expected===p.predicted?'nlp-chip correct':'nlp-chip mismatch'));root.append(a)}
 }
 for(const id of ['task','training','metric','model','test-language'])$(id).addEventListener('change',draw);
 $('fingerprint').textContent='Dataset SHA-256 '+r.dataset_sha256+' · scikit-learn '+r.environment.sklearn+(r.embedding?' · '+r.embedding.name+' @ '+r.embedding.revision.slice(0,12):'');draw();
}).catch(err=>{$('status').textContent=t('failed');console.error(err)});
})();
