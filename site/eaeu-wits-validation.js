(()=>{
 const $=id=>document.getElementById(id);if(!$('wv-body'))return;
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const td=s=>'<td>'+esc(s)+'</td>',fmt=v=>Number(v).toFixed(2),metric=(k,v)=>'<div><span>'+esc(k)+'</span><strong>'+esc(v)+'</strong></div>';
 const names={outside_reported_range:'Outside reported range',inside_mixed_range:'Inside mixed range',uniform_match:'Uniform match',incomplete_numeric_coverage:'Incomplete numeric coverage',missing_hs6:'Missing HS6'};
 function csv(s){const out=[];let row=[],v='',q=false;for(let i=0;i<s.length;i++){let c=s[i];if(c==='"'){if(q&&s[i+1]==='"'){v+='"';i++;}else q=!q;}else if(c===','&&!q){row.push(v);v='';}else if(c==='\n'&&!q){row.push(v.replace(/\r$/,''));out.push(row);row=[];v='';}else v+=c;}if(row.length||v){row.push(v.replace(/\r$/,''));out.push(row);}const h=out.shift();return out.map(r=>Object.fromEntries(h.map((k,i)=>[k,r[i]??''])));}
 Promise.all([fetch('eaeu-wits-validation.json').then(r=>{if(!r.ok)throw Error('Missing audit');return r.json()}),fetch('eaeu-wits-freeze-validation.csv').then(r=>{if(!r.ok)throw Error('Missing comparisons');return r.text()})]).then(([d,raw])=>{
 const lines=csv(raw);if(lines.length!==d.freeze_lines)throw Error('Comparison count mismatch');
 $('wv-metrics').innerHTML=metric('Reported HS6-year observations',d.panel_observations.toLocaleString())+metric('Amended rate outside range',d.amended_status.outside_reported_range+'/'+d.freeze_lines)+metric('Uniform planned-rate matches',d.joint_original_uniform);
 $('wv-comparison').innerHTML=Object.entries(names).map(([k,label])=>'<tr>'+[label,d.baseline_status[k]||0,d.planned_status[k]||0,d.amended_status[k]||0].map(td).join('')+'</tr>').join('');
 const range=(x,y)=>x['wits'+y+'_min']!==''&&x['wits'+y+'_max']!==''?x['wits'+y+'_min']+'–'+x['wits'+y+'_max']:'—';
 function render(){const q=$('wv-code').value.trim(),f=$('wv-filter').value,a=lines.filter(x=>x.code.startsWith(q)&&(f==='all'||x.wits2020_amended_status===f));$('wv-count').textContent=a.length+' comparisons';$('wv-lines').innerHTML=a.map(x=>'<tr>'+[x.code,x.baseline_2019,range(x,2019),x.planned_2020,x.amended_2020,range(x,2020),names[x.wits2020_amended_status]].map(td).join('')+'</tr>').join('');}
 $('wv-code').addEventListener('input',render);$('wv-filter').addEventListener('change',render);render();
 $('wv-change').innerHTML=[['All paired HS6',d.hs6_pairs,d.hs6_changes,d.hs6_mean_change_pp],['Freeze-line HS6 groups',d.freeze_hs6_pairs,d.freeze_hs6_changes,d.freeze_hs6_mean_change_pp]].map(([l,n,c,m])=>'<tr>'+[l,n,c.higher||0,c.lower||0,c.unchanged||0,fmt(m)].map(td).join('')+'</tr>').join('');
 $('wv-sources').innerHTML=d.sources.map(r=>'<tr>'+[r.year,r.nomenclature||'—',r.hs6_count??'—',r.complete_numeric??'—'].map(td).join('')+'<td><a href="'+esc(r.url)+'">'+esc(r.status)+'</a></td></tr>').join('');
 $('wv-body').hidden=false;$('wv-status').hidden=true;
 }).catch(e=>{$('wv-status').textContent='Audit unavailable: '+e.message});
})();
