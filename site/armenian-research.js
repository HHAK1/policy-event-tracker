'use strict';
const $=id=>document.getElementById(id);
const hy=new URLSearchParams(location.search).get('lang')==='hy';
const names={'Nikol Pashinyan':'Նիկոլ Փաշինյան','Serzh Sargsyan':'Սերժ Սարգսյան','Armen Sarkissian':'Արմեն Սարգսյան','Vahagn Khachaturyan':'Վահագն Խաչատուրյան'};
const dict={
title:'Հայաստանի քաղաքական խոսույթը',subtitle:'Ուսումնասիրեք հայերեն սկզբնաղբյուրները, քաղաքական դիրքորոշումները և մեքենայական ուսուցման փորձերը տարբեր ժամանակաշրջաններում։',explore:'Դիտել հայտարարությունները',lab:'ՄՈւ գնահատում',annotate:'Անկախ պիտակավորում',warning:'ԱԲ-ի աջակցությամբ նախնական պիտակավորում և նպատակային ընտրանք։ Դիրքորոշումը կամ խոսքի տոնը ճշմարտացիության կամ քաղաքական արդյունավետության չափանիշ չեն։',timeline_kicker:'ՍԿԶԲՆԱՂԲՅՈՒՐՆԵՐՈՎ ԺԱՄԱՆԱԿԱԳԻԾ',timeline:'Քաղաքական դիրքորոշումներ',english:'V13 անգլերեն փորձնական ընտրանք',figure:'Քաղաքական գործիչ',target:'Քաղաքական թիրախ',stance:'Դիրքորոշում',act:'Խոսքային ակտ',start:'Սկսած տարուց',end:'Մինչև տարի',timeline_note:'Եթե ելույթի ամսաթիվն անհայտ է, կիրառվում է հրապարակման ամսաթիվը։ Նույն թիրախը համադրելիության ապացույց չէ։',bench_kicker:'ՏԱՐԱՆՋԱՏՎԱԾ ԳՆԱՀԱՏՈՒՄ',bench_note:'Մոդելները դասակարգում են հայերեն սկզբնաղբյուրների հատվածները, ոչ թե վերևում ներկայացված վերապատումները։ Պիտակները նախնական են։ Մոդելին առանձին չեն տրվում գործչի անունը, ամսաթիվը, պիտակը կամ հղումը, սակայն անունը կարող է հանդիպել բնագրում։',split:'Գնահատման բաժանում',task:'Առաջադրանք',method:'Մեթոդ',matrix:'Սխալների մատրից',matrix_note:'Տողերը՝ նախնական պիտակներ, սյուները՝ կանխատեսված պիտակներ։ Macro-F1-ը հաշվարկվում է թեստում առկա դասերի համար։ Հազվադեպ և ուսուցման ընթացքում չհանդիպած դասերը նշվում են։',errors:'Դիտել անհամաձայնությունները',annotation_kicker:'ՄԱՐԴՈՒ ԿՈՂՄԻՑ ՍՏՈՒԳՈՒՄ',annotation_note:'Հայերեն ստուգման աղյուսակը չի պարունակում նախնական պիտակներ կամ կանխատեսումներ։ Առանձին հերթը յուրաքանչյուր փաստաթղթին հատկացնում է հնարավոր երեք հայտարարության տեղ. դրանք դեռ ընտրված հայտարարություններ չեն։',review_sheet:'Ներբեռնել հայերեն ստուգման աղյուսակը',queue:'Ներբեռնել երկլեզու հերթը',packet:'Ֆիքսված փաթեթ JSON',review_rule:'Գրանցեք խոսողին, ելույթի ամսաթիվը, վերապատումը, թիրախի նկատմամբ դիրքորոշումը, խոսքային ակտը և պայմանները։ Անհամաձայնությունը գնահատելուց առաջ անհրաժեշտ է երկու անկախ պիտակավորում։ 2024-ից հետո փաստաթղթերը ներառված չեն։',protocol:'Վերարտադրելիություն և սահմանափակումներ',provenance:'Կարճ հենաբառերը ստուգվել են վեբ-աղբյուրում։ Հեշերը վերաբերում են փորձի մեջ կիրառված հատվածներին, ոչ թե նախկինում ֆիքսված պարբերությանը։ Բնագրերը չեն վերահրապարակվում։ Ընտրանքը փոքր և անհավասարակշիռ է։',codebook:'Մեթոդաբանություն և մոդելի քարտ',results:'Արդյունքներ և բաժանման ցանկ JSON',code:'Փորձի կոդ'};
const labels={support:'Աջակցում է',oppose:'Դեմ է',conditional:'Պայմանական',mixed:'Խառը',no_stance:'Առանց դիրքորոշման',unclear:'Անորոշ',factual_claim:'Փաստական պնդում',forecast:'Կանխատեսում',commitment:'Պարտավորություն',normative_position:'Քաղաքական դիրքորոշում',other:'Այլ',speech_act:'Խոսքային ակտ',stance:'Դիրքորոշում',document_held_out:'Ըստ փաստաթղթի',speaker_held_out:'Ըստ խոսողի',target_held_out:'Ըստ քաղաքական թիրախի',balanced_char_target_text:'Հավասարակշռված նիշային TF-IDF · թիրախ + բնագիր',balanced_char_text:'Հավասարակշռված նիշային TF-IDF · բնագիր',temporal_2023:'2023 թ. ժամանակային թեստ',majority:'Մեծամասնության դաս',char_text:'Նիշային TF-IDF · բնագիր',char_target_only:'Նիշային TF-IDF · միայն թիրախ',char_target_text:'Նիշային TF-IDF · թիրախ + բնագիր',word_target_text:'Բառային TF-IDF · թիրախ + բնագիր',word_text:'Բառային TF-IDF · բնագիր'};
const en={support:'Support',oppose:'Oppose',conditional:'Conditional',mixed:'Mixed',no_stance:'No stance',unclear:'Unclear',factual_claim:'Factual assertion',forecast:'Forecast',commitment:'Commitment',normative_position:'Normative position',other:'Other',speech_act:'Speech act',stance:'Stance',document_held_out:'Hold out each document group',speaker_held_out:'Hold out each speaker',target_held_out:'Hold out each policy target',balanced_char_target_text:'Balanced character TF-IDF · target + text',balanced_char_text:'Balanced character TF-IDF · text',temporal_2023:'2023 temporal test',majority:'Majority class',char_text:'Character TF-IDF · text',char_target_only:'Character TF-IDF · target only',char_target_text:'Character TF-IDF · target + text',word_target_text:'Word TF-IDF · target + text',word_text:'Word TF-IDF · text'};
const t=(a,b)=>hy?b:a;
const lab=x=>(hy?labels[x]:en[x])||x;
const name=x=>hy?(names[x]||x):x;
const el=(tag,txt,cls)=>{const a=document.createElement(tag);if(txt!==undefined)a.textContent=txt;if(cls)a.className=cls;return a};
const fetchJSON=async p=>{const r=await fetch(p,{cache:'no-cache'});if(!r.ok)throw Error('Research data unavailable');return r.json()};
const unique=a=>[...new Set(a)].sort();
const opt=(id,vs,format=lab,all=true)=>{const node=$(id);node.replaceChildren();if(all)node.append(new Option(t('All','Բոլորը'),''));vs.forEach(v=>node.append(new Option(format(v),v)));};
function metric(id,l,v){const a=el('article');a.append(el('span',l),el('strong',v));$(id).append(a);}
function bar(label,value,total,display){const row=el('div',undefined,'v14-bar');row.append(el('span',label),el('div',undefined,'nlp-track'),el('strong',display));const fill=el('div',undefined,'nlp-fill en');fill.style.width=(total?100*value/total:0)+'%';row.children[1].append(fill);return row;}
function sourceLink(r){const a=el('a',t('Official Armenian source','Հայերեն սկզբնաղբյուր'),'source');a.href=r.source;a.target='_blank';a.rel='noopener noreferrer';return a}
function card(r){const a=el('article',undefined,'record v14-statement');const meta=el('div',undefined,'meta');[r.speech_date||r.publication_date,name(r.speaker),lab(r.stance),lab(r.speech_act)].forEach(s=>meta.append(el('span',s,'tag')));a.append(meta,el('h3',hy?r.paraphrase_hy:r.paraphrase_en),el('p',t('Target: ','Թիրախ՝ ')+(hy?r.target_hy:r.target_en),'v14-target'));a.append(el('p',t('Scope: ','Համատեքստ (անգլերեն)՝ ')+r.scope,'note'));if(r.deadline)a.append(el('p',t('Stated deadline: ','Նշված ժամկետ՝ ')+r.deadline,'note'));a.append(sourceLink(r),el('p',t('Find in source: ','Գտնել բնագրում՝ ')+'“'+r.anchor+'”','note'));if(!r.speech_date)a.append(el('p',t('Publication date only','Միայն հրապարակման ամսաթիվը'),'note'));return a}
function table(headers,rows){const tab=el('table',undefined,'tone-table');const head=el('thead');const tr=el('tr');headers.forEach(h=>tr.append(el('th',h)));head.append(tr);const body=el('tbody');rows.forEach(r=>{const tr=el('tr');r.forEach(v=>tr.append(el('td',v)));body.append(tr)});tab.append(head,body);return tab;}
async function main(){
 if(hy){document.documentElement.lang='hy';document.querySelectorAll('[data-i]').forEach(n=>{if(dict[n.dataset.i])n.textContent=dict[n.dataset.i]})}
 document.querySelectorAll('.language-switch a').forEach(a=>{if(a.lang===(hy?'hy':'en'))a.setAttribute('aria-current','page')});
 const [packet,data,report,summary]=await Promise.all(['armenian_review_packet.json','armenian_drafts.json','armenian_ml_results.json','armenian_summary.json'].map(n=>fetchJSON('data/'+n)));
 if(packet.packet_id!==data.packet_id||report.packet_id!==packet.packet_id)throw Error('Snapshot mismatch');
 const rows=packet.items.map(r=>({...r,...data.drafts[r.statement_id]}));const lookup=new Map(rows.map(r=>[r.statement_id,r]));
 metric('metrics',t('Provisional Armenian statements','Հայերեն նախնական հայտարարություններ'),rows.length);
 metric('metrics',t('Original source documents','Սկզբնաղբյուրներ'),unique(rows.map(r=>r.source)).length);
 metric('metrics',t('Political figures','Քաղաքական գործիչներ'),unique(rows.map(r=>r.speaker)).length);
 metric('annotation-metrics',t('Blind fixed-item reviews to complete','Ֆիքսված ստուգման ենթակա պիտակներ'),rows.length);
 metric('annotation-metrics',t('Discovery slots (unfilled)','Հայտնաբերման տեղեր (չլրացված)'),summary.discovery_slots);
 metric('annotation-metrics',t('Completed independent reviews','Անկախ ավարտված ստուգումներ'),data.independent_reviews);
 $('fingerprint').textContent='Annotation packet: '+packet.packet_id+' · Experiment contexts: '+report.contexts.length;
 opt('speaker',unique(rows.map(r=>r.speaker)),name);
 opt('target',unique(rows.map(r=>r.target_id)),id=>hy?data.targets[id].hy:data.targets[id].en);
 opt('stance',unique(rows.map(r=>r.stance)));opt('act',unique(rows.map(r=>r.speech_act)));
 const years=unique(rows.map(r=>r.publication_date.slice(0,4)));
 opt('from',years,x=>x);opt('to',years,x=>x);
 function renderTimeline(){const shown=rows.filter(r=>[['speaker','speaker'],['target','target_id'],['stance','stance'],['act','speech_act']].every(([id,key])=>!$(id).value||$(id).value===r[key])&&(!$('from').value||r.publication_date.slice(0,4)>=$('from').value)&&(!$('to').value||r.publication_date.slice(0,4)<=$('to').value)).sort((a,b)=>(a.speech_date||a.publication_date).localeCompare(b.speech_date||b.publication_date));
 $('status').textContent=shown.length+' / '+rows.length+' '+t('selected provisional statements','ընտրված նախնական հայտարարություն');$('statement-list').replaceChildren(...shown.map(card));
 const dist=$('distributions');dist.replaceChildren();const count=new Map();for(const r of shown)count.set(r.stance,(count.get(r.stance)||0)+1);for(const s of ['support','oppose','conditional','no_stance','mixed','unclear'])if(count.has(s))dist.append(bar(lab(s),count.get(s),shown.length,String(count.get(s))));
 }
 for(const id of ['speaker','target','stance','act','from','to'])$(id).addEventListener('change',renderTimeline);renderTimeline();
 opt('regime',['document_held_out','speaker_held_out','target_held_out','temporal_2023'],lab,false);opt('task',['stance','speech_act'],lab,false);
 function current(){return report.metrics.filter(m=>m.regime===$('regime').value&&m.task===$('task').value)}
 function renderModels(){const mm=current();const old=$('method').value;opt('method',mm.map(m=>m.method),lab,false);if(mm.some(m=>m.method===old))$('method').value=old;
 $('model-results').replaceChildren();for(const m of mm){const tile=el('div',undefined,'nlp-method');tile.append(el('h3',lab(m.method)),bar('Macro-F1',m.macro_f1,1,m.macro_f1.toFixed(3)),bar(t('Accuracy','Ճշտություն'),m.accuracy,1,m.accuracy.toFixed(3)));$('model-results').append(tile)}
 const first=mm[0];$('split-info').textContent=first?t('Test examples: ','Թեստային օրինակներ՝ ')+first.n+' · '+t('Folds: ','Բաժանումներ՝ ')+first.folds+' · '+t('Test labels absent from training: ','Ուսուցման մեջ բացակայող պիտակներ՝ ')+first.unseen_label_n:'';renderDetail();}
 function renderDetail(){const m=current().find(m=>m.method===$('method').value);if(!m)return;
 // Show all truth/prediction labels occurring in the selected experiment.
 const used=m.labels.map((_,i)=>i).filter(i=>m.confusion[i].some(v=>v)||m.confusion.some(r=>r[i]));
 $('matrix').replaceChildren(table(['',...used.map(i=>lab(m.labels[i]))],used.map(i=>[lab(m.labels[i]),...used.map(j=>m.confusion[i][j])])));
 const errors=report.predictions.filter(p=>p.regime===m.regime&&p.task===m.task&&p.method===m.method&&p.expected!==p.predicted);
 const root=$('error-list');root.replaceChildren();root.append(el('p',errors.length+' / '+m.n+' '+t('disagreements','անհամաձայնություն'),'note'));
 for(const p of errors){const r=lookup.get(p.statement_id),a=el('div',undefined,'record');a.append(el('p',hy?r.paraphrase_hy:r.paraphrase_en),el('p',t('Reference: ','Նախնական՝ ')+lab(p.expected)+' · '+t('Model: ','Մոդել՝ ')+lab(p.predicted),'note'),sourceLink(r));root.append(a);}
 }
 $('regime').addEventListener('change',renderModels);$('task').addEventListener('change',renderModels);$('method').addEventListener('change',renderDetail);renderModels();
}
main().catch(e=>{$('status').textContent=e.message;$('split-info').textContent=e.message;});
