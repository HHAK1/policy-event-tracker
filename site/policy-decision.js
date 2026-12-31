(() => {
 'use strict';
 const $=id=>document.getElementById(id);
 if(!$('pd-input'))return;
 const ids=['pd-gva','pd-dom','pd-exp'],labels=['Gross value added','Domestic final uses','Exports'];
 const fmt=(n,d=2)=>Number(n).toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:d});
 const money=n=>n>0&&n<0.01?'US$ <0.01m':'US$ '+fmt(n)+'m';
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function getTarget(){return ids.map(id=>Number($(id).value))}
 function key(a){return a.join('/')}
 function addOptions(el,list,val){el.replaceChildren(...list.map(([v,t])=>new Option(t,v)));el.value=val}
 fetch('policy-decision-data.json').then(r=>{if(!r.ok)throw Error('scenario file');return r.json()}).then(data=>{
   addOptions($('pd-input'),Object.keys(data.cases).map(k=>[k,data.cases[k].name]),'all');
   ids.forEach(id=>addOptions($(id),data.levels.map(x=>[x,x+'%']),'90'));
   const state=()=>{const c=data.cases[$('pd-input').value],cut=$('pd-cut').value,floors=getTarget(),s=c.scenarios[cut],r=s.grid[key(floors)];return {c,cut,floors,s,r}};
   const candidateText=r=>r[2].length?r[2].map(([i,v])=>data.names[i]+': '+money(v)).join('; '):'None above numerical reporting tolerance';
   function render(){
    const {c,cut,floors,s,r}=state(),[rec,ach,top]=r;
    const needs=rec>0.0001,share=s.lost_input_musd?100*rec/s.lost_input_musd:0;
    $('pd-verdict').textContent=needs?'Additional access required':'Targets feasible within caps';
    $('pd-label').textContent=needs?'Modeled shortfall':'Modeled feasible';$('pd-label').classList.toggle('need',needs);
    $('pd-recovery').textContent=money(rec);
    $('pd-recovery-detail').textContent='Of '+money(s.lost_input_musd)+' in assumed unavailable imported intermediate access, at baseline monetary values.';
    $('pd-meter-fill').style.width=Math.min(100,Math.max(0,share))+'%';
    $('pd-restored-share').textContent=fmt(share,1)+'% of imposed shortage restored';$('pd-remaining').textContent=money(Math.max(0,s.lost_input_musd-rec))+' still unavailable';
    $('pd-achieved').innerHTML=labels.map((l,i)=>'<div class="pd-row"><span>'+l+'</span><span class="pd-track" aria-hidden="true"><i style="width:'+Math.min(100,Math.max(0,ach[i]))+'%"></i><em style="left:calc('+floors[i]+'% - 2px)"></em></span><b>'+fmt(ach[i],1)+'% / '+floors[i]+'%</b></div>').join('')+'<p class="pd-hint">Shown as achieved / target. Dark marker = floor.</p>';
    $('pd-candidates').innerHTML=top.length?top.map(([i,v])=>'<div class="pd-candidate"><span>'+esc(data.names[i])+'</span><b>'+esc(money(v))+'</b></div>').join('')+'<p class="pd-hint">Up to five largest categories in one solution; amounts may not sum to the total.</p>':'<p class="pd-hint">No material restoration identified at this grid point.</p>';
    $('pd-sensitivity').innerHTML=data.cuts.map(h=>'<div class="'+(String(h)===cut?'active':'')+'"><span>'+h+'% availability reduction</span><strong>'+esc(money(c.scenarios[h].grid[key(floors)][0]))+'</strong><span>minimum recovery</span></div>').join('');
    $('pd-tradeoff').innerHTML=labels.map((l,i)=>{const prev=data.levels.indexOf(floors[i])-1;if(prev<0)return '<div class="pd-candidate"><span>'+l+'</span><b>Lowest available floor</b></div>';const a=floors.slice();a[i]=data.levels[prev];return '<div class="pd-candidate"><span>'+l+': '+floors[i]+'% → '+a[i]+'%</span><b>'+esc(money(Math.max(0,rec-s.grid[key(a)][0])))+' less</b></div>'}).join('');
    document.querySelectorAll('[data-floors]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.floors===key(floors))));
   }
   function brief(){
    const {c,cut,floors,s,r}=state(),checks=[...document.querySelectorAll('.pd-check')].map(e=>(e.checked?'[x] ':'[ ] ')+e.parentElement.textContent.trim());
    return ['ARMENIA POLICY WATCH | ECONOMIC DECISION SCREEN','2025 modeled ADB matrix; not a current disruption forecast','Scenario: '+c.name+'; '+cut+'% assumed reduction','Targets: '+labels.map((l,i)=>l+' '+floors[i]+'%').join('; '),'Minimum modeled restored access: '+money(r[0]),'Assumed unavailable access: '+money(s.lost_input_musd),'One feasible allocation: '+labels.map((l,i)=>l+' '+fmt(r[1][i],2)+'%').join('; '),'Illustrative largest recovery categories: '+candidateText(r),'Stress sensitivity: '+data.cuts.map(h=>h+'%: '+money(c.scenarios[h].grid[key(floors)][0])).join('; '),'','IMPLEMENTATION VERIFICATION',...checks,'','Analyst notes: '+$('pd-notes').value,'','LIMITATIONS: static fixed coefficients, no price, substitution, employment, fiscal cost or causal policy effect. Restored access at baseline USD value is not a budget or procurement instruction. Multiple allocations may be optimal.','Evidence: Pichler & Farmer (2022), https://doi.org/10.1080/09535314.2021.1926934; Barrot & Sauvagnat (2016), https://doi.org/10.1093/qje/qjw018; Juhasz, Lane & Rodrik (2024), https://doi.org/10.1146/annurev-economics-081023-024638','Armenia-specific counterpoint: IMF staff report 25/152 (2025), section 22, favors horizontal reforms and cautions on costly targeted incentives. Compare no action and horizontal reform before targeted support.','Full evidence map: https://hhak1.github.io/policy-event-tracker/policy-decision.html#policy-evidence','Source: https://kidb.adb.org/download/mrio-file/185','Workbook SHA256: '+data.source_sha256,'Scenario data: https://hhak1.github.io/policy-event-tracker/policy-decision-scenarios.csv'].join('\n');
   }
   [...ids,'pd-input','pd-cut'].forEach(id=>$(id).addEventListener('change',render));
   document.querySelectorAll('[data-floors]').forEach(b=>b.addEventListener('click',()=>{b.dataset.floors.split('/').forEach((v,i)=>$(ids[i]).value=v);render()}));
   $('pd-download').addEventListener('click',()=>{const url=URL.createObjectURL(new Blob([brief()],{type:'text/plain;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='armenia-policy-decision-brief.txt';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000)});
   $('pd-print').addEventListener('click',()=>window.print());
   render();$('pd-status').hidden=true;$('pd-content').hidden=false;
 }).catch(e=>{$('pd-status').textContent='Decision scenarios could not be loaded: '+e.message;});
})();
