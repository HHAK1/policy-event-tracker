'use strict';
const $=id=>document.getElementById(id);
const el=(tag,txt,cls)=>{const n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n};
const pretty=s=>s.replaceAll('_',' ');
const get=async path=>{const r=await fetch(path,{cache:'no-cache'});if(!r.ok)throw Error('Unable to load research snapshot');return r.json()};
function options(id,values){const s=$(id);s.append(new Option('All',''));[...new Set(values)].sort().forEach(v=>s.append(new Option(pretty(v),v)));}
function metric(label,value){const a=el('article');a.append(el('span',label),el('strong',value));$('metrics').append(a)}
function card(r,compact=false){const a=el('article',undefined,'record');const meta=el('div',undefined,'meta');[r.speech_date||r.publication_date,r.speaker,pretty(r.stance),pretty(r.speech_act)].forEach(s=>meta.append(el('span',s,'tag')));a.append(meta,el('h3',r.proposition),el('p',r.conditions,'note'));
if(r.deadline)a.append(el('p','Stated deadline: '+r.deadline,'evidence-deadline'));
const source=el('a','Official source ↗','source');source.href=r.source;source.target='_blank';source.rel='noopener noreferrer';
a.append(source,el('p','Text anchor: “'+r.anchor+'”','note'));
if(!compact)a.append(el('p',r.date_basis+' · '+r.statement_id,'note'));return a;}
async function main(){const [p,d]=await Promise.all([get('data/statement_review_packet.json'),get('data/statement_drafts.json')]);if(p.packet_id!==d.packet_id)throw Error('Snapshot mismatch');
const rows=p.items.map(r=>({...r,...d.labels[r.statement_id]}));const lookup=new Map(rows.map(r=>[r.statement_id,r]));
metric('Provisional statements',rows.length);metric('Political figures',new Set(rows.map(r=>r.speaker)).size);metric('Independent human reviews',d.independent_review_count);
$('fingerprint').textContent='Annotation packet: '+p.packet_id;
for(const [id,key] of [['speaker','speaker'],['topic','topic'],['act','speech_act'],['stance','stance']])options(id,rows.map(r=>r[key]));
function render(){const shown=rows.filter(r=>[['speaker','speaker'],['topic','topic'],['act','speech_act'],['stance','stance']].every(([id,key])=>!$(id).value||$(id).value===r[key])&&(!$('from').value||Number((r.speech_date||r.publication_date).slice(0,4))>=Number($('from').value))&&(!$('to').value||Number((r.speech_date||r.publication_date).slice(0,4))<=Number($('to').value))).sort((a,b)=>(b.speech_date||b.publication_date).localeCompare(a.speech_date||a.publication_date));
$('status').textContent=shown.length+' of '+rows.length+' provisional statements';$('statements').replaceChildren(...shown.map(r=>card(r)));}
for(const id of ['speaker','topic','act','stance','from','to'])$(id).addEventListener('input',render);render();
for(const pair of d.candidate_pairs){const a=el('div',undefined,'record');a.append(el('h3',pretty(pair.target)));const grid=el('div',undefined,'compare-controls');grid.append(card(lookup.get(pair.earlier),true),card(lookup.get(pair.later),true));a.append(grid,el('p','Compare actual proposition, referent, timeframe, conditions and authority before assigning a relationship.','note'));$('pairs').append(a);}}
main().catch(e=>{$('status').textContent=e.message;});
