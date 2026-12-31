(function(){
'use strict';
const Z=2.241402727604947+0.8416212335729143; // Bonferroni, two-sided family alpha .05; 80% power normal approx
function evaluate(a){
 const {n,loss,sd,limit,grant,fac,admin}=a;
 if(![n,loss,sd,limit,grant,fac,admin].every(Number.isFinite)||!Number.isInteger(n)||n<10||n>100000||loss<0||loss>80||sd<=0||sd>100000||limit<=0||limit>100000||[grant,fac,admin].some(v=>v<0||v>100000))throw Error('Use valid numbers within the indicated ranges.');
 const retained=Math.floor(n*(1-loss/100)+1e-9);if(retained<2)throw Error('At least two retained firms per arm are required.');
 const mde=Z*sd*Math.sqrt(2/retained);
 const arms=[grant,fac].map(c=>{const budget=n*c+admin,jobYears=budget/limit,threshold=jobYears/n;return {budget,jobYears,threshold,above:threshold+mde}});
 return {retained,total:n*3,mde,arms};
}
if(typeof module!=='undefined'&&module.exports){module.exports={evaluate,Z};return}
const $=id=>document.getElementById(id);
if(!$('pe-sector'))return;
const keys=['n','loss','sd','limit','grant','fac','admin'],fmt=(n,d=2)=>Number(n).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const cash=n=>fmt(n)+'m AMD';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const metric=(label,value)=>'<div><span>'+esc(label)+'</span><strong>'+esc(value)+'</strong></div>';
fetch('business-panel-data.json').then(r=>{if(!r.ok)throw Error('sector data unavailable');return r.json()}).then(data=>{
 const edition=data.editions.find(e=>e.id==='2025'),rows=edition.rows;
 $('pe-sector').replaceChildren(...rows.map(r=>new Option(r.name,r.code)));$('pe-sector').value='C';
 const inputs=()=>Object.fromEntries(keys.map(k=>[k,$('pe-'+k).value.trim()===''?NaN:Number($('pe-'+k).value)]));
 const sector=()=>rows.find(r=>r.code===$('pe-sector').value);
 const labour=r=>r.fte>0&&r.labour_cost_thousand!=null?r.labour_cost_thousand/1000/r.fte:null;
 const ratio=(n,d)=>d>0?fmt(100*n/d,1)+'%':'Not comparable';
 function render(){
  const r=sector();$('pe-sector-metrics').innerHTML=metric('Reported entities',fmt(r.entities,0))+metric('Full-time equivalents',fmt(r.fte,0))+metric('Annual labour cost/FTE',labour(r)==null?'Not reported':cash(labour(r)));
  try{const a=inputs(),v=evaluate(a);$('pe-error').hidden=true;$('pe-results').hidden=false;
   $('pe-sector-warning').textContent='Proposed sample: '+fmt(v.total,0)+' firms ('+ratio(v.total,r.entities)+' of reported entities). '+(v.total>r.entities?'Exceeds the entire reported sector population; revise sample or scope.':'Actual eligible population must be verified.');
   $('pe-design-metrics').innerHTML=metric('Assigned firms',fmt(v.total,0))+metric('Retained per arm (assumed)',fmt(v.retained,0))+metric('MDE: FTE-years per firm',fmt(v.mde,2));
   const metrics=[['Incremental budget',x=>cash(x.budget)],['Incremental FTE job-years required',x=>fmt(x.jobYears)],['Required ITT effect per assigned firm',x=>fmt(x.threshold)],['Approx. true effect for 80% power above threshold',x=>fmt(x.above)],['Budget / sector tangible investment (scale only)',x=>ratio(x.budget,r.tangible_mamd)]];
   $('pe-comparison').innerHTML=metrics.map(([l,f])=>'<tr><td>'+l+'</td>'+v.arms.map(x=>'<td>'+esc(f(x))+'</td>').join('')+'</tr>').join('');
   const values=[['Grant threshold',v.arms[0].threshold],['Facilitation threshold',v.arms[1].threshold],['MDE vs zero',v.mde]],max=Math.max(...values.map(x=>x[1]),0.001);
   $('pe-chart').innerHTML=values.map(([l,x],i)=>'<div class="pe-bar '+(i===2?'mde':'')+'"><span>'+l+'</span><span class="pd-track"><i style="width:'+100*x/max+'%"></i></span><b>'+fmt(x)+'</b></div>').join('');
   $('pe-verdict').textContent=(v.total>r.entities?'Sample is too large for reported sector. ':'')+(v.arms.some(x=>x.threshold<v.mde)?'At least one economically relevant threshold is below this design’s statistical resolution versus zero. Estimate residual variance from payroll data and consider a larger sample or repeated measurements.':'Both cost thresholds exceed the approximate resolution versus zero; this does not establish power to reject the economic threshold itself.')+' Do not scale based on this calculator alone.';
  }catch(e){$('pe-error').textContent=e.message;$('pe-error').hidden=false;$('pe-results').hidden=true;$('pe-sector-warning').textContent='Correct the pilot inputs.';}
 }
 function brief(){const a=inputs(),v=evaluate(a),r=sector();return ['ARMENIA POLICY WATCH | ILLUSTRATIVE PILOT DESIGN','Sector: '+r.name+'; Armstat 2025 SBS; entities '+r.entities+'; FTE '+r.fte,'Assumptions: '+JSON.stringify(a),'Assigned total '+v.total+'; retained per arm '+v.retained+'; approximate MDE '+fmt(v.mde),'Grant: '+JSON.stringify(v.arms[0]),'Facilitation: '+JSON.stringify(v.arms[1]),'Primary outcome: 12-month FTE job-years per assigned firm; ITT vs usual support, two comparisons Bonferroni-adjusted; 80% normal power.','Evaluate lower simultaneous confidence bound vs economic threshold; no estimated Armenian effects. Verify residual SD, attrition, eligible firms, spillovers, actual incremental costs and fiscal authority.','Notes: '+$('pe-notes').value,'Sources: https://doi.org/10.1257/aer.20160034 ; https://doi.org/10.1257/aer.20151404 ; https://doi.org/10.1016/j.jdeveco.2012.01.002','https://hhak1.github.io/policy-event-tracker/policy-evaluation.html'].join('\n')}
 keys.forEach(k=>$('pe-'+k).addEventListener('input',render));$('pe-sector').addEventListener('change',render);
 $('pe-download').addEventListener('click',()=>{try{const url=URL.createObjectURL(new Blob([brief()],{type:'text/plain;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download='armenia-policy-evaluation-brief.txt';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000)}catch(e){$('pe-error').textContent=e.message;$('pe-error').hidden=false}});
 $('pe-print').addEventListener('click',()=>window.print());render();$('pe-status').hidden=true;$('pe-content').hidden=false;
}).catch(e=>{$('pe-status').textContent='Unable to load evaluation workspace: '+e.message});
})();
