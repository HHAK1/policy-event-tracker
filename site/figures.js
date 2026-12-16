'use strict';
(function(){
const $f=id=>document.getElementById(id);
function el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e}
function options(id,values){const e=$f(id);e.replaceChildren();for(const [k,v] of values){const o=el('option',v);o.value=k;e.append(o)}}
async function load(){try{
const [translations,res]=await Promise.all([translationsReady,fetch(dataURL('historical_comparison.json'))]);if(!res.ok)throw Error('HTTP '+res.status);
const rows=await res.json(),actors=['Serzh Sargsyan','Nikol Pashinyan','Ararat Mirzoyan'].filter(a=>rows.some(r=>r.actor===a));
options('figure-actor',actors.map(a=>[a,localizedActor({actor:a},translations)]));
options('figure-period',[['',tr('All periods')],...periods.map(p=>[p[0],tr(p[1])])]);
function topics(){const a=$f('figure-actor').value;options('figure-topic',[['',tr('All topics')],...Array.from(new Set(rows.filter(r=>r.actor===a).map(r=>r.case_id))).sort().map(k=>[k,title(k)])])}
function card(r){const a=el('article',undefined,'record');a.append(el('div',r.event_date+' · '+title(r.kind)+' · '+title(r.case_id),'note'),el('h3',localizedDescription(r,translations)),el('p',localizedActor(r,translations),'note'));const u=new URL(r.source);if(u.protocol==='https:'){const link=el('a',tr('Read original source'));link.href=u.href;link.rel='noopener noreferrer';link.target='_blank';a.append(link)}return a}
function draw(){const actor=$f('figure-actor').value,period=$f('figure-period').value,topic=$f('figure-topic').value;const selected=rows.filter(r=>r.actor===actor&&(!period||periodOf(r.event_date)===period)&&(!topic||r.case_id===topic)).sort((a,b)=>a.event_date.localeCompare(b.event_date));$f('figure-count').textContent=tr('Attributed records')+': '+selected.length;const root=$f('figure-records');root.replaceChildren(...selected.map(card));if(!selected.length)root.append(el('p',tr('No matching records. Try changing the filters.')));const cases=new Set(selected.map(r=>r.case_id));const related=rows.filter(r=>r.actor!==actor&&cases.has(r.case_id)&&['institutional_action','legal_milestone','external_observation','commitment'].includes(r.kind)).sort((a,b)=>a.event_date.localeCompare(b.event_date));const rr=$f('figure-related');rr.replaceChildren(...related.map(card));if(!related.length)rr.append(el('p',tr('No related events in this selected sample.')))}
$f('figure-actor').onchange=()=>{topics();draw()};for(const id of ['figure-period','figure-topic'])$f(id).onchange=draw;topics();draw()
}catch(e){$f('figure-count').textContent=tr('Historical comparison unavailable.');console.error(e)}}
load();
})();