(() => {
 const $=id=>document.getElementById(id);if(!$('rf-outcome'))return;
 const fmt=(n,d=3)=>Number(n).toFixed(d),metric=(l,v)=>'<div><span>'+l+'</span><strong>'+v+'</strong></div>';
 fetch('reform-data.json').then(r=>{if(!r.ok)throw Error('data unavailable');return r.json()}).then(d=>{
 const a=d.audit;$('rf-audit').innerHTML=metric('Harmonized tariff products',a.tariff_products.toLocaleString())+metric('Narrow baseline eligible',a.primary_eligible)+metric('Broader baseline eligible',a.broad_eligible);
 function render(){
  const o=$('rf-outcome').value,s=$('rf-sample').value,e=$('rf-exposure').value,rows=d.estimates.filter(r=>r.outcome===o&&r.sample===s&&r.exposure===e);const ref=rows.find(r=>r.year===2024),p=d.pretrend.find(r=>r.outcome===o&&r.sample===s&&r.exposure===e);
  $('rf-results').innerHTML=metric('2024 coefficient',fmt(ref.beta))+metric('Compared products',ref.n)+metric('HS2 clusters',ref.clusters);
  const max=Math.max(...rows.flatMap(r=>[Math.abs(r.lo),Math.abs(r.hi)]),0.01)*1.06, pos=x=>50+50*x/max;
  const plotted=[...rows,{year:2019,beta:0,lo:0,hi:0}].sort((a,b)=>a.year-b.year);
  $('rf-chart').innerHTML='<div class="rf-plot">'+plotted.map(r=>'<div class="rf-line"><span>'+r.year+(r.year===2019?' ref.':'')+'</span><div class="rf-track '+(r.year>=2022?'post':'')+'"><i class="zero" style="left:50%"></i><i class="interval" style="left:'+pos(r.lo)+'%;width:'+(pos(r.hi)-pos(r.lo))+'%"></i><i class="point" style="left:'+pos(r.beta)+'%"></i></div><b>'+fmt(r.beta)+'</b></div>').join('')+'</div><div class="rf-axis"><span>'+fmt(-max,2)+'</span><span>0</span><span>'+fmt(max,2)+'</span></div>';
  $('rf-unit').textContent=(o==='retention'?'Percentage-point change in relative baseline-link retention':'Change in log1p gross value (USD thousands)')+(e==='margin_pp'?' per one percentage point statutory tariff margin.':' for positive vs zero margin.')+' Green: pre-reform; orange: post-reform. Approximate 95% chapter-clustered intervals, not a causal estimate.';
  $('rf-table').innerHTML=rows.map(r=>'<tr><td>'+r.year+'</td><td>'+fmt(r.beta)+'</td><td>['+fmt(r.lo)+', '+fmt(r.hi)+']</td><td>'+r.n+'</td><td>'+r.clusters+'</td><td>'+fmt(r.p)+'</td></tr>').join('');
  $('rf-pre').textContent='2017/18 joint pre-period diagnostic: p = '+fmt(p.p)+'. Non-rejection is not proof of parallel trends; '+(o==='retention'?'the baseline link universe is retrospective.':'small samples and shared market shocks remain.');
 }
 $('rf-quantity').innerHTML=a.quantity_pairwise.filter(r=>r.sample==='all').map(r=>'<tr><td>'+r.year+'</td><td>'+r.eligible_before_chapter+'</td><td>'+r.n+'</td><td>'+r.clusters+'</td><td>'+(r.reported?'Pre-period sensitivity':'Insufficient support')+'</td></tr>').join('');
 ['rf-outcome','rf-sample','rf-exposure'].forEach(id=>$(id).addEventListener('change',render));render();$('rf-status').hidden=true;$('rf-body').hidden=false;
 }).catch(e=>{$('rf-status').textContent='Study unavailable: '+e.message});
})();
