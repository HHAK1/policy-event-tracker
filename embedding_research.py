"""Multilingual retrieval and dated candidate pairs; never infer stance or speaker."""
import argparse,csv,hashlib,json
from collections import defaultdict,Counter
from datetime import date
from pathlib import Path
from statistics import mean
from historical import load_history
from retrieval_benchmark import benchmark
from passage_retrieval import acquire,QUERIES

MODEL='intfloat/multilingual-e5-small'

def load_model():
    from huggingface_hub import HfApi
    from sentence_transformers import SentenceTransformer
    revision=HfApi().model_info(MODEL).sha
    model=SentenceTransformer(MODEL,revision=revision,device='cpu',trust_remote_code=False)
    model.max_seq_length=512
    return model,revision

def embed(model,texts,prefix):
    return model.encode([prefix+v for v in texts],normalize_embeddings=True,batch_size=16,show_progress_bar=False)

def summary_benchmark(rows,model):
    p=embed(model,[r['description'] for r in rows],'passage: ')
    q=embed(model,[r['description'] for r in rows],'query: ')
    scores=q@p.T;observations=[]
    for i,r in enumerate(rows):
        eligible=[j for j,s in enumerate(rows) if s['event_date']>r['event_date']]
        relevant={j for j in eligible if rows[j]['case_id']==r['case_id']}
        if not relevant:continue
        order=sorted(eligible,key=lambda j:(-float(scores[i,j]),rows[j]['id']))
        observations.append({'query_id':r['id'],'relevant_count':len(relevant),'recall_at_3':len(set(order[:3])&relevant)/len(relevant),'recall_at_5':len(set(order[:5])&relevant)/len(relevant),'reciprocal_rank':1/next(k for k,j in enumerate(order,1) if j in relevant)})
    return {'queries':len(observations),'mean_recall_at_3':mean(x['recall_at_3'] for x in observations),'mean_recall_at_5':mean(x['recall_at_5'] for x in observations),'mrr':mean(x['reciprocal_rank'] for x in observations),'per_query':observations}

def pick_documents(rows,limit):
    groups=defaultdict(list)
    for r in sorted(rows,key=lambda x:x['source']):
        groups[(r['language'],r['period'],r['office'])].append(r)
    picked=[]
    while len(picked)<limit and any(groups.values()):
        for key in sorted(groups):
            if groups[key] and len(picked)<limit:picked.append(groups[key].pop(0))
    return picked

def rank_passages(passages,scores,language,k=10):
    eligible=[i for i,r in enumerate(passages) if r['language']==language]
    ranked=sorted(eligible,key=lambda i:(-float(scores[i]),passages[i]['source'],passages[i]['locator']))
    # Avoid a single long document monopolizing the candidate pool.
    seen=Counter();out=[]
    for i in ranked:
        doc=passages[i]['document_id']
        if seen[doc]>=2:continue
        seen[doc]+=1;out.append(i)
        if len(out)==k:break
    return out

def pair_candidates(passages,indices,vectors,topic,limit=6):
    from itertools import combinations
    options=[]
    for i,j in combinations(sorted(set(indices)),2):
        a,b=passages[i],passages[j]
        if a['language']!=b['language'] or a['document_id']==b['document_id']:continue
        delta=(date.fromisoformat(b['publication_date'])-date.fromisoformat(a['publication_date'])).days
        if abs(delta)<30:continue
        if delta<0:i0,j0=j,i
        else:i0,j0=i,j
        score=float(vectors[i0]@vectors[j0])
        options.append((score,i0,j0,abs(delta)))
    options.sort(key=lambda x:(-x[0],passages[x[1]]['source'],passages[x[2]]['source'],passages[x[1]]['locator'],passages[x[2]]['locator']))
    seen=set();out=[]
    for score,i,j,delta in options:
        a,b=passages[i],passages[j]
        key=(a['document_id'],b['document_id'])
        if key in seen:continue
        seen.add(key)
        row={'pair_id':hashlib.sha256((topic+'|'+a['source']+'|'+str(a['locator'])+'|'+b['source']+'|'+str(b['locator'])).encode()).hexdigest()[:20],'topic':topic,'language':a['language'],'days_apart':delta,'embedding_similarity':round(score,6)}
        for prefix,r in [('earlier',a),('later',b)]:
            for field in ('source','document_id','locator','publication_date','text_sha256','office'):
                row[prefix+'_'+field]=r[field]
        row.update(earlier_speaker='',later_speaker='',same_proposition='',earlier_stance='',later_stance='',relation='',review_notes='')
        out.append(row)
        if len(out)==limit:break
    return out

def write_csv(path,rows):
    if not rows:return
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def run(input_csv,out,limit):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    model,revision=load_model()
    history=load_history()
    diagnostic=benchmark(history)
    diagnostic['results']['multilingual_e5']=summary_benchmark(history,model)
    diagnostic.update(model=MODEL,model_revision=revision)
    (out/'benchmark.json').write_text(json.dumps(diagnostic,indent=2))
    print(json.dumps({k:{x:y for x,y in v.items() if x!='per_query'} for k,v in diagnostic['results'].items()}),flush=True)
    with open(input_csv,encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    passages,audit=acquire(pick_documents(rows,limit))
    if not passages:raise ValueError('No passages available')
    vectors=embed(model,[r['text'] for r in passages],'passage: ')
    candidates=[];pairs=[]
    for topic,queries in QUERIES.items():
        for qlang,query in queries.items():
            scores=(embed(model,[query],'query: ')@vectors.T)[0]
            for lang in ('hy','en'):
                indices=rank_passages(passages,scores,lang)
                for rank,i in enumerate(indices,1):
                    r=passages[i]
                    candidates.append(dict(**{k:v for k,v in r.items() if k!='text'},topic=topic,query_language=qlang,rank=rank,similarity=round(float(scores[i]),6),relevance='',speaker='',stance=''))
                # Same-language queries only for the dated pair pilot.
                if qlang==lang:pairs.extend(pair_candidates(passages,indices,vectors,topic))
    for name in ('a','b'):
        write_csv(out/('passage_reviewer_'+name+'.csv'),candidates)
        write_csv(out/('pair_reviewer_'+name+'.csv'),pairs)
    summary={'model':MODEL,'model_revision':revision,'indexed_documents':sum(x['status']=='indexed' for x in audit),'indexed_passages':len(passages),'candidate_passages':len(candidates),'candidate_pairs':len(pairs),'pairs_by_language':dict(Counter(r['language'] for r in pairs)),'reviewed_pairs':0,'status_counts':dict(Counter(r['status'] for r in audit))}
    (out/'summary.json').write_text(json.dumps(summary,indent=2));(out/'audit.json').write_text(json.dumps(audit,indent=2))
    print(json.dumps(summary),flush=True)
    if not pairs:raise ValueError('No eligible candidate pairs')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input_csv');p.add_argument('out');p.add_argument('--limit',type=int,default=60)
    a=p.parse_args()
    if not 1<=a.limit<=120:p.error('limit must be 1–120')
    run(a.input_csv,a.out,a.limit)
