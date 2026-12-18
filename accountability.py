"""V20: source-linked actor profiles, bilingual mention audit, evidence replay.

Profile evidence is a convenience join, never an inferred personal score.
Archive candidates are exact URL families; matching names are not speaker attribution.
"""
import argparse, json
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from corpus_atlas import corpus_fingerprint, inventory, normalized
from corpus_audit import url_family
from discourse_corpus import ALL_ENTITIES, ENTITY_RULES, entities, digest, load, save
from evidence_register import compile_register, derive

SCHEMA='apw-accountability-v1'
EXTRA_PEOPLE=[('badasyan','Rustam Badasyan','Ռուստամ Բադասյան','person'),
              ('ruben-sargsyan','Ruben Sargsyan','Ռուբեն Սարգսյան','person')]
EXTRA_ORGS=[('government','Government of Armenia','ՀՀ կառավարություն','institution'),
            ('border-commissions','Armenia and Azerbaijan border commissions','Հայաստանի և Ադրբեջանի սահմանազատման հանձնաժողովներ','institution')]
def names():
    return [dict(id=x[0],en=x[1],hy=x[2],kind=x[3],archive_rule=len(x)>4) for x in ALL_ENTITIES+EXTRA_PEOPLE+EXTRA_ORGS]

def replay_case(c, as_of):
    """Retrospective replay only: no original statement or future evidence before availability."""
    if as_of < max(c['date'],c['anchor']['document_date']):return None
    cutoff=min(as_of,c['cutoff'])
    visible=[e for e in c['evidence'] if e['source']['document_date']<=cutoff and (e['event_date'] is None or e['event_date']<=cutoff)]
    return dict(as_of=cutoff,assessment=derive(dict(c,cutoff=cutoff,evidence=visible)),evidence_count=len(visible))

def history(c):
    start=max(c['date'],c['anchor']['document_date'])
    days={start,c['cutoff']}|{max(e['source']['document_date'],e['event_date'] or e['source']['document_date'],start) for e in c['evidence']}
    if c['deadline']:
        days.add(c['deadline'])
        days.add((date.fromisoformat(c['deadline'])+timedelta(days=1)).isoformat())
    return [replay_case(c,d) for d in sorted(days) if start<=d<=c['cutoff']]

def compile_cases(base, additions):
    compiled=compile_register(additions)
    if compiled['snapshot_date']!=base['snapshot_date']:raise ValueError('Snapshot mismatch')
    old={x['id'] for x in base['cases']}
    if old & {x['id'] for x in compiled['cases']}:raise ValueError('Case ID overlap')
    cases=[]
    for c in sorted(base['cases']+compiled['cases'],key=lambda x:(x['date'],x['id'])):
        h=history(c)
        if not h or h[-1]['assessment']!=c['assessment']:raise ValueError('Replay mismatch')
        cases.append(dict(c,release='prior' if c['id'] in old else 'v20',history=h))
    return dict(cases=cases,counts=dict(total=len(cases),new=len(compiled['cases']),statuses=dict(Counter(c['assessment']['status'] for c in cases))),input_hashes=[base['input_sha256'],compiled['input_sha256']])

def archive_profiles(rows):
    # Reuse V18 metadata validation, but apply the expanded V19 name dictionary.
    inventory(rows)
    groups=defaultdict(list)
    for r in rows:
        groups[url_family(r['source'])].append(dict(source=r['source'],language=r['language'],year=int(r['publication_date'][:4]),date=r['publication_date'],office=r['office'],entities=entities(r['headline'][:400],r['language'])))
    profiles={x[0]:defaultdict(lambda:dict(matched=0,neighbors=Counter(),examples=[],paired=Counter(),discordant=[])) for x in ALL_ENTITIES if x[3]=='person'}
    denom=Counter(); paired_denom=Counter()
    for fam,eds in sorted(groups.items()):
        y,o=eds[0]['year'],eds[0]['office']
        by={e['language']:e for e in eds}
        for lang in ('all','en','hy'):
            chosen=[e for e in eds if lang=='all' or e['language']==lang]
            if not chosen:continue
            k=(y,o,lang);denom[k]+=1
            es=set().union(*(set(e['entities']) for e in chosen))
            for actor in es & profiles.keys():
                cell=profiles[actor][k];cell['matched']+=1
                containing=[e for e in chosen if actor in e['entities']]
                # Same-edition co-mentions only; each neighbor at most once per family.
                both=set().union(*(set(e['entities']) for e in containing))-{actor}
                cell['neighbors'].update(both)
                e=min(containing,key=lambda r:r['language'])
                cell['examples'].append(dict(source=e['source'],date=e['date'],language=e['language']))
        if set(by)=={'en','hy'}:
            k=(y,o,'all');paired_denom[k]+=1
            en,hy=(set(by[l]['entities']) for l in ('en','hy'))
            for actor in (en|hy)&profiles.keys():
                cell=profiles[actor][k]
                label='both' if actor in en&hy else 'en_only' if actor in en else 'hy_only'
                cell['paired'][label]+=1
                if label!='both':
                    cell['discordant'].append(dict(date=eds[0]['date'],state=label,en=by['en']['source'],hy=by['hy']['source']))
    cells=[dict(year=y,office=o,language=l,total=n,paired_total=paired_denom[(y,o,l)]) for (y,o,l),n in sorted(denom.items())]
    out={}
    for actor,record in profiles.items():
        out[actor]=[]
        for (y,o,l),v in sorted(record.items()):
            v['examples']=sorted(v['examples'],key=lambda e:(e['date'],e['source']),reverse=True)[:3]
            v['discordant']=sorted(v['discordant'],key=lambda e:(e['date'],e['en']),reverse=True)[:2]
            out[actor].append(dict(year=y,office=o,language=l,**v))
    return dict(editions=len(rows),families=len(groups),paired=sum(len(v)==2 for v in groups.values()),input_sha256=corpus_fingerprint(rows),cells=cells,profiles=out)

def compile_profile(rows, base, extra, packet, drafts, ledger, discourse):
    doc=compile_cases(base,extra)
    snd={x['statement_id']:dict(x,**drafts['drafts'][x['statement_id']]) for x in packet['items']}
    if set(snd)!=set(drafts['drafts']):raise ValueError('Draft corpus mismatch')
    mapping={a['en']:a for a in names()}
    actors={s['speaker'] for s in snd.values()}|{a for c in doc['cases'] for a in c['actors']}
    if not actors<=mapping.keys():raise ValueError('Unmapped attribution: '+str(actors-mapping.keys()))
    arc=archive_profiles(rows)
    people=[a for a in mapping.values() if a['kind']=='person' or a['en'] in actors]
    profiles={}
    for p in people:
        actor=p['en']; sid=p['id']
        cases=[c['id'] for c in doc['cases'] if actor in c['actors']]
        statements=sorted([x['statement_id'] for x in snd.values() if x['speaker']==actor],key=lambda k:(snd[k]['publication_date'],k))
        pairs=[x['id'] for x in ledger['pairs'] if x['a']['speaker']==actor]
        body=[dict(source=d['source'],date=d['publication_date'],language=d['language'],office=d['office'],contexts=sum(c['entity']==sid for c in d['contexts'])) for d in discourse['documents'] if d['status']=='extracted' and sid in d['body_entities']]
        profiles[sid]=dict(case_ids=cases,statement_ids=statements,pair_ids=pairs,body_documents=body)
    return dict(schema=SCHEMA,archive=arc,actors=people,entities=list(mapping.values()),profiles=profiles,cases=doc['cases'],counts=dict(**doc['counts'],profiles=len(profiles),statements=len(snd),pairs=len(ledger['pairs']),independent_reviews=0),statements=list(snd.values()),pairs=[dict(id=p['id'],a=p['a']['statement_id'],b=p['b']['statement_id'],relation=p['relation'],note=p['note']) for p in ledger['pairs']],input_hashes=doc['input_hashes'])

def retrieval(rows, packet, drafts):
    """Static known-source retrieval, not human-judged relevance or prospective evaluation."""
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn import __version__
    result={}
    for lang in ('en','hy'):
        docs=sorted((r for r in rows if r['language']==lang),key=lambda d:d['source'])
        fs=[url_family(d['source']) for d in docs]
        positions={f:i for i,f in enumerate(fs)}
        if len(positions)!=len(fs):raise ValueError('Duplicate same-language family')
        q=[dict(id=s['statement_id'],family=s['family'],date=s['publication_date'],query=drafts['drafts'][s['statement_id']]['paraphrase_'+lang],source=s['source']) for s in packet['items']]
        methods={}
        for name,kwargs in [('word',dict(analyzer='word',ngram_range=(1,2))),('char',dict(analyzer='char_wb',ngram_range=(3,5)))]:
            v=TfidfVectorizer(**kwargs,preprocessor=normalized,sublinear_tf=True,min_df=1,dtype=np.float64)
            x=v.fit_transform([d['headline'][:400] for d in docs]); scores=v.transform([s['query'] for s in q])@x.T
            ranks=[]; narrowed=[]; detail=[]
            for i,s in enumerate(q):
                ix=positions.get(s['family'])
                if ix is None:
                    detail.append(dict(**s,rank=None,indexed=False,top=[]));continue
                a=scores[i].toarray().ravel()
                order=np.argsort(-a,kind='stable')
                # A nonmatching (zero score) source is an abstention, never a lucky tie.
                rank=int(np.where(order==ix)[0][0])+1 if a[ix]>0 else None
                ranks.append(rank)
                subset=[int(j) for j in order if docs[int(j)]['office']==docs[ix]['office'] and docs[int(j)]['publication_date'][:4]==s['date'][:4]]
                narrow_rank=subset.index(ix)+1 if a[ix]>0 else None
                narrowed.append(narrow_rank)
                detail.append(dict(**s,rank=rank,narrowed_rank=narrow_rank,narrowed_candidates=len(subset),known_source=docs[ix]['source'],indexed=True,top=[dict(source=docs[int(j)]['source'],date=docs[int(j)]['publication_date'],score=round(float(a[j]),6)) for j in order[:3] if a[j]>0]))
            n=len(ranks)
            methods[name]=dict(queries=len(q),indexed=n,nonzero=sum(r is not None for r in ranks),hits={str(k):sum(r is not None and r<=k for r in ranks) for k in (1,5,10,50)},mrr=round(sum(1/r for r in ranks if r is not None)/n,6) if n else None,narrowed_hits={str(k):sum(r is not None and r<=k for r in narrowed) for k in (1,5,10,50)},narrowed_mrr=round(sum(1/r for r in narrowed if r is not None)/n,6) if n else None,details=detail)
        result[lang]=dict(candidates=len(docs),methods=methods)
    return dict(schema='apw-known-source-v1',sklearn=__version__,scope='static full archive; paraphrases from provisional source reading, same-language URL-family recovery, not semantic relevance; narrowed diagnostic uses known source office and year, not inferred',results=result)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('archive');parser.add_argument('output_dir');parser.add_argument('--additions',default='data/accountability_cases.json');parser.add_argument('--verify',action='store_true')
    a=parser.parse_args();out=Path(a.output_dir);rows=load(a.archive)
    data=lambda name:load(out/name)
    packet=data('armenian_review_packet.json');drafts=data('armenian_drafts.json')
    profiles=compile_profile(rows,data('evidence_register.json'),load(a.additions),packet,drafts,data('position_ledger.json'),data('discourse.json'))
    results=retrieval(rows,packet,drafts)
    for name,value in [('accountability.json',profiles),('known-source.json',results)]:
        path=out/name
        if a.verify:
            if load(path)!=value:raise ValueError('Nonreproducible: '+name)
        else:save(path,value)
    print('V20', 'verified' if a.verify else 'compiled',profiles['counts'], 'archive',profiles['archive']['editions'],profiles['archive']['families'])
    print('Known-source:',{l:{m:{k:r[k] for k in ('queries','indexed','nonzero','hits','mrr')} for m,r in x['methods'].items()} for l,x in results['results'].items()})
if __name__=='__main__':main()
