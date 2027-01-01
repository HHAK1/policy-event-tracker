(() => {
 'use strict';
 const pages = [
 ['Overview','Political observatory, time window and national indicators','index.html','Explore','Գլխավոր'],
 ['Economy desk','Regional maps, industry indicators, empirical benchmarks','economy-desk.html','Explore','Տնտեսություն'],
 ['Policy decision desk','Compare policy targets, input-access trade-offs and decision briefs','policy-decision.html','Explore','Քաղաքականության որոշումներ'],
 ['Policy evaluation lab','Compare pilot costs, required additional jobs and statistical power','policy-evaluation.html','Explore','Քաղաքականության գնահատում'],
 ['Historical reform lab','Real reform outcomes, counterfactual tests and limitations','reform-lab.html','Research','Պատմական բարեփոխումներ'],
 ['Evidence catalogue','Datasets, sources, research status, limitations and downloads','catalogue.html','Evidence','Տվյալների գրացուցակ'],
 ['Sector intelligence','Industry employment, exports, domestic value retention and modeled supplier contributions','sector-desk.html','Explore','Ոլորտային վերլուծություն'],
 ['Capital & labour','2023–2025 business jobs, wages and investment; 2012–2025 national accounts real economy','business-structure.html','Explore','Կապիտալ և աշխատանք'],
 ['Regional allocation','Marz profiles, investment and illustrative allocation','regional-allocation.html','Explore','Մարզեր'],
 ['Publications','Evidence cases and working papers','publications.html','Research','Հրապարակումներ'],
 ['Productive autonomy','Employment validation, observed procurement, causal status','productive-autonomy.html','Research','Արտադրողական ինքնավարություն'],
 ['Literature & methods','Theoretical arguments, source library and identification','productive-autonomy-literature.html','Research','Գրականություն և մեթոդներ'],
 ['Dependent growth','Working paper on strategic autonomy','dependent-growth.html','Research','Կախյալ աճ'],
 ['Fiscal research','Budget and fiscal evidence','fiscal-research.html','Research','Ֆիսկալ հետազոտություն'],
 ['Evidence observatory','Statements, documents and outcomes','observatory.html','Evidence','Փաստերի դիտարկում'],
 ['Corpus atlas','Political co-mentions and topics','atlas.html','Evidence','Տվյալների ատլաս'],
 ['Source archive','Source articles and statements','archive.html','Evidence','Աղբյուրներ'],
 ['Power and elections','National Assembly and election results','index.html#elections','Politics','Ընտրություններ'],
 ['Political connections','Political co-mention network','index.html#network','Politics','Կապեր'],
 ['UN votes','International voting relationships','index.html#un-votes','Politics','ՄԱԿ-ի քվեներ'],
 ['Geopolitics','International relationships','index.html#geopolitics','Politics','Աշխարհաքաղաքականություն'],
 ['Autonomy lab','Trade exposure and strategic autonomy','index.html#autonomy','Research','Ինքնավարություն'],
 ['Trade dependence','Sector and partner trade analysis','index.html#sector-trade','Explore','Առևտրային կախվածություն'],
 ['Political economy','Institutional and economic indicators','index.html#political-economy','Research','Քաղաքական տնտեսագիտություն'],
 ['Mechanism lab','Model mechanisms','index.html#forecast','Research','Մեխանիզմներ'],
 ['Regime lab','Structural change and regimes','index.html#regimes','Research','Փոփոխություններ'],
 ['Graph lab','Graph analytics','index.html#graph-research','Research','Գրաֆներ'],
 ['Positions','Political positions and statements','index.html#positions','Politics','Դիրքորոշումներ'],
 ['Accountability','Evidence portfolio and outcomes','index.html#outcomes','Evidence','Հաշվետվողականություն'],
 ['Economy & society','Macro indicators and budget','index.html#economy','Explore','Տնտեսություն և հասարակություն'],
 ['Security & diplomacy','Security and international diplomacy','index.html#security','Politics','Անվտանգություն'],
 ['Regional indicators','Regional social and economic indicators','index.html#regions','Explore','Մարզային տվյալներ'],
 ['Research agenda','Model benchmarks and research progress','index.html#research','Research','Հետազոտություն'],
 ['Armenian discourse','Armenian political discourse research','armenian-research.html','Evidence','Հայերեն խոսույթ'],
 ['Political profiles','Actor profiles, documented claims and statements','accountability.html','Politics','Քաղաքական գործիչներ'],
 ['Discourse lab','Coverage, contextual evidence, model benchmark','discourse.html','Evidence','Խոսույթի հետազոտություն'],
 ['Validation lab','Position ledger, claim review and model contrast','validation.html','Evidence','Վավերացում'],
 ['Evidence register','Source-linked documentary records','evidence.html','Evidence','Փաստերի գրանցամատյան'],
 ['Independent statement coding','Annotation and review workspace','statement-review.html','Evidence','Հայտարարությունների կոդավորում'],
 ['Streaming project','PSL data pipeline project','streaming.html','Evidence','Հոսքային նախագիծ']
 ];
 const hy=new URLSearchParams(location.search).get('lang')==='hy';
 const file=location.pathname.split('/').pop()||'index.html';
 const url=p=>{const [f,h]=p.split('#');return f+(hy?'?lang=hy':'')+(h?'#'+h:'')};
 const name=p=>hy?p[4]:p[0];
 function node(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e}
 function init(){
  if(document.querySelector('.apw-global'))return;
  const root=node('div','apw-global');root.setAttribute('role','navigation');root.setAttribute('aria-label',hy?'Կայքի գլխավոր բաժիններ':'Site workspaces');
  const inner=node('div','apw-inner');root.append(inner);
  const brand=node('a','apw-brand');brand.href=url('index.html');brand.append(node('span','apw-mark','AP'),node('span','','Armenia Policy Watch'));brand.lastChild.append(node('small','',hy?'Հետազոտական հարթակ':'Research workspaces'));inner.append(brand);
  const links=node('div','apw-links');['index.html','economy-desk.html','policy-decision.html','sector-desk.html','publications.html','catalogue.html','observatory.html'].forEach(path=>{const p=pages.find(row=>row[2]===path),a=node('a','',name(p));a.href=url(p[2]);if(file===p[2])a.setAttribute('aria-current','page');links.append(a)});inner.append(links);
  const trigger=node('button','apw-open',hy?'Բաժիններ / որոնում':'Search workspaces');trigger.type='button';trigger.append(node('span','apw-key','Ctrl K'));trigger.setAttribute('aria-haspopup','dialog');inner.append(trigger);
  document.body.prepend(root);
  const main=document.querySelector('main');
  if(main){if(!main.id)main.id='apw-main';const skip=node('a','apw-skip',hy?'Անցնել բովանդակությանը':'Skip to main content');skip.href='#'+main.id;document.body.prepend(skip);}
  if(file==='index.html'){const local=document.querySelector('header .navlinks');if(local){document.body.classList.add('apw-home');const d=node('details','apw-local'),s=node('summary','',hy?'Քաղաքական դիտարկման բաժիններ':'Political observatory sections');local.before(d);d.append(s,local)}}
  const dialog=node('dialog','apw-command');dialog.setAttribute('aria-labelledby','apw-dialog-title');
  const hd=node('div','apw-dialoghead'),title=node('h2','',hy?'Գտնել բաժինը':'Find a workspace');title.id='apw-dialog-title';const close=node('button','',hy?'Փակել':'Close');close.type='button';hd.append(title,close);dialog.append(hd);
  const search=node('input','apw-search');search.type='search';search.placeholder=hy?'Բաժին, թեմա կամ տվյալ…':'Search a topic, dataset or research page…';search.setAttribute('aria-label',search.placeholder);dialog.append(search);
  const out=node('div','apw-result'),count=node('p','apw-count');count.setAttribute('aria-live','polite');dialog.append(out,count);document.body.append(dialog);
  function render(){out.replaceChildren();let n=0;const q=search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);for(const group of ['Explore','Research','Politics','Evidence']){const rows=pages.filter(p=>p[3]===group&&q.every(w=>p.join(' ').toLowerCase().includes(w)));if(!rows.length)continue;out.append(node('div','apw-group',group));rows.forEach(p=>{n++;const a=node('a','apw-item');a.href=url(p[2]);const label=node('span');label.append(node('b','',name(p)),node('small','',p[1]));a.append(label,node('span','apw-arrow','→'));out.append(a)});}
   count.textContent=n+' '+(hy?'բաժին':'workspaces')+(n===0?' · Try a different topic.':'');}
  function open(){if(!dialog.open){dialog.showModal();search.value='';render();search.focus()}}
  trigger.addEventListener('click',open);close.addEventListener('click',()=>dialog.close());search.addEventListener('input',render);
  search.addEventListener('keydown',e=>{if(e.key==='ArrowDown'){const a=out.querySelector('a');if(a){e.preventDefault();a.focus()}}if(e.key==='Enter'){const a=out.querySelector('a');if(a){e.preventDefault();a.click()}}});
  dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});dialog.addEventListener('close',()=>trigger.focus());
  document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();open()}});
  const publications=file==='publications.html'?[...document.querySelectorAll('main article[id]')]:[];
  if(publications.length){const filter=node('div','apw-filter');const lab=node('label','','Find a research paper or case');lab.htmlFor='apw-publication-search';const inp=node('input');inp.id=lab.htmlFor;inp.type='search';inp.placeholder='e.g. copper, tariff, resilience, job creation';const reset=node('button','','Clear');reset.type='button';const result=node('output');result.setAttribute('aria-live','polite');filter.append(lab,inp,reset,result);publications[0].before(filter);
   function apply(){let n=0;const q=inp.value.toLowerCase().trim().split(/\s+/).filter(Boolean);for(const article of publications){const yes=q.every(w=>article.textContent.toLowerCase().includes(w));article.classList.toggle('apw-hidden',!yes);if(yes)n++}result.textContent=n+' of '+publications.length+' entries';}
   inp.addEventListener('input',apply);reset.addEventListener('click',()=>{inp.value='';apply();inp.focus()});apply();
   window.addEventListener('hashchange',()=>{if(location.hash){inp.value='';apply()}});
  }
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();

