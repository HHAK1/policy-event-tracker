(()=>{
 const $=id=>document.getElementById(id);if(!$('am-cont'))return;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const td=s=>'<td>'+esc(s)+'</td>',fmt=v=>Number(v).toFixed(2),metric=(l,v)=>'<div><span>'+esc(l)+'</span><strong>'+esc(v)+'</strong></div>';
 const names={'02':'Meat','07':'Vegetables','10':'Cereals','15':'Fats & oils','19':'Cereal preparations','21':'Misc. edible preparations','39':'Plastics','44':'Wood','48':'Paper','51':'Wool','52':'Cotton','54':'Synthetic filaments','70':'Glass','71':'Precious stones/metals','76':'Aluminium','84':'Machinery','85':'Electrical equipment'};
 const link=(url,txt)=>url&&/^https:\/\//.test(url)?'<a href="'+esc(url)+'">'+esc(txt)+'</a>':esc(txt);
 fetch('eaeu-amendment-continuation.json').then(r=>{if(!r.ok)throw Error('timing audit unavailable');return r.json()}).then(d=>{
 if(d.events.length!==d.event_count)throw Error('event count mismatch');
 $('am-freeze-metrics').innerHTML=metric('Planned increases cancelled',d.cancelled_increases+' / '+d.numeric_sample)+metric('Planned mean change (pp)',fmt(d.mean_original_change_pp))+metric('Amended vs original 2019 (pp)',fmt(d.mean_amended_vs_original_2019_pp));
 $('am-freeze-chapters').innerHTML=d.chapters.map(r=>'<tr>'+[r.hs2+' · '+(names[r.hs2]||''),r.comparable,r.cancelled_increases,fmt(r.mean_revision_pp)].map(td).join('')+'</tr>').join('');
 $('am-rate-examples').innerHTML=d.examples.map(r=>'<tr>'+td(r.product+' · '+r.code)+td(r.from_date+' – '+r.to_date)+td(r.rate_pct+'%')+'<td>'+link(r.source,r.decision)+' · '+esc(r.basis)+'</td></tr>').join('');
 function render(){let q=$('am-event-filter').value,events=d.events.filter(r=>q==='all'||r.body===q||(q==='retro'&&r.timing_status==='retroactive')||(q==='conflict'&&r.timing_status==='conflicting dates'));$('am-event-count').textContent=events.length+' instruments';$('am-event-table').innerHTML=events.map(r=>'<tr><td>'+link(r.source_url,r.body+' '+r.number)+(r.official_url?' · '+link(r.official_url,'Official portal'):'')+'</td>'+[r.adopted,r.published,r.entry,r.application,r.timing_status+' · '+r.date_note].map(td).join('')+'</tr>').join('');}
 $('am-event-filter').addEventListener('change',render);render();$('am-cont-body').hidden=false;$('am-cont-status').hidden=true;
 }).catch(e=>{$('am-cont-status').textContent='Timing audit unavailable: '+e.message});
})();
