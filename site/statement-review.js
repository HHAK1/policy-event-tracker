'use strict';
const $=id=>document.getElementById(id);
const fields=['source_status','speaker','speech_date','date_basis','topic','target','proposition','stance','speech_act','conditions','deadline','review_notes'];
const choices={source_status:['verified','unavailable','changed','unclear'],stance:['support','oppose','conditional','mixed','no_stance','unclear'],speech_act:['factual_claim','forecast','commitment','normative_position','other','unclear']};
let packet;
const name=()=>$('reviewer').value.trim();
const key=()=> 'apw-statement:'+packet.packet_id+':'+name().toLowerCase();
function read(){return name()?JSON.parse(localStorage.getItem(key())||'{}'):{}}
function state(){const verified=$('source_status').value==='verified';$('verified').hidden=!verified;for(const f of fields.slice(1,-1)){ $(f).disabled=!verified;$(f).required=verified&&!['speech_date','deadline'].includes(f);}}
function line(tag,text){const e=document.createElement(tag);e.textContent=text;return e}
function display(){const r=packet.items.find(r=>r.statement_id===$('item').value);if(!r)return;
const labels=read(),saved=labels[r.statement_id]||{};for(const f of fields)$(f).value=saved[f]||'';
const link=line('a','Open official source ↗');link.href=r.source;link.target='_blank';link.rel='noopener noreferrer';
$('reference').replaceChildren(line('p','Publication date: '+r.publication_date+' · '+r.office+' · '+r.language),line('h3','Find: “'+r.anchor+'”'),link,line('p','Statement ID: '+r.statement_id));$('progress').textContent=Object.keys(labels).length+' / '+packet.items.length+' saved for this reviewer';state();}
function save(e){e.preventDefault();if(!name()){$('message').textContent='Enter a reviewer pseudonym.';return}
const row={};for(const f of fields)row[f]=$(f).disabled?'':$(f).value.trim();
if(!row.review_notes|| (row.source_status==='verified'&&['speaker','date_basis','topic','target','proposition','conditions','stance','speech_act'].some(f=>!row[f]))){$('message').textContent='Complete all required fields.';return}
if(row.deadline&&!(/^\d{4}$/.test(row.deadline)||(/^\d{4}-\d{2}-\d{2}$/.test(row.deadline)&&!Number.isNaN(Date.parse(row.deadline))&&new Date(row.deadline).toISOString().slice(0,10)===row.deadline))){$('message').textContent='Deadline must be YYYY or a valid YYYY-MM-DD.';return;}
try{const labels=read();labels[$('item').value]=row;localStorage.setItem(key(),JSON.stringify(labels));display();$('message').textContent='Saved locally.'}catch(e){$('message').textContent='Could not save: '+e.message}}
function exportReview(){if(!name()){$('message').textContent='Enter a reviewer pseudonym.';return}const labels=read();if(!Object.keys(labels).length){$('message').textContent='Save at least one statement first.';return}
const data={schema:packet.schema,packet_id:packet.packet_id,reviewer_id:name(),label_origin:'human_reviewer',labels};const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='statement-review-'+name().replace(/[^a-zA-Z0-9_-]/g,'_')+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);$('message').textContent='Review export prepared.'}
async function main(){const res=await fetch('data/statement_review_packet.json',{cache:'no-cache'});if(!res.ok)throw Error('Unable to load packet');packet=await res.json();for(const [f,v] of Object.entries(choices)){if(f!=='source_status')$(f).append(new Option('Select',''));v.forEach(x=>$(f).append(new Option(x.replaceAll('_',' '),x)));}
packet.items.forEach((r,i)=>$('item').append(new Option((i+1)+' · '+r.publication_date+' · '+r.statement_id,r.statement_id)));
$('source_status').addEventListener('change',state);$('item').addEventListener('change',display);$('reviewer').addEventListener('change',display);$('form').addEventListener('submit',save);$('next').addEventListener('click',()=>{$('item').selectedIndex=($('item').selectedIndex+1)%packet.items.length;display()});$('export').addEventListener('click',exportReview);display();}
main().catch(e=>{$('message').textContent=e.message;});
