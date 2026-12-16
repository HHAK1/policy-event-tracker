'use strict';
(function(){
const byId=id=>document.getElementById(id);
function element(tag,value,cls){const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;return e}
function card(r){const a=element('article','','comparison-card');a.append(element('p',r.event_date+' · '+r.kind.replaceAll('_',' ')),element('h3',r.description),element('p',r.actor),element('p','Policy topic: '+r.case_id.replaceAll('_',' ')),element('p','Source publication: '+(r.publication_date||'Unknown')));try{const u=new URL(r.source);if(u.protocol==='https:'){const l=element('a','Read original source');l.href=u.href;l.target='_blank';l.rel='noopener noreferrer';a.append(l)}}catch{}return a}
async function loadComparison(){
const a=byId('compare-a'),b=byId('compare-b'),status=byId('compare-context'),cards=byId('compare-cards');
try{const res=await fetch('data/historical_comparison.json');if(!res.ok)throw Error('HTTP '+res.status);const rows=(await res.json()).sort((x,y)=>x.event_date.localeCompare(y.event_date));if(rows.length<2)throw Error('Insufficient records');
for(const select of [a,b]){select.replaceChildren();for(const r of rows){const o=element('option',r.event_date+' · '+r.description);o.value=r.id;select.append(o)}select.disabled=false}
a.value=rows[0].id;b.value=rows[1].id;
const draw=()=>{const x=rows.find(r=>r.id===a.value),y=rows.find(r=>r.id===b.value);if(!x||!y)return;cards.replaceChildren(card(x),card(y));const days=Math.abs(Date.parse(y.event_date)-Date.parse(x.event_date))/86400000;status.textContent=x.id===y.id?'The same record is selected.':days+' days apart. '+(x.case_id===y.case_id?'Same coded topic; this does not establish a causal or claim–outcome relationship.':'Different coded topics; interpret independently.')};a.onchange=draw;b.onchange=draw;draw()
}catch(e){status.textContent='Historical comparison unavailable.';console.error(e)}}
async function loadProvenance(){const info=byId('stream-info');try{const res=await fetch('data/provenance.json');if(!res.ok)throw Error('HTTP '+res.status);const p=await res.json();info.textContent=p.mode==='matched_database_snapshot'?'Database snapshot: '+p.matched+' curated records matched exactly; '+p.excluded+' other database records excluded. Snapshot is not a live feed.':'Repository snapshot: '+p.research_count+' foreign-policy records. No streaming database supplied for this build.'}catch(e){info.textContent='Snapshot provenance unavailable.';console.error(e)}}
loadComparison();loadProvenance();
})();