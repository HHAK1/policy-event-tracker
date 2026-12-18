"""Enumerate and scope same-actor same-target comparisons; do not score individuals."""
from itertools import combinations
from armenian_ml import compile_packet
from pair_review import digest
RELATIONS={'aligned_in_scope','refinement','different_scope','different_act','candidate_reversal','unresolved'}

def compile_ledger(data,inventory,annotations,evidence,fiscal=None):
    packet,drafts=compile_packet(data,inventory)
    if annotations['schema']!='apw-position-comparisons-v1': raise ValueError('Bad ledger input')
    rows={r['statement_id']:dict(r,**drafts['drafts'][r['statement_id']]) for r in packet['items']}
    expected={frozenset((a['statement_id'],b['statement_id'])) for a,b in combinations(rows.values(),2) if a['speaker']==b['speaker'] and a['target_id']==b['target_id'] and a['family']!=b['family'] and a['publication_date']!=b['publication_date']}
    seen=set(); pairs=[]
    for r in annotations['rows']:
        k=frozenset((r['a'],r['b']))
        if k not in expected or k in seen or r['relation'] not in RELATIONS or set(r['note'])!={'en','hy'}: raise ValueError('Invalid comparison')
        seen.add(k);a,b=sorted((rows[r['a']],rows[r['b']]),key=lambda x:x['publication_date'])
        if r['relation'] in ('aligned_in_scope','candidate_reversal','refinement') and a['speech_act']!=b['speech_act']: raise ValueError('Different speech acts cannot establish comparable positions')
        if r['relation']=='candidate_reversal' and {a['stance'],b['stance']}!={'support','oppose'}: raise ValueError('Reversal requires opposite stance')
        pairs.append(dict(id='position-'+digest(sorted(k))[:16],a=a,b=b,relation=r['relation'],note=r['note']))
    if seen!=expected: raise ValueError(f'Incomplete comparison queue: {expected-seen}')
    cases={c.get('statement_id'):c for c in evidence['cases'] if c.get('statement_id')}
    if not set(cases)<=set(rows): raise ValueError('Unknown linked statement')
    queue=[]
    for sid,r in rows.items():
        if r['speech_act'] not in ('factual_claim','commitment','forecast'):continue
        c=cases.get(sid)
        f=fiscal['forecast'] if fiscal and fiscal['forecast']['statement_id']==sid else None
        queue.append(dict(r,case_id=c['id'] if c else None,assessment=c['assessment'] if c else None,case_limit=c['limit'] if c else f['limit'] if f else None,fiscal_id=f['id'] if f else None))
    return dict(schema=annotations['schema'],origin=annotations['origin'],packet_id=packet['packet_id'],pairs=sorted(pairs,key=lambda p:(p['a']['speaker'],p['a']['publication_date'],p['b']['publication_date'])),queue=sorted(queue,key=lambda r:r['publication_date']),independent_reviews=0)
