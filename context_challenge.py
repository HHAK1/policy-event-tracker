"""Crossed-premise falsification of political stance models (development only).

Each proposition is shown with its original anchor and with a topic-mismatched
source anchor, both positive and negative variants. Mismatched context labels
are *candidate* insufficient-evidence, not independently adjudicated.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import math
from armenian_ml import read,write,source_contexts,statement_id
from contrast_lab import compile_challenge,NLI_MODEL,NLI_REVISION
from controlled_nlp import MODEL,REVISION
from pair_review import digest

LABELS=('support','oppose','insufficient_context')
REGIMES=('document_held_out','speaker_held_out','target_held_out')
SUPERVISED=('majority','text_only','target_only','joint_char','e5_interaction')
NLI_MODELS={'mdeberta':(NLI_MODEL,NLI_REVISION),'minilm':('MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli','0a71e92a985b6e1ad1828cf67ce9c459639c1dca')}

def compile_design(data,inventory,spec,controls):
    challenge=compile_challenge(data,inventory,spec)
    meta={x['source']:x for x in inventory['rows']}
    pairs={p['statement_id']:p for p in challenge['pairs']}
    rows=controls['controls']
    if controls['schema']!='apw-cross-context-v1' or controls['origin']!='AI-assisted topic-mismatch construction; independent adjudication required':
        raise ValueError('Invalid crossed-context design')
    if set(rows)!=set(pairs) or set(rows.values())!=set(pairs):
        raise ValueError('Controls must be a one-to-one permutation of the anchors')
    examples=[]
    for sid,cid in sorted(rows.items()):
        a,b=pairs[sid],pairs[cid]
        if sid==cid or a['target_family']==b['target_family'] or meta[a['source']]['family']==meta[b['source']]['family']:
            raise ValueError('Control must not share original target or document family')
        for side,source in (('matched',a),('mismatch',b)):
            for v in a['variants']:
                examples.append(dict(id=v['id']+'-'+side,block_id=sid,premise_id=source['statement_id'],premise_source=source['source'],premise_date=source['date'],premise_speaker=source['speaker'],premise_anchor=source['anchor'],
                    premise_target_family=source['target_family'],target_family=a['target_family'],target_hy=v['target_hy'],target_en=v['target_en'],role=side,
                    expected=v['expected'] if side=='matched' else 'insufficient_context'))
    pack=dict(schema=controls['schema'],origin=controls['origin'],base_challenge=challenge['challenge_id'],examples=examples,reviewed=0)
    return dict(pack,packet_id=digest(pack))

def group_folds(design,contexts,regime):
    """Purge every context family/hash shared by test or training blocks.

    Each block contains two distinct source contexts. Holdout speaker/target is
    defined by the original target anchor; the same named speaker or target is
    also excluded as a distractor premise from training.
    """
    lookup={r['statement_id']:r for r in contexts}
    blocks=defaultdict(list)
    for r in design['examples']: blocks[r['block_id']].append(r)
    if set(lookup)!={r['premise_id'] for r in design['examples']}: raise ValueError('Require all frozen contexts')
    def key(r):
        return r['family'] if regime=='document_held_out' else r['speaker'] if regime=='speaker_held_out' else r['target_id']
    if regime not in REGIMES:raise ValueError('Unknown regime')
    def ctx(b): return {r['premise_id'] for r in blocks[b]}
    def families(ids):return {lookup[i]['family'] for i in ids}
    def hashes(ids):return {lookup[i]['context_sha256'] for i in ids}
    for held in sorted({key(lookup[b]) for b in blocks}):
        test={b for b in blocks if key(lookup[b])==held}
        held_ids=set().union(*(ctx(b) for b in test))
        blocked_families=families(held_ids);blocked_hashes=hashes(held_ids)
        train={b for b in blocks if b not in test and not families(ctx(b))&blocked_families and not hashes(ctx(b))&blocked_hashes and all(key(lookup[i])!=held for i in ctx(b))}
        if len(train)<2:continue
        yield dict(regime=regime,held_out=held,train_blocks=sorted(train),test_blocks=sorted(test))

def summarize(pred,design):
    examples={x['id']:x for x in design['examples']}
    groups=defaultdict(list); matrix=Counter()
    for p in pred:
        e=examples[p['id']];groups[e['block_id']].append(p);matrix[e['expected'],p['predicted']]+=1
    if not groups or any(len(v)!=4 for v in groups.values()):raise ValueError('Incomplete four-way blocks')
    n=len(pred);acc=sum(matrix[y,y] for y in LABELS)/n
    per={}
    for y in LABELS:
        support=sum(matrix[y,z] for z in LABELS);selected=sum(matrix[z,y] for z in LABELS);tp=matrix[y,y]
        recall=tp/support if support else 0;precision=tp/selected if selected else 0
        per[y]={'n':support,'recall':recall,'precision':precision,'f1':2*precision*recall/(precision+recall) if precision+recall else 0}
    def correct(p):return p['predicted']==examples[p['id']]['expected']
    original=sum(all(correct(x) for x in g if examples[x['id']]['role']=='matched') for g in groups.values())
    neutral=sum(all(correct(x) for x in g if examples[x['id']]['role']=='mismatch') for g in groups.values())
    both=sum(all(correct(x) for x in g) for g in groups.values())
    m=len(groups)
    return dict(n=n,blocks=m,accuracy=acc,macro_f1=sum(r['f1'] for r in per.values())/3,confusion=[[matrix[a,b] for b in LABELS] for a in LABELS],
        original_pair_accuracy=original/m,mismatch_pair_accuracy=neutral/m,full_block_accuracy=both/m,per_class=per,
        false_position_rate=1-per['insufficient_context']['recall'])

def nli_predict(examples,model_name,revision):
    import torch
    from transformers import AutoTokenizer,AutoModelForSequenceClassification
    tok=AutoTokenizer.from_pretrained(model_name,revision=revision,trust_remote_code=False)
    m=AutoModelForSequenceClassification.from_pretrained(model_name,revision=revision,trust_remote_code=False,use_safetensors=True).eval()
    labels={i:str(v).lower() for i,v in m.config.id2label.items()}
    mapping={'entailment':'support','contradiction':'oppose','neutral':'insufficient_context'}
    if set(labels.values())!=set(mapping):raise ValueError('Unexpected NLI label map')
    result={}
    with torch.inference_mode():
        for i in range(0,len(examples),4):
            chunk=examples[i:i+4]
            batch=tok([r['context'] for r in chunk],[r['target_hy'] for r in chunk],return_tensors='pt',padding=True,truncation='only_first',max_length=512)
            z=m(**batch).logits.softmax(-1)
            for r,p in zip(chunk,z):
                probs={mapping[labels[j]]:float(p[j]) for j in labels}
                result[r['id']]=dict(predicted=max(LABELS,key=probs.get),probabilities=probs)
    return result

def run(data,inventory,spec,controls,units,neural):
    import numpy as np
    from sklearn.pipeline import make_pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    design=compile_design(data,inventory,spec,controls)
    ids={r['premise_id'] for r in design['examples']}
    rows={r['statement_id']:r for r in source_contexts(data,inventory,units) if r['statement_id'] in ids}
    if set(rows)!=ids:raise ValueError('Missing source contexts; no mixed-sample comparison')
    ctx=[{k:r[k] for k in ('statement_id','source','context_sha256','locator','family','speaker','target_id','publication_date')} for r in rows.values()]
    examples=[dict(r,context=rows[r['premise_id']]['context']) for r in design['examples']]
    methods=list(SUPERVISED if neural else SUPERVISED[:-1]); vectors={}
    if neural:
        from sentence_transformers import SentenceTransformer
        model=SentenceTransformer(MODEL,revision=REVISION,device='cpu',trust_remote_code=False);model.max_seq_length=256
        a=model.encode(['passage: '+r['context'] for r in examples],normalize_embeddings=True)
        b=model.encode(['query: '+r['target_hy'] for r in examples],normalize_embeddings=True)
        vectors=dict(zip([r['id'] for r in examples],np.concatenate([a,b,a*b,abs(a-b)],axis=1)))
    predictions=[];manifest=[]
    for regime in REGIMES:
        for fold in group_folds(design,ctx,regime):
            manifest.append(fold);tr=[r for r in examples if r['block_id'] in fold['train_blocks']];te=[r for r in examples if r['block_id'] in fold['test_blocks']]
            y=[r['expected'] for r in tr]
            for method in methods:
                if method=='majority':pred=['insufficient_context']*len(te)
                elif method=='e5_interaction':
                    est=LogisticRegression(C=1,random_state=42,max_iter=1500,class_weight='balanced')
                    pred=est.fit(np.stack([vectors[r['id']] for r in tr]),y).predict(np.stack([vectors[r['id']] for r in te]))
                else:
                    def feature(r):return r['context'] if method=='text_only' else r['target_hy'] if method=='target_only' else r['target_hy']+' [SEP] '+r['context']
                    est=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(3,5),sublinear_tf=True,max_features=6000),LogisticRegression(C=1,random_state=42,max_iter=1500,class_weight='balanced'))
                    pred=est.fit([feature(r) for r in tr],y).predict([feature(r) for r in te])
                predictions.extend(dict(regime=regime,fold=fold['held_out'],method=method,id=r['id'],predicted=str(p)) for r,p in zip(te,pred))
    if neural:
        for method,(model,revision) in NLI_MODELS.items():
            results=nli_predict(examples,model,revision)
            predictions.extend(dict(regime='zero_shot',fold='none',method=method,id=k,**v) for k,v in results.items())
    return dict(schema='apw-cross-results-v1',packet_id=design['packet_id'],contexts=ctx,folds=manifest,models=methods,nli_models={k:list(v) for k,v in NLI_MODELS.items()} if neural else {},predictions=predictions,
        metrics=[dict(regime=g,method=m,**summarize([p for p in predictions if p['regime']==g and p['method']==m],design)) for g,m in sorted({(p['regime'],p['method']) for p in predictions})])

def validate_report(data,inventory,spec,controls,report,matched):
    d=compile_design(data,inventory,spec,controls);byid={r['id']:r for r in d['examples']}
    if report['schema']!='apw-cross-results-v1' or report['packet_id']!=d['packet_id'] or report['models']!=list(SUPERVISED) or report['nli_models']!={k:list(v) for k,v in NLI_MODELS.items()}:
        raise ValueError('Wrong report or model versions')
    ref={p['statement_id']:p for p in matched['contexts']}
    for r in report['contexts']:
        if any(r[k]!=ref[r['statement_id']][k] for k in ('context_sha256','source','family','speaker','target_id','locator','publication_date')):raise ValueError('Context differs from frozen source')
    if len(report['contexts'])!=len({x['statement_id'] for x in report['contexts']}):raise ValueError('Duplicate context')
    folds=[f for g in REGIMES for f in group_folds(d,report['contexts'],g)]
    if folds!=report['folds']:raise ValueError('Inconsistent leakage-control folds')
    expected={(f['regime'],f['held_out'],m,x['id']) for f in folds for m in SUPERVISED for x in d['examples'] if x['block_id'] in f['test_blocks']}
    expected|={('zero_shot','none',m,x['id']) for m in NLI_MODELS for x in d['examples']}
    seen=set()
    for p in report['predictions']:
        k=(p['regime'],p['fold'],p['method'],p['id'])
        if k not in expected or k in seen or p['predicted'] not in LABELS:raise ValueError('Invalid prediction')
        seen.add(k)
        if p['method'] in NLI_MODELS:
            probs=p['probabilities']
            if set(probs)!=set(LABELS) or any(not math.isfinite(x) or not 0<=x<=1 for x in probs.values()) or abs(sum(probs.values())-1)>1e-5 or p['predicted']!=max(LABELS,key=probs.get):raise ValueError('Invalid confidence')
    if seen!=expected:raise ValueError('Incomplete predictions')
    metrics=[]
    for g,m in sorted({(p['regime'],p['method']) for p in report['predictions']}):
        pp=[p for p in report['predictions'] if (p['regime'],p['method'])==(g,m)];s=summarize(pp,d)
        if m in ('majority','text_only','target_only') and s['full_block_accuracy']!=0:raise ValueError('Impossible shortcut-control success')
        metrics.append(dict(regime=g,method=m,**s))
    # Recompute, do not trust claimed scores; compare exact counts and tolerant floats.
    existing={(r['regime'],r['method']):r for r in report['metrics']}
    if len(existing)!=len(metrics):raise ValueError('Wrong metric rows')
    for s in metrics:
        r=existing[s['regime'],s['method']]
        for k in s:
            if k=='macro_f1':
                if abs(s[k]-r[k])>1e-12:raise ValueError('Wrong macro F1')
            elif s[k]!=r[k]:raise ValueError('Metric mismatch')
    return dict(design=d,labels=list(LABELS),metrics=metrics,folds=folds,predictions=report['predictions'],models=report['nli_models'])

if __name__=='__main__':
    from armenian_transformer import fetch
    p=argparse.ArgumentParser(description=__doc__)
    for a in ('dataset','inventory','spec','controls','output'):p.add_argument(a)
    p.add_argument('--units');p.add_argument('--neural',action='store_true');a=p.parse_args()
    d,i,s,c=map(read,(a.dataset,a.inventory,a.spec,a.controls));out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    if a.units:units=read(a.units)
    else:
        selected={x['statement_id'] for x in s['items']};sub=dict(d,rows=[r for r in d['rows'] if statement_id(r) in selected])
        units,audit=fetch(sub,i);write(out/'retrieval-audit.json',audit)
    write(out/'cross-classical.json',run(d,i,s,c,units,False))
    if a.neural:write(out/'cross-neural.json',run(d,i,s,c,units,True))
