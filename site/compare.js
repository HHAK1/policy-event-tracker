'use strict';
(function(){
const byId=id=>document.getElementById(id);
function element(tag,value,cls){const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;return e}
let translations;
function card(r){const a=element('article','','comparison-card');a.append(element('p',r.event_date+' · '+title(r.kind)),element('h3',localizedDescription(r,translations)),element('p',localizedActor(r,translations)),element('p',tr('Policy topic: ')+title(r.case_id)),element('p',tr('Source publication: ')+(r.publication_date||tr('Unknown'))));try{const u=new URL(r.source);if(u.protocol==='https:'){const l=element('a',tr('Read original source'));l.href=u.href;l.target='_blank';l.rel='noopener noreferrer';a.append(l)}}catch{}return a}
async function loadComparison(){
const a=byId('compare-a'),b=byId('compare-b'),status=byId('compare-context'),cards=byId('compare-cards');
try{translations=await translationsReady;const res=await fetch(dataURL('historical_comparison.json'));if(!res.ok)throw Error('HTTP '+res.status);const rows=(await res.json()).sort((x,y)=>x.event_date.localeCompare(y.event_date));if(rows.length<2)throw Error('Insufficient records');
for(const select of [a,b]){select.replaceChildren();for(const r of rows){const o=element('option',r.event_date+' · '+localizedDescription(r,translations));o.value=r.id;select.append(o)}select.disabled=false}
a.value=rows[0].id;b.value=rows[1].id;
const draw=()=>{const x=rows.find(r=>r.id===a.value),y=rows.find(r=>r.id===b.value);if(!x||!y)return;cards.replaceChildren(card(x),card(y));const days=Math.abs(Date.parse(y.event_date)-Date.parse(x.event_date))/86400000;status.textContent=x.id===y.id?tr('The same record is selected.'):days+tr(' days apart. ')+(x.case_id===y.case_id?tr('Same coded topic; this does not establish a causal or claim–outcome relationship.'):tr('Different coded topics; interpret independently.'))};a.onchange=draw;b.onchange=draw;draw()
}catch(e){status.textContent=tr('Historical comparison unavailable.');console.error(e)}}
async function loadProvenance(){const info=byId('stream-info');try{const res=await fetch(dataURL('provenance.json'));if(!res.ok)throw Error('HTTP '+res.status);const p=await res.json();byId('build-info').textContent=tr('Website build: ')+(p.built_at||'—')+(p.commit?' · '+p.commit.slice(0,8):'');info.textContent=p.mode==='matched_database_snapshot'?tr('Database snapshot: ')+p.matched+tr(' curated records matched exactly; ')+p.excluded+tr(' other database records excluded. Snapshot is not a live feed.'):tr('Repository snapshot: ')+p.research_count+tr(' foreign-policy records. No streaming database supplied for this build.')}catch(e){info.textContent=tr('Snapshot provenance unavailable.');console.error(e)}}
loadComparison();loadProvenance();
})();