(()=>{'use strict';
const $=id=>document.getElementById(id);
const labels={real_next:'Subsequent real volume',jobs_next:'Subsequent employment',real_same:'Same-window real volume',real_prior:'Prior real volume (placebo)',jobs_prior:'Prior employment (placebo)'};
const fmt=x=>Number(x).toFixed(2);
function cell(t,v){const c=document.createElement(t);c.textContent=v;return c}
function row(values){const r=document.createElement('tr');values.forEach(v=>r.append(cell('td',v)));return r}
function render(d){
 const m=$('tr-mapping').value,s=$('tr-scheme').value,t=Number($('tr-threshold').value);
 const a=d.estimates.filter(r=>r.mapping===m&&r.scheme===s&&r.threshold===t);
 const chart=$('tr-chart');chart.replaceChildren();
 $('tr-status').textContent=a.length? a[0].n+' matched observations · '+a[0].divisions+' divisions · exploratory estimates':'Insufficient matched observations for this setting.';
 if(a.length){
 const lo=Math.min(-.1,...a.map(r=>r.lo)),hi=Math.max(.1,...a.map(r=>r.hi));const pos=x=>100*(x-lo)/(hi-lo);
 for(const r of a){const box=document.createElement('div');box.style.margin='12px 0';
 const label=cell('div',labels[r.outcome]+' · '+fmt(r.beta)+' ['+fmt(r.lo)+', '+fmt(r.hi)+']');box.append(label);
 const track=document.createElement('div');track.style.cssText='position:relative;height:22px;margin-top:6px;border-bottom:1px solid #8494a2;background:rgba(127,127,127,.08)';
 const mark=(left,width,style)=>{const e=document.createElement('span');e.style.cssText='position:absolute;left:'+left+'%;width:'+width+'%;'+style;track.append(e)};
 mark(pos(0),0,'height:22px;border-left:1px dashed #8494a2');mark(pos(r.lo),pos(r.hi)-pos(r.lo),'top:10px;height:2px;background:#8198ad');mark(pos(r.beta),0,'top:5px;height:12px;border-left:4px solid #2999b5');box.append(track);chart.append(box)}
 }
 const hold=$('tr-holdout');hold.replaceChildren();d.holdout.filter(r=>r.mapping===m&&r.scheme===s).forEach(r=>hold.append(row([labels[r.outcome],r.n,fmt(r.rmse_baseline),fmt(r.rmse_exposure)])));
 if(!hold.children.length)hold.append(row(['Insufficient sample','—','—','—']));
 $('tr-body').hidden=false;
}
if(!$('tr-status'))return;
fetch('trade-real-data.json').then(r=>{if(!r.ok)throw Error('fetch');return r.json()}).then(d=>{
 const rows=$('tr-rows');d.primary.forEach(r=>rows.append(row([r.division,r.shock_end,fmt(r.exposure),fmt(r.real_next),fmt(r.jobs_next),(100*r.coverage).toFixed(1)+'%'])));
 ['tr-mapping','tr-scheme','tr-threshold'].forEach(id=>$(id).addEventListener('change',()=>render(d)));render(d);
}).catch(()=>{$('tr-status').textContent='Data unavailable. Download the source JSON below.'});
})();
