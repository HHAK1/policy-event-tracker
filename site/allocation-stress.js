(() => {
  const $=id=>document.getElementById(id);
  if(!$('as-year'))return;
  const labels={uniform:'Proportional rationing',gva:'GVA priority',domestic:'Domestic-use priority'};
  const fmt=(n,d=1)=>Number(n).toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:d});
  const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const bar=(label,value,max,unit)=>'<div class="bs-bar"><span>'+esc(label)+'</span><span class="bs-bar-track"><i style="width:'+Math.max(0,Math.min(100,100*value/max))+'%"></i></span><b>'+fmt(value,unit==='%'?2:1)+unit+'</b></div>';
  Promise.all([fetch('allocation-stress-data.json').then(r=>{if(!r.ok)throw Error('scenario data');return r.json()}),fetch('business-panel-data.json').then(r=>{if(!r.ok)throw Error('Armstat data');return r.json()})]).then(([d,sbs])=>{
    const name=k=>k==='all'?'All imported intermediates':d.names[Number(k.slice(1))-1];
    function products(){
      const y=d.years[$('as-year').value], old=$('as-product').value;
      $('as-product').replaceChildren(...Object.keys(y.scenarios).map(k=>new Option(name(k),k)));
      $('as-product').value=Object.hasOwn(y.scenarios,old)?old:'all';
      render();
    }
    function render(){
      const y=d.years[$('as-year').value], k=$('as-product').value, h=$('as-cut').value;
      const s=y.scenarios[k][h], rule=$('as-rule').value;
      $('as-bars').innerHTML=Object.keys(labels).map(r=>'<h4>'+labels[r]+'</h4><div class="bs-bars">'+[['GVA','gva'],['Domestic final uses','domestic'],['Exports','exports']].map(([l,m])=>bar(l,s[r][m],100,'%')).join('')+'</div>').join('');
      const p=s.gva.gva, q=s.gva.null_gva;
      $('as-null').textContent='GVA-maximizing retention: '+fmt(p,3)+'% with modeled domestic network; '+fmt(q,3)+'% under margin-preserving null (difference '+fmt(p-q,3)+' percentage points). Optimized GVA shortfall: US$'+fmt(y.baseline.gva*(1-p/100))+'m.';
      const rank=Object.entries(y.scenarios).filter(([a])=>a!=='all').map(([a,b])=>[name(a),100-b[h].gva.gva]).sort((a,b)=>b[1]-a[1]).slice(0,5);
      const max=Math.max(0.001,...rank.map(a=>a[1]));
      $('as-rank').innerHTML='<div class="bs-bars">'+rank.map(([a,b])=>bar(a,b,max,'%')).join('')+'</div>';
      const sectors=s[rule].top_sectors, scale=Math.max(0.001,...sectors.map(a=>a[1]));
      $('as-sectors').innerHTML='<div class="bs-bars">'+sectors.map(([i,v])=>bar(d.names[i],v,scale,'m')).join('')+'</div><p class="sd-subtle">USD million at modeled basic prices; bars scaled to the largest shown sector.</p>';
    }
    $('as-observed').innerHTML=sbs.editions.filter(e=>e.id!=='2023-original').map(e=>e.rows.filter(x=>['B','C'].includes(x.code)).map(x=>'<tr><td>'+(x.code==='B'?'Mining':'Manufacturing')+' · '+e.year+'</td><td>'+fmt(x.persons,0)+'</td><td>'+fmt(100*x.tangible_mamd/x.va_mamd,2)+'%</td></tr>').join('')).join('');
    $('as-year').addEventListener('change',products);['as-product','as-cut','as-rule'].forEach(id=>$(id).addEventListener('change',render));
    products();$('as-status').textContent='Modeled constraints · four historical matrix years · no estimated employment effects';$('as-body').hidden=false;
  }).catch(e=>{$('as-status').textContent='Unable to load allocation scenarios: '+e.message;});
})();
