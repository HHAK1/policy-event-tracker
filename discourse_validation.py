"""Reconcile V19 frozen extraction artifacts against their packet and corpus."""
import argparse
import hashlib
from pathlib import Path
from collections import Counter
import json
from discourse_corpus import compile_report, select, load, write_review

def compile_frozen(root, out=None):
    root=Path(root); p=load(root/'discourse_provenance.json')
    names=('discourse_packet.json','discourse_pm.json','discourse_president.json')
    if set(p['file_sha256'])!=set(names):raise ValueError('Missing provenance entries')
    for n in names:
        if hashlib.sha256((root/n).read_bytes()).hexdigest()!=p['file_sha256'][n]:raise ValueError('Frozen extraction hash mismatch: '+n)
    packet=load(root/names[0]);prior=load(root/'speech_inventory_packet.json')
    if packet['previous_packet_id']!=prior['packet_id']:raise ValueError('Prior packet mismatch')
    excluded=set(prior['prior_families'])|{r['family'] for r in prior['rows']}
    if excluded!=set(packet['excluded_families']):raise ValueError('Prior family exclusion mismatch')
    report=compile_report(packet,[load(root/n) for n in names[1:]])
    if not report['documents']:raise ValueError('No real retained extraction')
    for d in report['documents']:
        if not set(c['entity'] for c in d['contexts'])<=set(d['body_entities']):raise ValueError('Context absent from source body tags')
        if len(set(d['body_entities']))!=len(d['body_entities']) or len(set(d['body_topics']))!=len(d['body_topics']):raise ValueError('Duplicate body tags')
    s=report['summary']
    if s['anchor_overlap']+s['anchor_only']!=s['anchor_entities'] or s['anchor_overlap']+s['body_only']!=s['body_entities']:raise ValueError('Anchor/body reconciliation failed')
    if s['contexts']!=sum(s['states'].values()) or report['selected']!=sum(report['statuses'].values()):raise ValueError('Counts do not reconcile')
    report['provenance']=p
    if out is not None:
        out=Path(out);out.mkdir(parents=True,exist_ok=True)
        (out/'discourse.json').write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
        write_review(out/'discourse-review.csv',report)
    return report

def verify_archive(root,archive):
    root=Path(root);packet=load(root/'discourse_packet.json');prior=load(root/'speech_inventory_packet.json')
    actual=select(archive,prior,packet['excluded_hashes'],packet['per_office'])
    if actual!=packet:raise ValueError('V19 selection does not reproduce from frozen archive')
    return True

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root');p.add_argument('archive');args=p.parse_args()
    verify_archive(args.root,load(args.archive))
    r=compile_frozen(args.root)
    print('V19 packet reproduced, artifact hashes verified, source counts reconciled:',r['summary'])
