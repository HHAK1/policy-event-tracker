"""Original-language stance pilot. Text is used locally, never published in model reports."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata
from pair_review import digest, agreement, STANCES, ACTS, SOURCES, nonempty, check_choice
from statement_workbench import CUTOFF

SCHEMA='apw-hy-pilot-v1'
REPORT='apw-hy-development-results-v1'
REGIMES=('document_held_out','speaker_held_out','target_held_out','temporal_2023')
TASKS={'stance':STANCES,'speech_act':ACTS}
METHODS={'stance':('majority','char_text','char_target_only','char_target_text','word_target_text','balanced_char_target_text','balanced_char_text'),
         'speech_act':('majority','char_text','word_text','balanced_char_text')}
LABEL_ORIGIN='AI-assisted provisional source reading, not independently adjudicated'
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,x): Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def norm(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFC',s)).strip()
def sha(s): return hashlib.sha256(norm(s).encode('utf-8')).hexdigest()
def statement_id(r): return 'hy-'+digest([r['source'],r['anchor'],r['target_id']])[:16]
def validate(data,inventory):
    if data['schema']!=SCHEMA or data['origin']!=LABEL_ORIGIN or data['inventory_packet_id']!=inventory['packet_id']:
        raise ValueError('Wrong pilot, label origin or inventory')
    lookup={r['source']:r for r in inventory['rows']}
    seen=set(); quote_counts=Counter()
    for r in data['rows']:
        src=lookup.get(r['source'])
        if not src or src['language']!='hy' or src['publication_date']>=CUTOFF or not src['text_sha256']:
            raise ValueError('Not an extracted Armenian development document')
        for field in ('anchor','speaker','paraphrase_hy','paraphrase_en','scope','date_basis'):
            nonempty(r,field)
        if r['speech_date']:
            if datetime.fromisoformat(r['speech_date']).date().isoformat()>=CUTOFF:
                raise ValueError('Reserved speech date')
        if r['target_id'] not in data['targets']: raise ValueError('Unknown target')
        check_choice(r,'stance',STANCES);check_choice(r,'speech_act',ACTS)
        sid=statement_id(r)
        if sid in seen: raise ValueError('Duplicate statement')
        seen.add(sid)
        quote_counts[r['source']]+=len(r['anchor'].split())
        if quote_counts[r['source']]>25: raise ValueError('Source anchor quotation budget exceeded')
    if not seen: raise ValueError('Empty pilot')
    return lookup

def compile_packet(data,inventory):
    lookup=validate(data,inventory)
    items=[]; drafts={}
    for r in data['rows']:
        src=lookup[r['source']];sid=statement_id(r)
        items.append({'statement_id':sid,'source':r['source'],'family':src['family'],
                      'publication_date':src['publication_date'],'language':'hy','anchor':r['anchor'],
                      'target_id':r['target_id'],'target_hy':data['targets'][r['target_id']]['hy'],
                      'target_en':data['targets'][r['target_id']]['en'],'inventory_document_sha256':src['text_sha256']})
        drafts[sid]={k:r[k] for k in ('speaker','stance','speech_act','paraphrase_hy','paraphrase_en','scope','speech_date','date_basis','deadline')}
    content={'schema':SCHEMA,'inventory_packet_id':inventory['packet_id'],'items':sorted(items,key=lambda r:r['statement_id'])}
    packet=dict(content,packet_id=digest(content))
    return packet,{'packet_id':packet['packet_id'],'origin':LABEL_ORIGIN,'drafts':drafts,'targets':data['targets'],'independent_reviews':0}

def anchor_context(text,anchor):
    """Pick an anchored sentence plus adjoining sentences, retaining original Unicode.
    Split on Armenian full stop or unambiguous English punctuation; do not strip source words.
    """
    s=norm(text);a=norm(anchor)
    if s.count(a)!=1: raise ValueError('Anchor not uniquely present in source unit')
    pos=s.index(a); bounds=[0]+[m.end() for m in re.finditer(r'[։!?](?:\s+|$)|\.(?:\s+|$)',s)]+[len(s)]
    bounds=sorted(set(bounds))
    j=next(i for i in range(len(bounds)-1) if bounds[i]<=pos<bounds[i+1])
    start=bounds[max(0,j-1)];end=bounds[min(len(bounds)-1,j+2)]
    context=s[start:end].strip()
    if a not in context: raise ValueError('Anchor crossed extracted sentence boundary')
    return context

def source_contexts(data,inventory,source_units):
    """Units from a source reader: exact source URL and one unique anchor-bearing text unit.
    Record only hashes and locators in public reports. No raw excerpt is returned outside execution.
    """
    lookup=validate(data,inventory); entries={}
    for e in source_units:
        key=(e['source'],e['anchor'])
        if key in entries: raise ValueError('Duplicate source unit')
        entries[key]=e
    rows=[]
    for r in data['rows']:
        e=entries.get((r['source'],r['anchor']))
        if not e: continue
        passage=anchor_context(e['text'],r['anchor'])
        meta=lookup[r['source']]
        rows.append(dict(r,statement_id=statement_id(r),publication_date=meta['publication_date'],
                         family=meta['family'],target_hy=data['targets'][r['target_id']]['hy'],
                         context=passage,context_sha256=sha(passage),locator=str(e['locator']),
                         source_mode=e['source_mode']))
    if not rows: raise ValueError('No anchored source contexts')
    return rows

def grouped_docs(rows):
    # Union of source families and exact normalized source-context hashes. A
    # duplicate passage can never cross document-held-out train/test folds.
    parent={r['family']:r['family'] for r in rows}
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]];a=parent[a]
        return a
    by_hash={}
    for r in rows:
        a=r['family'];b=by_hash.setdefault(r['context_sha256'],a)
        a,b=find(a),find(b)
        if a!=b: parent[max(a,b)]=min(a,b)
    return {r['statement_id']:find(r['family']) for r in rows}

def folds(rows,regime):
    doc=grouped_docs(rows)
    if regime=='document_held_out': groups=doc
    elif regime=='speaker_held_out':
        # Any duplicate context shared across speakers must remain on one side:
        # exclude such training contexts per fold below.
        groups={r['statement_id']:r['speaker'] for r in rows}
    elif regime=='target_held_out':
        groups={r['statement_id']:r['target_id'] for r in rows}
    elif regime=='temporal_2023':
        groups={r['statement_id']:('2023' if r['publication_date']>='2023-01-01' else 'earlier') for r in rows}
    else: raise ValueError(regime)
    values=['2023'] if regime=='temporal_2023' else sorted(set(groups.values()))
    for held in values:
        test=[r for r in rows if groups[r['statement_id']]==held]
        blocked={doc[r['statement_id']] for r in test}
        train=[r for r in rows if groups[r['statement_id']]!=held and doc[r['statement_id']] not in blocked]
        if train and test: yield held,train,test

def features(r,method):
    if method=='char_target_only': return r['target_hy']
    if method.endswith('target_text'): return r['target_hy']+' [SEP] '+r['context']
    return r['context']

def metrics(truth,pred,labels):
    # dependency-free, exact validation at build time. Macro-F1 over observed
    # truth classes (fixed for all methods within regime), zero for missed classes.
    cross=Counter(zip(truth,pred));n=len(truth)
    per={}
    for y in labels:
        tp=cross[y,y]; s=sum(cross[y,k] for k in labels); p=sum(cross[k,y] for k in labels)
        pr=tp/p if p else 0.;rec=tp/s if s else 0.
        per[y]={'support':s,'precision':pr,'recall':rec,'f1':2*pr*rec/(pr+rec) if pr+rec else 0.}
    observed=[v['f1'] for v in per.values() if v['support']]
    return {'n':n,'accuracy':sum(cross[y,y] for y in labels)/n,'macro_f1':sum(observed)/len(observed),
            'macro_labels':[y for y in labels if per[y]['support']],
            'confusion':[[cross[a,b] for b in labels] for a in labels],'labels':list(labels),'per_class':per}

def run(data,inventory,units):
    import platform
    import sklearn
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    rows=source_contexts(data,inventory,units);predictions=[];summaries=[];manifest=[]
    for regime in REGIMES:
        splits=list(folds(rows,regime))
        for held,train,test in splits:
            manifest.append({'regime':regime,'held_out':held,'train_ids':sorted(r['statement_id'] for r in train),
                             'test_ids':sorted(r['statement_id'] for r in test)})
            for task,methods in METHODS.items():
                y=[r[task] for r in train];majority=sorted(Counter(y).items(),key=lambda z:(-z[1],z[0]))[0][0]
                for method in methods:
                    if method=='majority' or len(set(y))==1:
                        pred=[majority]*len(test)
                    else:
                        analyzer='word' if method.startswith('word') else 'char'
                        model=make_pipeline(TfidfVectorizer(analyzer=analyzer,ngram_range=(1,2) if analyzer=='word' else (3,5),sublinear_tf=True,max_features=6000),
                                            LogisticRegression(C=1,max_iter=1500,random_state=42,class_weight='balanced' if method.startswith('balanced_') else None))
                        pred=model.fit([features(r,method) for r in train],y).predict([features(r,method) for r in test])
                    predictions.extend({'regime':regime,'fold':held,'task':task,'method':method,
                                        'statement_id':r['statement_id'],'expected':r[task],'predicted':str(p),
                                        'label_seen_in_train':r[task] in y} for r,p in zip(test,pred))
        for task,methods in METHODS.items():
            for method in methods:
                pp=[p for p in predictions if (p['regime'],p['task'],p['method'])==(regime,task,method)]
                if pp:
                    summaries.append(dict(metrics([p['expected'] for p in pp],[p['predicted'] for p in pp],TASKS[task]),
                                          regime=regime,task=task,method=method,folds=len(splits),
                                          unseen_label_n=sum(not p['label_seen_in_train'] for p in pp)))
    packet,_=compile_packet(data,inventory)
    return {'schema':REPORT,'packet_id':packet['packet_id'],'dataset_sha256':digest(data),'origin':LABEL_ORIGIN,
            'model_config':{'max_features':6000,'char_ngrams':[3,5],'word_ngrams':[1,2],'C':1,'balanced_variants':'exploratory follow-up after inspecting initial baseline'},
            'environment':{'python':platform.python_version(),'sklearn':sklearn.__version__,'numpy':np.__version__},
            'contexts':[{'statement_id':r['statement_id'],'source':r['source'],'family':r['family'],
                         'context_sha256':r['context_sha256'],'locator':r['locator'],'source_mode':r['source_mode'],
                         'speaker':r['speaker'],'target_id':r['target_id'],'publication_date':r['publication_date']} for r in rows],
            'folds':manifest,'metrics':summaries,'predictions':predictions,
            'interpretation':'Pilot replication of provisional AI labels on original-language source contexts. Not independent ground truth, individual performance, truthfulness or deployment accuracy.'}

def verify_report(data,inventory,report):
    packet,_=compile_packet(data,inventory); lookup={statement_id(r):r for r in data['rows']}
    if (report['schema']!=REPORT or report['packet_id']!=packet['packet_id'] or report['dataset_sha256']!=digest(data) or report['origin']!=LABEL_ORIGIN):
        raise ValueError('Result does not match fixed pilot')
    by_source={r['source']:r for r in inventory['rows']};seen=set();rows=[]
    for r in report['contexts']:
        sid=r['statement_id'];src=lookup.get(sid)
        if not src or sid in seen or r['source']!=src['source'] or r['speaker']!=src['speaker'] or r['target_id']!=src['target_id']:
            raise ValueError('Invalid context ID')
        meta=by_source[src['source']]
        if r['family']!=meta['family'] or r['publication_date']!=meta['publication_date'] or not re.fullmatch('[a-f0-9]{64}',r['context_sha256']):
            raise ValueError('Invalid context provenance')
        if r['source_mode'] not in ('web_source_line','official_extraction_hash_match'): raise ValueError('Unknown context mode')
        seen.add(sid);rows.append(r)
    if not rows: raise ValueError('Empty context report')
    expected={}
    for regime in REGIMES:
        for held,train,test in folds(rows,regime):
            expected[(regime,held)]=(sorted(r['statement_id'] for r in train),sorted(r['statement_id'] for r in test))
    actual={}
    for f in report['folds']:
        key=(f['regime'],f['held_out'])
        if key in actual: raise ValueError('Duplicate fold')
        actual[key]=(f['train_ids'],f['test_ids'])
    if actual!=expected: raise ValueError('Invalid/leaking folds')
    predictions={}
    for p in report['predictions']:
        task=p['task']; key=(p['regime'],p['fold'],task,p['method'],p['statement_id'])
        if key in predictions or task not in TASKS or p['method'] not in METHODS[task] or (p['regime'],p['fold']) not in actual:
            raise ValueError('Invalid prediction key')
        train,test=actual[(p['regime'],p['fold'])]
        if p['statement_id'] not in test or p['expected']!=lookup[p['statement_id']][task] or p['predicted'] not in TASKS[task] or p['label_seen_in_train']!=(p['expected'] in {lookup[i][task] for i in train}):
            raise ValueError('Invalid prediction or leaked label')
        predictions[key]=p
    required={(r,h,t,m,i) for (r,h),(train,test) in actual.items() for t in TASKS for m in METHODS[t] for i in test}
    if set(predictions)!=required: raise ValueError('Incomplete predictions')
    observed=set()
    for m in report['metrics']:
        k=(m['regime'],m['task'],m['method'])
        if k in observed: raise ValueError('Duplicate metric')
        observed.add(k)
        pp=[p for p in predictions.values() if (p['regime'],p['task'],p['method'])==k]
        base=metrics([p['expected'] for p in pp],[p['predicted'] for p in pp],TASKS[m['task']])
        if any(not math.isclose(m[x],v,rel_tol=0,abs_tol=1e-12) if x=='macro_f1' else m[x]!=v for x,v in base.items()) or m['unseen_label_n']!=sum(not p['label_seen_in_train'] for p in pp) or m['folds']!=len({p['fold'] for p in pp}):
            raise ValueError('Metric does not match exported predictions')
    if observed!={(r,t,m) for r,h in actual for t in TASKS for m in METHODS[t]}: raise ValueError('Incomplete metrics')
    return report

def write_review_templates(out,packet,inventory):
    """The 525 discovery slots are targets for annotation, not collected statements."""
    template=['packet_id','statement_id','source','publication_date','anchor','target_id','target_hy','reviewer_id','source_status','speaker','speech_date','stance','speech_act','proposition','conditions','review_notes']
    with (out/'armenian_review_template.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=template,extrasaction='ignore');w.writeheader()
        w.writerows(dict(r,packet_id=packet['packet_id']) for r in packet['items'])
    rows=[r for r in inventory['rows'] if r['publication_date']<CUTOFF]
    with (out/'statement_discovery_queue.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['inventory_packet_id','discovery_slot','source','publication_date','language','office','family','reviewer_id','source_status','anchor','speaker','speech_date','target','proposition','stance','speech_act','conditions','deadline','review_notes']
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader()
        for r in sorted(rows,key=lambda x:x['source']):
            for i in range(1,4): w.writerow(dict(r,inventory_packet_id=inventory['packet_id'],discovery_slot='slot-'+digest([r['source'],i])[:16]))
    return len(rows)*3

def evaluate_csv(packet,path_a,path_b):
    content={k:v for k,v in packet.items() if k!='packet_id'}
    if packet.get('schema')!=SCHEMA or digest(content)!=packet['packet_id']: raise ValueError('Invalid review packet')
    items={r['statement_id']:r for r in packet['items']}
    def load_review(path):
        labels={};names=set()
        with open(path,encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f):
                if not r.get('source_status'): continue
                sid=r['statement_id']
                if r['packet_id']!=packet['packet_id'] or sid not in items or sid in labels or any(r[k]!=items[sid][k] for k in ('source','anchor','target_id','target_hy')):
                    raise ValueError('Wrong or duplicate review item')
                for k in ('reviewer_id','review_notes'): nonempty(r,k)
                check_choice(r,'source_status',SOURCES)
                if r['source_status']=='verified':
                    for k in ('speaker','proposition','conditions'): nonempty(r,k)
                    check_choice(r,'stance',STANCES);check_choice(r,'speech_act',ACTS)
                    if r['speech_date']: datetime.fromisoformat(r['speech_date'])
                names.add(r['reviewer_id'].strip().casefold());labels[sid]=r
        if len(names)!=1: raise ValueError('Each file must have one reviewer and at least one completed item')
        return next(iter(names)),labels
    na,a=load_review(path_a);nb,b=load_review(path_b)
    if na==nb: raise ValueError('Require distinct reviewers')
    common=sorted(set(a)&set(b));verified=[i for i in common if a[i]['source_status']==b[i]['source_status']=='verified']
    return {'packet_id':packet['packet_id'],'a':len(a),'b':len(b),'paired':len(common),'both_verified':len(verified),
            'source_status':agreement(a,b,'source_status',common,SOURCES),
            'stance':agreement(a,b,'stance',verified,STANCES),'speech_act':agreement(a,b,'speech_act',verified,ACTS)}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    b=sub.add_parser('benchmark');b.add_argument('dataset');b.add_argument('inventory');b.add_argument('source_units');b.add_argument('output')
    e=sub.add_parser('agreement');e.add_argument('packet');e.add_argument('review_a');e.add_argument('review_b');e.add_argument('output')
    args=p.parse_args()
    if args.command=='benchmark': write(args.output,run(read(args.dataset),read(args.inventory),read(args.source_units)))
    else: write(args.output,evaluate_csv(read(args.packet),args.review_a,args.review_b))
