"""Recompute full or explicitly incomplete inventory snapshots without inventing reports."""
from pair_review import digest
from speech_inventory import summarize, verify, HOSTS

def compile_snapshot(packet,reports,prior_pool,provenance):
    verify(packet)
    if provenance['packet_id']!=packet['packet_id']:
        raise ValueError('Wrong speech extraction provenance')
    offices={r['office'] for r in reports}
    if len(offices)!=len(reports) or not offices or not offices.issubset(HOSTS):
        raise ValueError('Duplicate, missing or invalid reported office')
    if any(r['packet_id']!=packet['packet_id'] for r in reports):
        raise ValueError('Wrong report fingerprint')
    # For completed offices only, require every originally-selected source to be
    # accounted for. The strict summarizer still rejects incomplete reports.
    sub={k:v for k,v in packet.items() if k!='packet_id'}
    sub['rows']=[r for r in packet['rows'] if r['office'] in offices]
    subset=dict(sub,packet_id=digest(sub))
    normalized=[dict(r,packet_id=subset['packet_id']) for r in reports]
    result=summarize(subset,normalized,prior_pool)
    result.update(packet_id=packet['packet_id'],processed=result['selected'],
                  selected=len(packet['rows']),complete=offices==set(HOSTS),
                  pending=len(packet['rows'])-len(subset['rows']),
                  completed_offices=sorted(offices),run_id=provenance['run_id'],
                  artifact_id=provenance.get('artifact_id'))
    return result
