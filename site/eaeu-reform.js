(() => {
 const $=id=>document.getElementById(id);if(!$('ea-outcome'))return;
 const fmt=(n,d=2)=>Number(n).toFixed(d),metric=(l,v)=>'<div><span>'+l+'</span><strong>'+v+'</strong></div>';
 fetch('eaeu-data.json').then(r=>{if(!r.ok)throw Error('data unavailable');return r.json()}).then(d=>{
 const a=d.audit;$('ea-audit').innerHTML=metric('Manufacturing class codes',a.all_classes)+metric('Baseline exposure observed',a.baseline_eligible)+metric('Balanced classes',a.balanced);
 function render(){
  const o=$('ea-outcome').value,m=$('ea-model').value,rows=d.estimates.filter(r=>r.outcome===o&&r.model===m),ref=rows.find(r=>r.year===2019),early=rows.find(r=>r.year===2014);
  $('ea-results').innerHTML=metric('2014 slope',fmt(early.beta))+metric('2019 slope',fmt(ref.beta))+metric('Classes / divisions',ref.n+' / '+ref.clusters);
  const max=Math.max(...rows.flatMap(r=>[Math.abs(r.lo),Math.abs(r.hi)]),0.01)*1.06,pos=x=>50+50*x/max;
  const plotted=[...rows,{year:2012,beta:0,lo:0,hi:0}].sort((a,b)=>a.year-b.year);
  $('ea-chart').innerHTML='<div class="rf-plot">'+plotted.map(r=>'<div class="rf-line"><span>'+r.year+(r.year===2012?' ref.':'')+'</span><div class="rf-track '+(r.year>=2015?'post':'')+'"><i class="zero" style="left:50%"></i><i class="interval" style="left:'+pos(r.lo)+'%;width:'+(pos(r.hi)-pos(r.lo))+'%"></i><i class="point" style="left:'+pos(r.beta)+'%"></i></div><b>'+fmt(r.beta)+'</b></div>').join('')+'</div><div class="rf-axis"><span>'+fmt(-max,1)+'</span><span>0</span><span>'+fmt(max,1)+'</span></div>';
  $('ea-table').innerHTML=rows.map(r=>'<tr><td>'+r.year+'</td><td>'+fmt(r.beta)+'</td><td>['+fmt(r.lo)+', '+fmt(r.hi)+']</td><td>'+r.n+'</td><td>'+r.clusters+'</td></tr>').join('');
  const l=d.leave_one_division_out.filter(r=>r.outcome===o).map(r=>r.beta);$('ea-loo').textContent='Primary pooled 2019 leave-one-division-out slope range: '+fmt(Math.min(...l))+' to '+fmt(Math.max(...l))+'. Earlier differences may reflect pre-existing dynamics; these are not causal estimates.';
 }
 const pct=x=>fmt(100*Math.expm1(x/100),1)+'%';
 $('ea-profiles').innerHTML=d.profiles.map(r=>'<tr><td>'+r.nace+'</td><td>'+fmt(r.ratio*100,1)+'%</td><td>'+pct(r.output)+'</td><td>'+pct(r.jobs)+'</td><td>'+r.employees.toLocaleString()+'</td></tr>').join('');
 ['ea-outcome','ea-model'].forEach(id=>$(id).addEventListener('change',render));render();$('ea-status').hidden=true;$('ea-body').hidden=false;
 }).catch(e=>{$('ea-status').textContent='Study unavailable: '+e.message});
})();
