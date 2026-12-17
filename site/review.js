'use strict';
(() => {
 const $=id=>document.getElementById(id);
 const status=(msg,err=false)=>{$('feedback').textContent=msg;$('feedback').classList.toggle('error',err)};
 const sources={verified:'Verified in original source',unavailable:'Source unavailable',changed:'Source changed / passage not located',unclear:'Attribution or passage unclear'};
 const tri={yes:'Yes',no:'No',unclear:'Unclear'};
 const stances={support:'Supports proposition',oppose:'Opposes proposition',conditional:'Conditional support / opposition',mixed:'Mixed',no_stance:'No expressed stance',unclear:'Unclear'};
 const acts={factual_claim:'Factual claim',forecast:'Forecast',commitment:'Commitment',normative_position:'Policy / normative position',other:'Other',unclear:'Unclear'};
 const relations={consistent:'Consistent position',position_shift:'Substantive position shift',qualified_change:'Qualified or conditional change',incompatible_claims:'Incompatible factual claims',not_comparable:'Not comparable',insufficient_evidence:'Insufficient evidence'};
 const topics={karabakh_security:'Karabakh / Artsakh security',eu_integration:'European integration',csto:'CSTO and security',border_peace:'Border and peace process',economic_policy:'Economic policy'};
 let pool,order=[],cursor=0,review=null,dirty=false,storageOK=true;
 const make=(tag,txt,cls)=>{let e=document.createElement(tag);if(txt)e.textContent=txt;if(cls)e.className=cls;return e};
 function fill(select,choices){select.replaceChildren(new Option('Select…',''));for(const [v,t] of Object.entries(choices))select.add(new Option(t,v))}
 function field(parent,name,label,choices,type='text',placeholder=''){
   const wrap=make('label',label);let input;
   if(choices){input=make('select');fill(input,choices)}
   else {input=make(type==='textarea'?'textarea':'input');if(type!=='textarea')input.type=type;if(placeholder)input.placeholder=placeholder}
   input.name=name;wrap.append(input);parent.append(wrap);return input;
 }
 function sideCard(side,item){
   const card=make('article','','source-card'), label=side==='earlier'?'Earlier publication':'Later publication';
   card.append(make('h3',label),make('p','Publication date: '+item.publication_date,'review-detail'));
   const url=new URL(item.source);
   if(url.protocol!=='https:'||!['www.primeminister.am','www.president.am'].includes(url.hostname))throw Error('Unexpected source origin');
   const link=make('a','Open original source ↗');link.href=url.href;link.target='_blank';link.rel='noopener noreferrer';card.append(link);
   card.append(make('p','Extractor paragraph '+item.locator+' · '+item.selector,'review-detail'));
   const details=make('details');details.append(make('summary','Source fingerprint'),make('p','Document SHA-256: '+item.text_sha256,'review-detail'));card.append(details);
   field(card,side+'_source_status','Source / attribution status',sources);
   field(card,side+'_speaker','Verified speaker',null,'text','Canonical name, not publisher');
   field(card,side+'_speech_date','Actual speech date (if known)',null,'date');
   field(card,side+'_proposition','Specific proposition',null,'textarea','Paraphrase the exact policy or factual proposition');
   const grid=make('div','','fields');field(grid,side+'_stance','Stance',stances);field(grid,side+'_act','Speech act',acts);card.append(grid);
   field(card,side+'_context','Conditions, scope, and context',null,'textarea','Include relevant question, qualifications, or “none stated” if checked');
   return card;
 }
 function current(){return order[cursor]}
 function storageKey(){return 'apw-review:'+pool.packet_id+':'+review.reviewer_id}
 function progress(){
   const n=Object.keys(review.labels).length;
   $('progress').value=n;$('progress').max=order.length;
   $('load-status').textContent=n+' / '+order.length+' saved · '+review.reviewer_id+(storageOK?' · local storage':' · export before closing');
   $('export').disabled=false;
 }
 function render(){
   const pair=current();$('sides').replaceChildren(sideCard('earlier',pair.earlier),sideCard('later',pair.later));
   $('topic').textContent=topics[pair.topic]||pair.topic;
   $('pair-meta').textContent=(pair.language==='hy'?'Armenian':'English')+' · Pair '+pair.pair_id;
   const saved=review.labels[pair.pair_id]||{};
   for(const e of $('review-form').elements)if(e.name)e.value=saved[e.name]||'';
   $('position').textContent=(cursor+1)+' / '+order.length+(review.labels[pair.pair_id]?' · saved':' · not reviewed');
   $('previous').disabled=cursor===0;$('next').disabled=cursor===order.length-1;$('clear').disabled=!review.labels[pair.pair_id];
   dirty=false;status('');progress();
 }
 function persist(){try{localStorage.setItem(storageKey(),JSON.stringify(review))}catch{storageOK=false}progress()}
 function seededOrder(id){
   let seed=2166136261;for(const c of id){seed=Math.imul(seed^c.charCodeAt(0),16777619)>>>0}
   const arr=pool.pairs.slice();for(let i=arr.length-1;i>0;i--){seed=(Math.imul(seed,1664525)+1013904223)>>>0;const j=seed%(i+1);[arr[i],arr[j]]=[arr[j],arr[i]]}return arr;
 }
 function start(){
   if(dirty&&!confirm('Discard unsaved edits?'))return;
   const id=$('reviewer').value.trim();if(!id){$('load-status').textContent='Enter a reviewer pseudonym.';return}
   review={schema:pool.schema,packet_id:pool.packet_id,reviewer_id:id,labels:{}};
   try{const raw=localStorage.getItem(storageKey());if(raw){const old=JSON.parse(raw);if(old.packet_id===pool.packet_id&&old.reviewer_id===id&&old.labels&&typeof old.labels==='object')review=old}}catch{storageOK=false}
   order=seededOrder(id);cursor=order.findIndex(p=>!review.labels[p.pair_id]);if(cursor<0)cursor=0;
   $('workspace').hidden=false;$('progress').hidden=false;render();
 }
 function check(r){
   for(const side of ['earlier','later']){
     const v=k=>r[side+'_'+k];
     if(!v('source_status'))return 'Choose '+side+' source status.';
     if(v('source_status')==='verified'){
       for(const key of ['speaker','proposition','context','stance','act'])if(!v(key))return 'Complete '+side+' '+key+'.';
     }
   }
   for(const key of ['same_actor','same_proposition','same_scope','relation','rationale'])if(!r[key])return 'Complete '+key.replaceAll('_',' ')+'.';
   const verified=r.earlier_source_status==='verified'&&r.later_source_status==='verified';
   const gates=[r.same_actor,r.same_proposition,r.same_scope];
   if(!['not_comparable','insufficient_evidence'].includes(r.relation)){
     if(!verified||gates.some(x=>x!=='yes'))return 'Comparable relations require two verified sources and all three yes gates.';
     if(r.earlier_speaker.toLowerCase()!==r.later_speaker.toLowerCase())return 'Use the same canonical speaker name.';
     if(!r.earlier_speech_date||!r.later_speech_date||r.earlier_speech_date>=r.later_speech_date)return 'Enter actual speech dates establishing chronological order.';
     if(r.relation==='incompatible_claims'&&(r.earlier_act!=='factual_claim'||r.later_act!=='factual_claim'))return 'Incompatible factual claims require two factual speech acts.';
     if(r.relation!=='incompatible_claims'&&[r.earlier_stance,r.later_stance].some(s=>['unclear','no_stance'].includes(s)))return 'Position comparison requires two interpretable stances.';
   }
   if(r.relation==='not_comparable'&&(!verified||!gates.includes('no')))return 'Not comparable requires two verified sources and a failed comparability gate.';
   return '';
 }
 function move(delta){if(dirty&&!confirm('Discard unsaved edits?'))return;cursor+=delta;render()}
 for(const [name,label] of [['same_actor','Same verified actor?'],['same_proposition','Same proposition?'],['same_scope','Comparable scope and conditions?']])field($('gates'),name,label,tri);
 fill($('relation'),relations);
 $('start').addEventListener('click',start);
 $('previous').addEventListener('click',()=>move(-1));$('next').addEventListener('click',()=>move(1));
 $('review-form').addEventListener('input',()=>{dirty=true;status('Unsaved edits')});
 $('review-form').addEventListener('submit',e=>{
   e.preventDefault();const row=Object.fromEntries([...new FormData(e.target)].map(([k,v])=>[k,String(v).trim()]));
   const err=check(row);if(err){status(err,true);return}
   review.labels[current().pair_id]=row;dirty=false;persist();
   const next=order.findIndex((p,i)=>i>cursor&&!review.labels[p.pair_id]);const first=order.findIndex(p=>!review.labels[p.pair_id]);
   if(next>=0)cursor=next;else if(first>=0)cursor=first;render();status(first<0?'All pairs saved. Export now.':'Review saved.');
 });
 $('clear').addEventListener('click',()=>{if(confirm('Remove this saved annotation?')){delete review.labels[current().pair_id];persist();render()}});
 $('export').addEventListener('click',()=>{
   if(dirty&&!confirm('Export saved reviews only? Unsaved edits are not included.'))return;
   const url=URL.createObjectURL(new Blob([JSON.stringify(review,null,2)+'\n'],{type:'application/json'}));
   const a=document.createElement('a');a.href=url;a.download='apw-review-'+review.reviewer_id.replace(/[^a-zA-Z0-9_-]/g,'_')+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
 });
 window.addEventListener('beforeunload',event=>{if(dirty){event.preventDefault();event.returnValue=''}});
 const version=new URL(document.currentScript.src).searchParams.get('v')||'dev';
 fetch('data/pair_review_pool.json?v='+encodeURIComponent(version)).then(r=>{if(!r.ok)throw Error('Packet not found');return r.json()}).then(p=>{
   if(p.schema!=='apw-pairs-v1'||!Array.isArray(p.pairs)||!p.pairs.length)throw Error('Invalid review packet');
   pool=p;$('start').disabled=false;$('load-status').textContent=p.pairs.length+' candidate pairs available · no verified classifications yet';
 }).catch(e=>{$('load-status').textContent='Review sample unavailable: '+e.message});
})();
