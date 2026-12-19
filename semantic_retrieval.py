"""V21 matched-candidate body retrieval. Source text stays in runner memory."""
import argparse, hashlib, json, time, random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from corpus_audit import url_family
from corpus_atlas import normalized, corpus_fingerprint, inventory
from discourse_corpus import extract_strict, read_article, digest, load, save, entities
from bulk_collect import HOSTS, AGENT, robots_policy

MODEL='intfloat/multilingual-e5-small'
REVISION='614241f622f53c4eeff9890bdc4f31cfecc418b3'
SEED=21019
METHODS=('anchor_word','anchor_char','body_char','anchor_e5','body_e5')
def select(archive,packet,drafts,prior):
    inventory(archive)
    groups=defaultdict(list)
    for r in archive:groups[url_family(r['source'])].append(r)
    wanted={r['family'] for r in packet['items']}
    if not wanted<=groups.keys():raise ValueError('Missing known source')
    excluded=set(prior)
    selected=set(wanted); pairs=[];rng=random.Random(SEED)
    for f in sorted(wanted):
        t=groups[f][0]
        candidates=sorted(g for g,rs in groups.items() if g not in wanted|excluded|selected and len(rs)==2 and rs[0]['office']==t['office'] and rs[0]['section']==t['section'] and rs[0]['publication_date'][:4]==t['publication_date'][:4])
        if candidates:
            g=rng.choice(candidates);selected.add(g);pairs.append({'known':f,'distractor':g})
    rows=[]
    # Known documents first, matched distractors second. Each exact URL only once.
    for family in sorted(selected,key=lambda f:(f not in wanted,f)):
        for r in sorted(groups[family],key=lambda r:r['language']):
            rows.append(dict(source=r['source'],family=family,lang=r['language'],office=r['office'],date=r['publication_date'],section=r['section'],role='known_source' if family in wanted else 'distractor',anchor_sha256=hashlib.sha256(r['headline'][:400].encode()).hexdigest()))
    queries=[dict(id=r['statement_id'],family=r['family'],date=r['publication_date'],en=drafts['drafts'][r['statement_id']]['paraphrase_en'],hy=drafts['drafts'][r['statement_id']]['paraphrase_hy']) for r in packet['items']]
    value=dict(schema='apw-semantic-v21',seed=SEED,archive_sha256=corpus_fingerprint(archive),input_packet=packet['packet_id'],excluded_distractor_families=sorted(excluded),pairs=pairs,rows=rows,queries=queries)
    return dict(value,packet_id=digest(value))
def validate_packet(p):
    if p['schema'] not in ('apw-semantic-v21','apw-semantic-expanded-v1') or p['packet_id']!=digest({k:v for k,v in p.items() if k!='packet_id'}):raise ValueError('Packet hash mismatch')
    if len(p['rows'])>(180 if p['schema']=='apw-semantic-expanded-v1' else 100) or len({r['source'] for r in p['rows']})!=len(p['rows']):raise ValueError('Request budget or duplication')
    known={q['family'] for q in p['queries']}
    if len({q['id'] for q in p['queries']})!=len(p['queries']):raise ValueError('Duplicate query')
    for r in p['rows']:
        if url_family(r['source'])!=r['family'] or not r['source'].startswith('https://'+HOSTS[r['office']]+'/'):raise ValueError('Bad source')
        if (r['role']=='known_source')!=(r['family'] in known):raise ValueError('Role mismatch')
        if r['role']=='distractor' and r['family'] in p['excluded_distractor_families']:raise ValueError('Previously sampled distractor')
    return True
def acquire(p,archive):
    validate_packet(p)
    lookup={r['source']:r for r in archive};policies={};blocked=set();docs=[];audit=[];seen=set()
    for r in p['rows']:
        source=r['source'];office=r['office'];a=lookup[source]['headline'][:400]
        if hashlib.sha256(a.encode()).hexdigest()!=r['anchor_sha256']:raise ValueError('Anchor changed')
        rec=dict(r)
        if office in blocked:rec.update(status='host_blocked')
        else:
            try:
                if office not in policies:policies[office]=robots_policy('https://'+HOSTS[office])
                pol=policies[office]
                if not pol.can_fetch(AGENT,source):rec.update(status='robots_disallowed')
                else:
                    time.sleep(max(2,pol.crawl_delay(AGENT) or 0,pol.crawl_delay('*') or 0))
                    parts=extract_strict(read_article(source))
                    if not parts:rec.update(status='no_article_container')
                    else:
                        h=hashlib.sha256('\n'.join(parts).encode()).hexdigest()
                        if (r['lang'],h) in seen:rec.update(status='duplicate_body',body_sha256=h)
                        else:
                            seen.add((r['lang'],h));rec.update(status='retained',body_sha256=h,paragraphs=len(parts),characters=sum(map(len,parts)),retrieved_at=datetime.now(timezone.utc).isoformat())
                            docs.append(dict(rec,anchor=a,parts=parts))
            except (OSError,ValueError) as e:
                rec.update(status='error',error_type=type(e).__name__)
                if isinstance(e,HTTPError):
                    rec['http_status']=e.code
                    if e.code in (403,429):blocked.add(office)
                if office not in policies:blocked.add(office)
        audit.append(rec)
        if len(audit)%8==0 or len(audit)==len(p['rows']):print('acquisition',len(audit),len(p['rows']),dict(Counter(x['status'] for x in audit)),flush=True)
    return docs,audit
def chunks(parts,limit=900):
    # Nonoverlapping word-preserving chunks inside each retained paragraph.
    out=[]
    for i,part in enumerate(parts,1):
        buf=[];n=0;j=1
        for word in part.split():
            if buf and n+1+len(word)>limit:
                out.append((i,j,' '.join(buf)));buf=[];n=0;j+=1
            buf.append(word);n+=1+len(word)
        if buf:out.append((i,j,' '.join(buf)))
    return out
def metric(ranks):
    n=len(ranks)
    return dict(evaluated=n,hits={str(k):sum(r is not None and r<=k for r in ranks) for k in (1,3,5,10)},mrr=round(sum(1/r for r in ranks if r is not None)/n,6) if n else None)
def rank_scores(scores,docs,query,locations=None,lexical=True):
    import numpy as np
    # Deterministic order, no zero similarity lexical 'hits'.
    order=sorted(range(len(docs)),key=lambda i:(-float(scores[i]),docs[i]['source']))
    match=next((i for i in order if docs[i]['family']==query['family']),None)
    rank=order.index(match)+1 if match is not None and (not lexical or scores[match]>0) else None
    top=[]
    for i in order[:3]:
        if lexical and scores[i]<=0:continue
        row=dict(source=docs[i]['source'],family=docs[i]['family'],score=round(float(scores[i]),6))
        if locations is not None:row.update(paragraph=locations[i][0],chunk=locations[i][1])
        top.append(row)
    return dict(rank=rank,top=top)
def benchmark(p,docs,model=None):
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn import __version__
    result={}
    for lang in ('en','hy'):
        d=sorted([r for r in docs if r['lang']==lang],key=lambda r:r['source'])
        by={r['family']:r for r in d}
        q=[r for r in p['queries'] if r['family'] in by]
        if not d or not q:
            result[lang]=dict(candidates=len(d),queries=len(p['queries']),eligible=len(q),methods={});continue
        anchors=[x['anchor'] for x in d];passages=[];owners=[];loc=[]
        for i,r in enumerate(d):
            for a,b,t in chunks(r['parts']):passages.append(t);owners.append(i);loc.append((a,b))
        per={};queries=[x[lang] for x in q]
        def aggregate(scores):
            values=np.full((len(q),len(d)),-np.inf);where=np.zeros((len(q),len(d)),dtype=int)
            for k,owner in enumerate(owners):
                mask=scores[:,k]>values[:,owner];values[mask,owner]=scores[mask,k];where[mask,owner]=k
            return values,where
        def add(name,scores,body,lexical):
            if body:scores,where=aggregate(scores)
            details=[]
            for i,qr in enumerate(q):
                best=[loc[j] for j in where[i]] if body else None
                details.append(dict(id=qr['id'],family=qr['family'],source=by[qr['family']]['source'],**rank_scores(scores[i],d,qr,best,lexical)))
            per[name]=dict(**metric([x['rank'] for x in details]),details=details)
        for name,an,ngr,body in [('anchor_word','word',(1,2),False),('anchor_char','char_wb',(3,5),False),('body_char','char_wb',(3,5),True)]:
            v=TfidfVectorizer(analyzer=an,ngram_range=ngr,preprocessor=normalized,sublinear_tf=True,min_df=1,dtype=np.float32)
            x=v.fit_transform(passages if body else anchors)
            add(name,(v.transform(queries)@x.T).toarray(),body,True)
        if model is not None:
            query_embeddings=model.encode(['query: '+x for x in queries],normalize_embeddings=True,batch_size=24,show_progress_bar=False)
            for name,body in [('anchor_e5',False),('body_e5',True)]:
                x=model.encode(['passage: '+x for x in (passages if body else anchors)],normalize_embeddings=True,batch_size=24,show_progress_bar=False)
                add(name,query_embeddings@x.T,body,False)
        result[lang]=dict(candidates=len(d),queries=len(p['queries']),eligible=len(q),chunks=len(passages),paragraphs=sum(len(r['parts']) for r in d),methods=per,excluded_queries=[r['id'] for r in p['queries'] if r['family'] not in by])
        print('benchmark',lang,{k:{x:y for x,y in v.items() if x!='details'} for k,v in per.items()},flush=True)
    return dict(sklearn=__version__,languages=result)
def verify_report(p,r):
    validate_packet(p)
    if r['packet_id']!=p['packet_id'] or r['model']!=MODEL or r['revision']!=REVISION:raise ValueError('Provenance mismatch')
    ars={x['source']:x for x in r['audit']}; expected={x['source']:x for x in p['rows']}
    if len(ars)!=len(r['audit']) or set(ars)!=set(expected):raise ValueError('Acquisition mismatch')
    for source,x in ars.items():
        if any(x[k]!=expected[source][k] for k in expected[source]):raise ValueError('Altered source metadata')
        if x['status']=='retained' and (not x['paragraphs'] or len(x['body_sha256'])!=64 or x['characters']<200):raise ValueError('Invalid source body')
        if 'parts' in x or 'anchor' in x:raise ValueError('Raw text export')
    for lang,result in r['languages'].items():
        retained={x['family']:x for x in ars.values() if x['lang']==lang and x['status']=='retained'}
        queried={x['id']:x for x in p['queries'] if x['family'] in retained}
        if result['candidates']!=len(retained) or result['eligible']!=len(queried):raise ValueError('Candidate coverage mismatch')
        if queried and set(result['methods'])!=set(METHODS):raise ValueError('Missing model')
        for method,m in result['methods'].items():
            if len(m['details'])!=len(queried) or {x['id'] for x in m['details']}!=set(queried):raise ValueError('Query mismatch')
            for x in m['details']:
                if x['source']!=retained[queried[x['id']]['family']]['source'] or x['family']!=queried[x['id']]['family'] or (x['rank'] is not None and not 1<=x['rank']<=len(retained)):raise ValueError('Rank mismatch')
                if any(t['family'] not in retained or t['source']!=retained[t['family']]['source'] for t in x['top']):raise ValueError('Out-of-pool result')
                if method.startswith('body') and any(not 1<=t['paragraph']<=retained[t['family']]['paragraphs'] or t['chunk']<1 for t in x['top']):raise ValueError('Locator invalid')
            if metric([x['rank'] for x in m['details']])!={k:v for k,v in m.items() if k!='details'}:raise ValueError('Metrics fail reconciliation')
    return True
def run(p,archive,out):
    docs,audit=acquire(p,archive)
    from sentence_transformers import SentenceTransformer
    import torch
    torch.set_num_threads(2)
    model=SentenceTransformer(MODEL,revision=REVISION,device='cpu',trust_remote_code=False)
    model.max_seq_length=512
    report=dict(packet_id=p['packet_id'],model=MODEL,revision=REVISION,audit=audit,**benchmark(p,docs,model))
    verify_report(p,report);save(out,report)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mode',choices=['run','verify']);a.add_argument('packet');a.add_argument('archive_or_report');a.add_argument('output',nargs='?');x=a.parse_args();p=load(x.packet)
    if x.mode=='run':run(p,load(x.archive_or_report),x.output)
    else:verify_report(p,load(x.archive_or_report));print('Semantic retrieval audit verified')
