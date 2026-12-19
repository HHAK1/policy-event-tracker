/* Evidence-only calculations shared by the political dashboard and unit tests. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.APWCore=api})(typeof globalThis!=='undefined'?globalThis:this,()=>{
'use strict';
const inPeriod=(date,start,end)=>date>=start+'-01-01'&&date<=end+'-12-31';
function electionAt(elections,end){return elections.filter(e=>e.date<=end+'-12-31').sort((a,b)=>b.date.localeCompare(a.date))[0]||null}
function visibleCases(cases,start,end){
  const cutoff=end+'-12-31';
  return cases.filter(c=>inPeriod(c.date,start,end)&&c.anchor.document_date<=cutoff).map(c=>{
    const history=c.history.filter(h=>h.as_of<=cutoff);
    if(!history.length)return null;
    const latest=history[history.length-1];
    return {...c,history,assessment:latest.assessment,as_of:latest.as_of};
  }).filter(Boolean);
}
function tally(rows,key){return rows.reduce((a,r)=>{const k=key(r);a[k]=(a[k]||0)+1;return a},{})}
function actorEvidence(data,actor,start,end){
  const cases=visibleCases(data.cases,start,end).filter(c=>c.actors.includes(actor));
  const statements=data.statements.filter(s=>s.speaker===actor&&inPeriod(s.publication_date,start,end));
  const ids=new Set(statements.map(s=>s.statement_id));
  const pairs=data.pairs.filter(p=>ids.has(p.a)&&ids.has(p.b));
  const comparable=pairs.filter(p=>['aligned_in_scope','refinement','candidate_reversal'].includes(p.relation));
  const commitments=cases.filter(c=>c.kind==='commitment'),claims=cases.filter(c=>c.kind==='factual_claim');
  const resolved=claims.filter(c=>['supported','contradicted'].includes(c.assessment.status));
  return {cases,statements,pairs,comparable,commitments,claims,resolved,
    completed:commitments.filter(c=>c.assessment.status==='completion_documented').length,
    supported:resolved.filter(c=>c.assessment.status==='supported').length,
    aligned:comparable.filter(p=>p.relation==='aligned_in_scope').length,
    refinements:comparable.filter(p=>p.relation==='refinement').length,
    reversals:comparable.filter(p=>p.relation==='candidate_reversal').length,
    statuses:tally(cases,c=>c.assessment.status),stances:tally(statements,s=>s.stance)};
}
return {inPeriod,electionAt,visibleCases,actorEvidence};
});
