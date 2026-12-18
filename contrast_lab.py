"""Scoped proposition contrast: same original context, opposite normative hypothesis.

The contrast is constructed from provisional source coding, not a new historical quote.
Group folds before expansion, so neither variant nor shared source crosses folds.
"""
import argparse
from collections import defaultdict, Counter
from pathlib import Path
from armenian_ml import read, write, compile_packet, source_contexts, folds, statement_id, validate
from controlled_nlp import MODEL, REVISION
from pair_review import digest

NLI_MODEL='MoritzLaurer/mDeBERTa-v3-base-mnli-xnli'
NLI_REVISION='704310ca0bb8eb15bca150fc1e11083cd423dd02'
REGIMES=('document_held_out','speaker_held_out','target_held_out')
LABELS=('support','oppose')
METHODS=('constant','text_only','target_only','joint_char','e5_joint','e5_interaction','nli_zero_shot')

def compile_challenge(data,inventory,spec):
    validate(data,inventory)
    if spec['schema']!='apw-contrast-v1': raise ValueError('Bad contrast schema')
    byid={statement_id(r):r for r in data['rows']}
    packet,_=compile_packet(data,inventory); bymeta={r['statement_id']:r for r in packet['items']}
    seen=set(); pairs=[]
    for item in spec['items']:
        sid=item['statement_id']; r=byid[sid]
        if sid in seen or r['stance'] not in LABELS or r['speech_act']!='normative_position' or item['target_family']!=r['target_id'] or item['scope']!=r['scope']:
            raise ValueError('Invalid or nonbinary normative anchor')
        seen.add(sid)
        hy,en=item['proposition_hy'],item['proposition_en']
        if not hy.strip() or not en.strip(): raise ValueError('Missing proposition')
        pairs.append(dict(item,source=r['source'],anchor=r['anchor'],speaker=r['speaker'],date=bymeta[sid]['publication_date'],
            variants=[dict(id=sid+'-affirm',target_hy='Պետք է '+hy+'։',target_en='Should '+en+'.',expected=r['stance']),
            dict(id=sid+'-negate',target_hy='Չպետք է '+hy+'։',target_en='Should not '+en+'.',expected=LABELS[1-LABELS.index(r['stance'])])]))
    result=dict(schema=spec['schema'],origin=spec['origin'],pilot_packet_id=packet['packet_id'],pairs=pairs,independent_reviews=0)
    return dict(result,challenge_id=digest(result))

def expand(rows,challenge):
    pairs={r['statement_id']:r for r in challenge['pairs']}
    return [dict(r,**v) for r in rows if r['statement_id'] in pairs for v in pairs[r['statement_id']]['variants']]

def summarize(pred):
    groups=defaultdict(list)
    for p in pred: groups[p['statement_id']].append(p)
    if not groups or any(len(v)!=2 or {p['expected'] for p in v}!=set(LABELS) for v in groups.values()): raise ValueError('Incomplete contrast pairs')
    n=len(pred); correct=sum(p['expected']==p['predicted'] for p in pred)
    covered=sum(p['predicted'] in LABELS for p in pred)
    return dict(n=n,pairs=len(groups),accuracy=correct/n,coverage=covered/n,
        selective_accuracy=correct/covered if covered else None,
        pair_accuracy=sum(all(p['expected']==p['predicted'] for p in v) for v in groups.values())/len(groups),
        flip_rate=sum({p['predicted'] for p in v}==set(LABELS) for v in groups.values())/len(groups),
        confusion=[[sum(p['expected']==a and p['predicted']==b for p in pred) for b in (*LABELS,'abstain')] for a in LABELS])

def nli_predict(examples):
    import torch
    from transformers import AutoTokenizer,AutoModelForSequenceClassification
    tok=AutoTokenizer.from_pretrained(NLI_MODEL,revision=NLI_REVISION,trust_remote_code=False)
    model=AutoModelForSequenceClassification.from_pretrained(NLI_MODEL,revision=NLI_REVISION,trust_remote_code=False,use_safetensors=True).eval()
    labels={i:str(v).lower() for i,v in model.config.id2label.items()}
    mapping={'entailment':'support','contradiction':'oppose','neutral':'abstain'}
    if set(labels.values())!=set(mapping): raise ValueError('Unexpected NLI label map')
    result={}
    with torch.inference_mode():
        for i in range(0,len(examples),4):
            chunk=examples[i:i+4]
            batch=tok([r['context'] for r in chunk],[r['target_hy'] for r in chunk],return_tensors='pt',padding=True,truncation='only_first',max_length=512)
            z=model(**batch).logits.softmax(-1)
            for r,p in zip(chunk,z): result[r['id']]=mapping[labels[int(p.argmax())]]
    return result

def run(data,inventory,spec,units,neural=False):
    import numpy as np
    from sklearn.pipeline import make_pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    challenge=compile_challenge(data,inventory,spec)
    ids={p['statement_id'] for p in challenge['pairs']}
    rows=[r for r in source_contexts(data,inventory,units) if r['statement_id'] in ids]
    if len(rows)<12 or len({r['speaker'] for r in rows})<3: raise ValueError('Insufficient contrast coverage')
    examples=expand(rows,challenge); models=METHODS if neural else METHODS[:4]
    vectors={}; interaction={}; inference={}
    if neural:
        from sentence_transformers import SentenceTransformer
        model=SentenceTransformer(MODEL,revision=REVISION,device='cpu',trust_remote_code=False)
        model.max_seq_length=256
        joint=model.encode(['passage: '+r['target_hy']+' [SEP] '+r['context'] for r in examples],normalize_embeddings=True)
        a=model.encode(['passage: '+r['context'] for r in examples],normalize_embeddings=True)
        b=model.encode(['query: '+r['target_hy'] for r in examples],normalize_embeddings=True)
        vectors=dict(zip([r['id'] for r in examples],joint))
        interaction=dict(zip([r['id'] for r in examples],np.concatenate([a,b,a*b,abs(a-b)],axis=1)))
        inference=nli_predict(examples)
    predictions=[]; manifest=[]
    for regime in REGIMES:
        for held,train,test in folds(rows,regime):
            manifest.append(dict(regime=regime,held_out=held,train_ids=sorted(r['statement_id'] for r in train),test_ids=sorted(r['statement_id'] for r in test)))
            tr,te=expand(train,challenge),expand(test,challenge)
            y=[r['expected'] for r in tr]
            for method in models:
                if method=='constant': pred=['support']*len(te)
                elif method=='nli_zero_shot': pred=[inference[r['id']] for r in te]
                elif method.startswith('e5_'):
                    v=vectors if method=='e5_joint' else interaction
                    est=LogisticRegression(C=1,random_state=42,max_iter=1500)
                    pred=est.fit(np.stack([v[r['id']] for r in tr]),y).predict(np.stack([v[r['id']] for r in te]))
                else:
                    def feature(r): return r['context'] if method=='text_only' else r['target_hy'] if method=='target_only' else r['target_hy']+' [SEP] '+r['context']
                    est=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(3,5),sublinear_tf=True,max_features=6000),LogisticRegression(C=1,random_state=42,max_iter=1500))
                    pred=est.fit([feature(r) for r in tr],y).predict([feature(r) for r in te])
                predictions.extend(dict(regime=regime,fold=held,method=method,statement_id=r['statement_id'],variant_id=r['id'],expected=r['expected'],predicted=str(p)) for r,p in zip(te,pred))
    return dict(challenge_id=challenge['challenge_id'],source_mode=rows[0]['source_mode'],models=list(models),encoder=dict(model=MODEL,revision=REVISION),nli=dict(model=NLI_MODEL,revision=NLI_REVISION,neutral='abstain'),contexts=[{k:r[k] for k in ('statement_id','source','context_sha256','locator','family','speaker','target_id','publication_date')} for r in rows],
        folds=manifest,predictions=predictions,metrics=[dict(regime=g,method=m,**summarize([p for p in predictions if p['regime']==g and p['method']==m])) for g in REGIMES for m in models],
        interpretation='Constructed binary stress test on provisional labels; not representative stance or NLI accuracy.')

if __name__=='__main__':
    from armenian_transformer import fetch
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('dataset');p.add_argument('inventory');p.add_argument('spec');p.add_argument('output');p.add_argument('--units');p.add_argument('--neural',action='store_true'); a=p.parse_args()
    d,i,s=read(a.dataset),read(a.inventory),read(a.spec);out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    if a.units: units=read(a.units)
    else:
        selected={x['statement_id'] for x in s['items']}; sub=dict(d,rows=[r for r in d['rows'] if statement_id(r) in selected])
        units,audit=fetch(sub,i);write(out/'retrieval-audit.json',audit)
    write(out/'contrast-classical.json',run(d,i,s,units))
    if a.neural:write(out/'contrast-neural.json',run(d,i,s,units,neural=True))
