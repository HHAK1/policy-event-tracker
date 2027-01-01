(() => {
 const $=id=>document.getElementById(id);if(!$('gc-peer'))return;
 const fmt=n=>Number(n).toFixed(3),metric=(l,v)=>'<div><span>'+l+'</span><strong>'+v+'</strong></div>',names={417:'Kyrgyzstan',398:'Kazakhstan',268:'Georgia'};
 fetch('gsp-peer-data.json').then(r=>{if(!r.ok)throw Error('data unavailable');return r.json()}).then(d=>{
 const support=d.audits.filter(r=>r.scope==='all'&&r.exposure==='treated'&&r.outcome==='peer_adjusted');
 $('gc-support').innerHTML=support.map(r=>{const c=d.coverage.find(x=>x.peer===r.peer&&x.scope===r.scope&&x.sample===r.sample);return '<tr><td>'+names[r.peer]+'</td><td>'+r.sample+'</td><td>'+c.eligible+'</td><td>'+r.n+'</td><td>'+r.clusters+'</td><td>'+(r.reported?'Exploratory':'Withheld')+'</td></tr>'}).join('');
 function render(){
  const peer=Number($('gc-peer').value),sample=$('gc-sample').value,scope=$('gc-scope').value,exposure=$('gc-exp').value,outcome=$('gc-outcome').value;
  const match=r=>r.peer===peer&&r.sample===sample&&r.scope===scope&&r.exposure===exposure&&r.outcome===outcome;
  const a=d.audits.find(match),rows=d.estimates.filter(match),ref=rows.find(r=>r.year===2023);
  $('gc-results').innerHTML=metric('2023 coefficient',ref?fmt(ref.beta):'Withheld')+metric('Mixed-chapter products',a.n)+metric('HS2 clusters',a.clusters);
  $('gc-unit').textContent='Change in log(1 + gross exports in USD thousands) relative to 2019, '+(exposure==='treated'?'positive vs zero statutory margin.':'per percentage point statutory margin.')+' Orange: post-reform. Approx. 95% HS2-clustered intervals; not causal.';
  if(!ref){$('gc-chart').textContent='Insufficient comparable product support. No coefficient reported.';$('gc-table').innerHTML='<tr><td colspan="5">Withheld: below reporting floor.</td></tr>';$('gc-pre').textContent='No pre-period diagnostic on this undersupported cohort.';return;}
  const max=Math.max(...rows.flatMap(r=>[Math.abs(r.lo),Math.abs(r.hi)]),0.01)*1.06,pos=x=>50+50*x/max;
  const plotted=[...rows,{year:2019,beta:0,lo:0,hi:0}].sort((a,b)=>a.year-b.year);
  $('gc-chart').innerHTML='<div class="rf-plot">'+plotted.map(r=>'<div class="rf-line"><span>'+r.year+(r.year===2019?' ref.':'')+'</span><div class="rf-track '+(r.year>=2022?'post':'')+'"><i class="zero" style="left:50%"></i><i class="interval" style="left:'+pos(r.lo)+'%;width:'+(pos(r.hi)-pos(r.lo))+'%"></i><i class="point" style="left:'+pos(r.beta)+'%"></i></div><b>'+fmt(r.beta)+'</b></div>').join('')+'</div><div class="rf-axis"><span>'+fmt(-max)+'</span><span>0</span><span>'+fmt(max)+'</span></div>';
  $('gc-table').innerHTML=rows.map(r=>'<tr><td>'+r.year+'</td><td>'+fmt(r.beta)+'</td><td>['+fmt(r.lo)+', '+fmt(r.hi)+']</td><td>'+r.n+'</td><td>'+r.clusters+'</td></tr>').join('');
  $('gc-pre').textContent='2017/18 joint pre-period diagnostic: '+(a.pre_p===null?'unavailable':'p = '+fmt(a.pre_p))+'. Non-rejection does not establish parallel trends. No 2022 observation in this archived cross-exporter panel.';
 }
 ['gc-peer','gc-sample','gc-scope','gc-exp','gc-outcome'].forEach(id=>$(id).addEventListener('change',render));render();$('gc-status').hidden=true;$('gc-body').hidden=false;
 }).catch(e=>{$('gc-status').textContent='Study unavailable: '+e.message});
})();
