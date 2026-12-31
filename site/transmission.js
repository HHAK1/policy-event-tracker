(()=>{'use strict';const $=id=>document.getElementById(id);if(!$('tx-status'))return;
const labels={demand:'External demand',export_growth:'Armenian gross exports',real_same:'Same-window volume',real_next:'Subsequent volume',jobs_same:'Same-window employees',jobs_next:'Subsequent employees',shipments_same:'Own foreign shipments',shipments_next:'Subsequent own shipments',real_prior:'Prior volume',jobs_prior:'Prior employees'};
const fmt=x=>x==null?'—':Number(x).toFixed(3),err=x=>Number(x).toFixed(2),ci=r=>fmt(r.lo)+' to '+fmt(r.hi);
function cell(tag,v){const e=document.createElement(tag);e.textContent=v;return e}
function row(values){const e=document.createElement('tr');values.forEach(v=>e.append(cell('td',v)));return e}
function fill(id,entries,fn,n){const t=$(id);t.replaceChildren();entries.forEach(r=>t.append(row(fn(r))));if(!entries.length)t.append(row(['Insufficient matched sample',...Array(n-1).fill('—')]))}
function render(d){
 const v=$('tx-version').value,s=$('tx-scheme').value,mo=$('tx-mode').value,m=$('tx-mapping').value,th=Number($('tx-threshold').value);
 const same=r=>r.version===v&&r.scheme===s&&r.mode===mo;
 const mix=$('tx-mix');mix.replaceChildren();const cat={legacy_link:'Historical link',new_destination_existing_product:'New destination for historical product',new_product_in_eligible_markets:'Product absent in baseline eligible markets'};const color={legacy_link:'#2999b5',new_destination_existing_product:'#df9e4b',new_product_in_eligible_markets:'#a78bd4'};
 for(const year of [2017,2019,2021,2023]){const rows=d.composition.filter(r=>r.version===v&&r.scheme===s&&r.year===year);if(!rows.length)continue;const box=document.createElement('div');box.style.margin='9px 0';box.append(cell('div',year+' · $'+(rows[0].total_usd_thousand/1e6).toFixed(2)+'bn'));const bar=document.createElement('div');bar.style.cssText='display:flex;height:12px;border-radius:4px;overflow:hidden';rows.forEach(r=>{const span=document.createElement('span');span.style.cssText='width:'+(100*r.share)+'%;background:'+color[r.category];bar.append(span)});box.append(bar);box.append(cell('small',rows.map(r=>cat[r.category]+' '+(100*r.share).toFixed(1)+'%').join(' · ')));mix.append(box)}

 const le=d.link_estimates.filter(r=>same(r)&&r.outcome==='own_growth');fill('tx-links',le,r=>[{equal:'Equal',capped:'95th-percentile capped',baseline:'Baseline export value'}[r.weight],fmt(r.beta),ci(r),r.n,r.products],5);
 const all=d.industry_estimates.filter(r=>same(r)&&r.mapping===m&&r.threshold===th),a=all.filter(r=>r.sample==='common');
 $('tx-status').textContent=a.length?a[0].n+' matched industry-period observations · '+a[0].divisions+' divisions':'No industry estimates for this setting';
 const chart=$('tx-coefs');chart.replaceChildren();
 const selected=a.filter(r=>r.outcome==='export_growth'||['real_same','real_next','jobs_next'].includes(r.outcome));if(selected.length){const lo=Math.min(-.1,...selected.map(r=>r.lo)),hi=Math.max(.1,...selected.map(r=>r.hi));const pos=x=>100*(x-lo)/(hi-lo);
 for(const r of selected){const box=document.createElement('div');box.style.margin='12px 0';box.append(cell('div',labels[r.predictor]+' → '+labels[r.outcome]+' · '+fmt(r.beta)+' ['+ci(r)+']'));
 const track=document.createElement('div');track.style.cssText='position:relative;height:22px;border-bottom:1px solid #8494a2;background:rgba(127,127,127,.08)';const mark=(a,b,style)=>{const e=document.createElement('span');e.style.cssText='position:absolute;left:'+a+'%;width:'+b+'%;'+style;track.append(e)};mark(pos(0),0,'height:22px;border-left:1px dashed #8494a2');mark(pos(r.lo),pos(r.hi)-pos(r.lo),'top:10px;height:2px;background:#8198ad');mark(pos(r.beta),0,'top:5px;height:12px;border-left:4px solid #2999b5');box.append(track);chart.append(box)}
 }
 fill('tx-producer',all.filter(r=>r.sample==='producer'),r=>[labels[r.predictor]+' → '+labels[r.outcome],fmt(r.beta),ci(r),r.n],4);
 fill('tx-holdout',d.holdout.filter(r=>r.version===v&&r.scheme===s),r=>[labels[r.outcome],r.n,err(r.recent),err(r.recent_demand),err(r.recent_exports),err(r.recent_both)],6);
 $('tx-body').hidden=false;
}
fetch('transmission-data.json').then(r=>{if(!r.ok)throw Error('fetch');return r.json()}).then(d=>{['tx-version','tx-scheme','tx-mode','tx-mapping','tx-threshold'].forEach(id=>$(id).addEventListener('change',()=>render(d)));render(d)}).catch(()=>{$('tx-status').textContent='Data unavailable; download source files below.'});
})();
