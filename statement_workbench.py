"""Development-only statement drafts, blinded annotation, and independent agreement."""
import argparse
import itertools
from datetime import date
from pair_review import digest, write_json, check_choice, nonempty, agreement, STANCES, ACTS, SOURCES
import json
from pathlib import Path

SCHEMA = 'apw-statements-v1'
CUTOFF = '2024-01-01'
METADATA = ('source','family','publication_date','language','office','section','selector','text_sha256','paragraph_count')
FIELDS = ('speaker','speech_date','date_basis','topic','target','proposition','stance','speech_act','conditions','deadline')

def validate_label(row):
    check_choice(row,'source_status',SOURCES)
    nonempty(row,'review_notes')
    if row['source_status'] != 'verified':
        return
    for field in ('speaker','date_basis','topic','target','proposition','conditions'):
        nonempty(row,field)
    check_choice(row,'stance',STANCES)
    check_choice(row,'speech_act',ACTS)
    if row.get('speech_date'):
        date.fromisoformat(row['speech_date'])
    deadline = row.get('deadline')
    if deadline and not (len(deadline)==4 and deadline.isdigit()):
        date.fromisoformat(deadline)

def build(inventory, drafts):
    if drafts['inventory_packet_id'] != inventory['packet_id']:
        raise ValueError('Drafts bound to another corpus')
    sources = {r['source']:r for r in inventory['rows']}
    items, labels = [], {}
    for d in drafts['drafts']:
        r = sources[d['source']]
        if r['publication_date'] >= CUTOFF or not r.get('text_sha256') or not r.get('paragraph_count') or r['language'] != 'en':
            raise ValueError('Non-development or unextracted source')
        nonempty(d,'anchor')
        if len(d['anchor'].split()) > 12:
            raise ValueError('Use short text anchors only')
        label = {k:d[k] for k in FIELDS}
        validate_label(dict(label,source_status='verified',review_notes='Draft schema check only'))
        if label['speech_date'] and label['speech_date'] >= CUTOFF:
            raise ValueError('Speech date outside development period')
        sid = 'st-'+digest([d['source'], d['anchor']])[:16]
        if sid in labels:
            raise ValueError('Duplicate statement anchor')
        items.append(dict({k:r[k] for k in METADATA},statement_id=sid,anchor=d['anchor']))
        labels[sid] = label
    content = {'schema':SCHEMA,'inventory_packet_id':inventory['packet_id'],'publication_cutoff':CUTOFF,
               'items':sorted(items,key=lambda r:r['statement_id'])}
    packet = dict(content,packet_id=digest(content))
    pairs=[]
    for a,b in itertools.combinations(items,2):
        x,y=labels[a['statement_id']],labels[b['statement_id']]
        if (x['speaker'],x['target']) != (y['speaker'],y['target']) or not x['speech_date'] or not y['speech_date'] or a['family']==b['family'] or x['speech_date']==y['speech_date']:
            continue
        earlier,later=sorted((a,b),key=lambda r:labels[r['statement_id']]['speech_date'])
        pairs.append({'earlier':earlier['statement_id'],'later':later['statement_id'],'target':x['target']})
    return packet, {'schema':SCHEMA,'packet_id':packet['packet_id'],'label_origin':drafts['label_origin'],
                    'labels':labels,'candidate_pairs':pairs,'independent_review_count':0}

def verify(packet):
    if packet.get('schema') != SCHEMA or digest({k:v for k,v in packet.items() if k!='packet_id'})!=packet.get('packet_id'):
        raise ValueError('Invalid or modified annotation packet')
    items={r['statement_id']:r for r in packet['items']}
    if not items or len(items)!=len(packet['items']):
        raise ValueError('Invalid statement IDs')
    if any(r['publication_date']>=CUTOFF for r in items.values()):
        raise ValueError('Reserve contamination')
    return items

def read_review(packet, review):
    items=verify(packet)
    if review.get('schema')!=SCHEMA or review.get('packet_id')!=packet['packet_id'] or review.get('label_origin')!='human_reviewer':
        raise ValueError('Review must match packet and identify human origin')
    nonempty(review,'reviewer_id')
    if not isinstance(review.get('labels'),dict):
        raise ValueError('Expected label mapping')
    for sid,row in review['labels'].items():
        if sid not in items:
            raise ValueError('Unknown statement ID')
        validate_label(row)
    return review['labels']

def evaluate(packet, a, b):
    x,y=read_review(packet,a),read_review(packet,b)
    if a['reviewer_id'].strip().casefold()==b['reviewer_id'].strip().casefold():
        raise ValueError('Require different reviewers')
    common=sorted(set(x)&set(y))
    both=[i for i in common if x[i]['source_status']==y[i]['source_status']=='verified']
    return {'packet_id':packet['packet_id'],'reviewed_a':len(x),'reviewed_b':len(y),'paired':len(common),'both_verified':len(both),
        'metrics':{'source_status':agreement(x,y,'source_status',common,SOURCES),
                   'stance':agreement(x,y,'stance',both,STANCES),'speech_act':agreement(x,y,'speech_act',both,ACTS)},
        'interpretation':'Agreement on a purposive development sample, not truth accuracy, reviewer identity verification, or model performance.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Evaluate two independently coded review exports')
    p.add_argument('packet');p.add_argument('review_a');p.add_argument('review_b');p.add_argument('output')
    args=p.parse_args()
    write_json(args.output,evaluate(*(json.loads(Path(f).read_text(encoding='utf-8')) for f in (args.packet,args.review_a,args.review_b))))
