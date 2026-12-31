(()=>{'use strict';
const $=id=>document.getElementById(id);
if(!$('fd-status'))return;
const labels={real_next:'Subsequent real volume',jobs_next:'Subsequent employment',real_same:'Same-window real volume',real_prior:'Prior real volume (placebo)',jobs_prior:'Prior employment (placebo)'};
const fmt=x=>Number(x).toFixed(2),pct=x=>(100*x).toFixed(1)+'%';
const cell=(tag,v)=>{const e=document.createElement(tag);e.textContent=v;return e};
function row(vs){const e=document.createElement('tr');vs.forEach(v=>e.append(cell('td',v)));return e}
function bar(box,label,x){const block=cell('div',label);block.style.margin='7px 0';const track=document.createElement('div');track.style.cssText='height:7px;background:rgba(127,127,127,.15);border-radius:3px;overflow:hidden';const b=document.createElement('div');b.style.cssText='height:7px;width:'+Math.min(100,100*x)+'%;background:#2999b5';track.append(b);block.append(track);box.append(block)}
function render(d){
 const m=$('fd-mapping').value,s=$('fd-scheme').value,mode=$('fd-mode').value,th=Number($('fd-threshold').value),match=r=>r.mapping===m&&r.scheme===s;
 const coverage=$('fd-coverage');coverage.replaceChildren();
 d.audit.filter(r=>match(r)&&r.mode===mode).forEach(r=>{bar(coverage,(r.shock_end-2)+'–'+r.shock_end+' · full '+pct(r.coverage),r.coverage);if(r.old_coverage!==undefined)bar(coverage,'Previous selected-market archive · '+pct(r.old_coverage),r.old_coverage)});
 const est=d.estimates.filter(r=>match(r)&&r.mode===mode&&r.threshold===th&&!r.adjusted);
 $('fd-status').textContent=est.length?est[0].n+' matched observations · '+est[0].divisions+' divisions · exploratory estimates':'Insufficient matched observations at this coverage.';
 const chart=$('fd-coefs');chart.replaceChildren();
 if(est.length){const lo=Math.min(-.1,...est.map(r=>r.lo)),hi=Math.max(.1,...est.map(r=>r.hi));const pos=x=>100*(x-lo)/(hi-lo);
 for(const r of est){const c=document.createElement('div');c.style.margin='12px 0';c.append(cell('div',labels[r.outcome]+' · '+fmt(r.beta)+' ['+fmt(r.lo)+', '+fmt(r.hi)+']'));
 const t=document.createElement('div');t.style.cssText='position:relative;height:22px;border-bottom:1px solid #8494a2;background:rgba(127,127,127,.08)';const mark=(a,b,style)=>{const e=document.createElement('span');e.style.cssText='position:absolute;left:'+a+'%;width:'+b+'%;'+style;t.append(e)};
 mark(pos(0),0,'height:22px;border-left:1px dashed #8494a2');mark(pos(r.lo),pos(r.hi)-pos(r.lo),'top:10px;height:2px;background:#8198ad');mark(pos(r.beta),0,'top:5px;height:12px;border-left:4px solid #2999b5');c.append(t);chart.append(c)}
 }
 const tbl=$('fd-holdout');tbl.replaceChildren();d.holdout.filter(r=>match(r)&&r.mode===mode).forEach(r=>tbl.append(row([labels[r.outcome],r.n,fmt(r.rmse_mean),fmt(r.rmse_exposure),fmt(r.rmse_recent),fmt(r.rmse_recent_exposure)])));
 if(!tbl.children.length)tbl.append(row(['Insufficient sample','—','—','—','—','—']));
 const cmp=$('fd-comparison');cmp.replaceChildren();d.comparison.filter(match).forEach(r=>cmp.append(row([labels[r.outcome],r.version,fmt(r.beta),fmt(r.lo)+' to '+fmt(r.hi),r.n])));
 if(!cmp.children.length)cmp.append(row(['Insufficient sample','—','—','—','—']));
 $('fd-body').hidden=false;
}
fetch('full-demand-data.json').then(r=>{if(!r.ok)throw Error('fetch');return r.json()}).then(d=>{const k=$('fd-kpis');for(const [label,v] of [['Global records scanned',d.scans.reduce((a,r)=>a+r.full_rows,0).toLocaleString('en-US')],['Frozen market pairs',d.scans[0].fixed_pairs.toLocaleString('en-US')],['Verified annual files',String(d.scans.length)]]){const e=document.createElement('div');e.append(cell('span',label),cell('strong',v));k.append(e)}
 ['fd-mapping','fd-scheme','fd-mode','fd-threshold'].forEach(id=>$(id).addEventListener('change',()=>render(d)));render(d);
}).catch(()=>{$('fd-status').textContent='Data unavailable. Download the source JSON below.'});
})();
