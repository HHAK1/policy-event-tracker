"""Re-fetch hash-matched original paragraphs and probe a pinned multilingual encoder.

Never publish source text, embeddings, or fitted weights. Output evidence fingerprints,
coverage and predictions only. Uses the same held-out split rules as armenian_ml.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import time
from urllib.parse import urlsplit
from urllib.error import HTTPError
from armenian_ml import read, write, validate, norm, anchor_context, source_contexts, folds, metrics, TASKS, REGIMES, compile_packet, run
from bulk_collect import HOSTS, AGENT, robots_policy, read_url
from speech_pilot import extract
from controlled_nlp import MODEL, REVISION

def fetch(data,inventory):
    lookup=validate(data,inventory);by_source=defaultdict(list)
    for r in data['rows']:by_source[r['source']].append(r)
    units=[];audit=[];policies={};blocked=set()
    for url,rs in sorted(by_source.items()):
        host=urlsplit(url).hostname;status='unprocessed'
        if host not in HOSTS.values() or host in blocked:
            audit.extend(dict(statement_id=r['anchor'],source=url,status='host_blocked') for r in rs);continue
        try:
            if host not in policies:policies[host]=robots_policy('https://'+host)
            policy=policies[host]
            if not policy.can_fetch(AGENT,url):status='robots_disallowed'
            else:
                time.sleep(max(2,policy.crawl_delay(AGENT) or 0,policy.crawl_delay('*') or 0))
                selector,parts=extract(read_url(url))
                h=hashlib.sha256('\n'.join(parts).encode()).hexdigest()
                if not parts:status='no_article_container'
                elif h!=lookup[url]['text_sha256'] or selector!=lookup[url]['selector']:status='document_changed'
                else:
                    status='hash_match'
                    for r in rs:
                        hits=[(i,p) for i,p in enumerate(parts,1) if norm(r['anchor']) in norm(p)]
                        if len(hits)!=1:
                            audit.append({'source':url,'anchor':r['anchor'],'status':'ambiguous_or_missing_anchor'});continue
                        i,p=hits[0]
                        try:anchor_context(p,r['anchor'])
                        except ValueError:
                            audit.append({'source':url,'anchor':r['anchor'],'status':'invalid_anchor_context'});continue
                        units.append(dict(source=url,anchor=r['anchor'],text=p,locator='paragraph '+str(i),source_mode='official_extraction_hash_match'))
                        audit.append(dict(source=url,anchor=r['anchor'],status='matched',text_sha256=h,locator=i))
        except (OSError,ValueError) as e:
            status=type(e).__name__
            if host not in policies or isinstance(e,HTTPError) and e.code in (403,429):blocked.add(host)
        if status!='hash_match':audit.extend(dict(source=url,anchor=r['anchor'],status=status) for r in rs)
        print('Document',len({a['source'] for a in audit}),'/',len(by_source),status,flush=True)
    return units,audit

def probe(data,inventory,units):
    import numpy as np
    import sklearn
    from sklearn.linear_model import LogisticRegression
    from sentence_transformers import SentenceTransformer
    rows=source_contexts(data,inventory,units)
    model=SentenceTransformer(MODEL,revision=REVISION,device='cpu',trust_remote_code=False)
    model.max_seq_length=256
    packet,_=compile_packet(data,inventory)
    predictions=[];summaries=[]
    for task in TASKS:
        strings=['passage: '+(r['target_hy']+' [SEP] ' if task=='stance' else '')+r['context'] for r in rows]
        features=model.encode(strings,batch_size=8,normalize_embeddings=True,show_progress_bar=False)
        vectors={r['statement_id']:v for r,v in zip(rows,features)}
        for regime in REGIMES:
            for held,train,test in folds(rows,regime):
                y=[r[task] for r in train];majority=sorted(Counter(y).items(),key=lambda z:(-z[1],z[0]))[0][0]
                for method in ('majority','e5_logreg','e5_balanced_logreg'):
                    if method=='majority' or len(set(y))==1: pred=[majority]*len(test)
                    else:
                        est=LogisticRegression(C=1,max_iter=1500,random_state=42,class_weight='balanced' if method=='e5_balanced_logreg' else None)
                        est.fit(np.stack([vectors[r['statement_id']] for r in train]),y)
                        pred=est.predict(np.stack([vectors[r['statement_id']] for r in test]))
                    predictions.extend(dict(task=task,regime=regime,method=method,fold=held,statement_id=r['statement_id'],expected=r[task],predicted=str(p),label_seen_in_train=r[task] in y) for r,p in zip(test,pred))
            for method in ('majority','e5_logreg','e5_balanced_logreg'):
                pp=[p for p in predictions if (p['task'],p['regime'],p['method'])==(task,regime,method)]
                if pp:summaries.append(dict(metrics([p['expected'] for p in pp],[p['predicted'] for p in pp],TASKS[task]),task=task,regime=regime,method=method,unseen_label_n=sum(not p['label_seen_in_train'] for p in pp)))
    return {'packet_id':packet['packet_id'],'model':MODEL,'revision':REVISION,'encoder_frozen':True,'max_sequence_length':256,
            'sklearn':sklearn.__version__,'contexts':[dict(statement_id=r['statement_id'],source=r['source'],locator=r['locator'],context_sha256=r['context_sha256']) for r in rows],
            'metrics':summaries,'predictions':predictions,
            'interpretation':'Exploratory frozen-encoder probe on hash-matched official documents; provisional AI labels, not independent human accuracy.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('dataset');p.add_argument('inventory');p.add_argument('output')
    p.add_argument('--baseline-only',action='store_true');a=p.parse_args()
    output=Path(a.output);output.mkdir(parents=True,exist_ok=True)
    data,inventory=read(a.dataset),read(a.inventory)
    units,audit=fetch(data,inventory);write(output/'retrieval-audit.json',audit)
    print('Matched',len(units),'/',len(data['rows']),flush=True)
    if len(units)<15 or len({u['source'] for u in units})<6:
        raise ValueError('Insufficient hash-matched source coverage; no model result')
    write(output/'matched-baselines.json',run(data,inventory,units))
    if not a.baseline_only:write(output/'transformer-probe.json',probe(data,inventory,units))
