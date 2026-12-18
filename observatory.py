"""Generate source-date histories and an actual-case evidence retrieval audit.

No generated political claims, synthetic relevance, actor score, or train/test labels.
The search task uses case-linked documentary metadata, not full source text.
"""
from collections import Counter,defaultdict
from datetime import date,timedelta
from math import log,sqrt
import re
from urllib.parse import urlsplit,unquote
from evidence_register import derive,day
from pair_review import digest

def known_date(e):return max(e['source']['document_date'],e['event_date'] or e['source']['document_date'])
def view_at(case,cutoff):
    """Retrospective document-date view; known dates are proxies, not observed ingestion."""
    day(cutoff)
    start=max(case['date'],case['anchor']['document_date'])
    if cutoff<start:return None
    t=min(cutoff,case['cutoff'])
    visible=[];effective=[];pending=[]
    for i,e in enumerate(case['evidence']):
        if e['source']['document_date']>t:continue
        # A prospective legal rule is documentable when published, but not effective yet.
        if e['relation']=='legal_effect' and e['event_date']>t:
            visible.append(i);pending.append(i);effective.append(dict(e,relation='progress'));continue
        if known_date(e)>t:continue
        visible.append(i);effective.append(e)
    a=derive(dict(case,cutoff=t,evidence=effective))
    return dict(as_of=t,visible_indices=visible,pending_legal_indices=pending,assessment=a)

def compile_histories(register):
    rows=[]
    for c in register['cases']:
        dates={max(c['date'],c['anchor']['document_date']),c['cutoff']}
        for e in c['evidence']:
            dates.add(known_date(e))
            if e['relation']=='legal_effect':dates.add(e['source']['document_date'])
        if c['deadline']:
            dates.add((day(c['deadline'])+timedelta(days=1)).isoformat())
        points=[]
        for d in sorted(dates):
            if d>c['cutoff']:continue
            v=view_at(c,d)
            if v:points.append(v)
        if points[-1]['assessment']!=c['assessment']:raise ValueError('History does not reproduce terminal assessment')
        rows.append(dict(case_id=c['id'],start=max(c['date'],c['anchor']['document_date']),cutoff=c['cutoff'],points=points))
    return rows

def terms(s):return re.findall(r'[^\W_]+',s.casefold(),re.UNICODE)
def grams(s):
    s=' '.join(terms(s));return [s[i:i+3] for i in range(len(s)-2)]
def bm25(query,docs):
    ds=[Counter(terms(s)) for s in docs];n=len(ds);avg=sum(sum(d.values()) for d in ds)/n or 1
    df=Counter(k for d in ds for k in d)
    return [sum(log(1+(n-df[k]+.5)/(df[k]+.5))*d[k]*2.2/(d[k]+1.2*(.25+.75*sum(d.values())/avg)) for k in set(terms(query)) if d[k]) for d in ds]
def char_cosine(query,docs):
    ds=[Counter(grams(s)) for s in docs];q=Counter(grams(query));n=len(ds);df=Counter(k for d in ds for k in d)
    def weighted(d):return {k:(1+log(v))*(1+log((n+1)/(df[k]+1))) for k,v in d.items()}
    w=weighted(q);norm=sqrt(sum(v*v for v in w.values())) or 1
    out=[]
    for d in ds:
        z=weighted(d);out.append(sum(v*z.get(k,0) for k,v in w.items())/(norm*(sqrt(sum(v*v for v in z.values())) or 1)))
    return out

def compile_retrieval(register):
    # Unique URLs. A source may appear in multiple cases; source date is consistent
    # only if known for that particular source. Reject rather than backdate.
    docs={};links={}
    for c in register['cases']:
        links[c['id']]={}
        for e in c['evidence']:
            s=e['source'];u=s['url'];ident=digest(u)[:20]
            doc=docs.setdefault(u,dict(id=ident,url=u,publisher=s['publisher'],document_date=s['document_date'],locators=[]))
            if doc['document_date']!=s['document_date']:
                # Some historical documents are cited with distinct dates in legacy data.
                # Use latest coded date conservatively; preserve original dates in case register.
                doc['document_date']=max(doc['document_date'],s['document_date'])
            if s['locator'] not in doc['locators']:doc['locators'].append(s['locator'])
            if e['relation']!='context':links[c['id']][ident]=known_date(e)
    data=sorted(docs.values(),key=lambda d:d['id'])
    queries=[]
    for regime in ('case_cutoff','common_cutoff'):
     for c in register['cases']:
        cutoff=c['cutoff'] if regime=='case_cutoff' else register['snapshot_date']
        relevant={i for i,d in links[c['id']].items() if d<=cutoff};eligible=[d for d in data if d['document_date']<=cutoff and d['url']!=c['anchor']['url']]
        relevant &= {d['id'] for d in eligible}
        if not relevant:raise ValueError('No operative source for case '+c['id'])
        query=c['statement']['en']
        meta=[' '.join([d['publisher'],*d['locators'],unquote(urlsplit(d['url']).path.replace('-',' ').replace('_',' ').replace('/',' '))]) for d in eligible]
        scores={'bm25':bm25(query,meta),'char_tfidf':char_cosine(query,meta),'recency':[day(d['document_date']).toordinal() for d in eligible]}
        per={}
        for m,z in scores.items():
            ranked=sorted(zip(eligible,z),key=lambda p:(-p[1],p[0]['id']))
            ranks=[i+1 for i,(d,_) in enumerate(ranked) if d['id'] in relevant]
            per[m]=dict(ranks=ranks,recall3=sum(r<=3 for r in ranks)/len(relevant),recall5=sum(r<=5 for r in ranks)/len(relevant),rr=1/min(ranks),ranking=[dict(id=d['id'],score=round(s,8)) for d,s in ranked])
        queries.append(dict(case_id=c['id'],query=query,regime=regime,cutoff=cutoff,eligible=len(eligible),excluded_future=sum(d['document_date']>cutoff for d in data),relevant=sorted(relevant),methods=per))
    metrics=[]
    for regime in ('case_cutoff','common_cutoff'):
        qs=[q for q in queries if q['regime']==regime]
        metrics.extend(dict(regime=regime,method=m,queries=len(qs),**{k:sum(q['methods'][m][k] for q in qs)/len(qs) for k in ('recall3','recall5','rr')}) for m in ('bm25','char_tfidf','recency'))
    return dict(schema='apw-document-metadata-retrieval-v1',documents=data,queries=queries,metrics=metrics,scope='Actual documentary registry only; English case paraphrase vs source publisher, hand-coded locator, URL path. Operative links are single-researcher relevance proxies. No full-text or general-web accuracy.')

def compile_wages(register):
    cs={c['id']:c for c in register['cases']}
    # Values transcribed from the exact Article 1 amendments cited in the registry.
    rows=[]
    for cid,old,new in [('minimum-wage-68000',55000,68000),('minimum-wage-75000',68000,75000)]:
        c=cs[cid];e=next(e for e in c['evidence'] if e['relation']=='legal_effect')
        if not str(old) in e['note']['en'].replace(',','') and cid=='minimum-wage-68000':raise ValueError('Inconsistent wage source')
        rows.append(dict(case_id=cid,previous=old,new=new,effective=e['event_date'],published=e['source']['document_date'],source=e['source'],nominal_change_pct=round(100*(new/old-1),4)))
    if rows[0]['new']!=rows[1]['previous']:raise ValueError('Discontinuous amendments')
    return rows

def compile_turnout(raw):
    if raw.get('schema')!='apw-cec-turnout-v1' or raw.get('election_date')!='2021-06-20' or raw.get('publication_date') is not None:
        raise ValueError('Wrong CEC source/date')
    if not raw['url'].startswith('https://res.elections.am/') or len(raw['rows'])!=12 or len({r['name'] for r in raw['rows']})!=12 or sum(r['name']=='E-vote' for r in raw['rows'])!=1:
        raise ValueError('Invalid source or geographic categories')
    for r in raw['rows']:
        if any(type(r[k]) is not int for k in ('electors','participants')) or not 0<=r['participants']<=r['electors'] or r['electors']==0:raise ValueError('Invalid voting counts')
    if any(sum(r[k] for r in raw['rows'])!=raw['total'][k] for k in ('electors','participants')):raise ValueError('CEC counts do not reconcile')
    return dict(raw,rows=[dict(r,turnout=r['participants']/r['electors']) for r in raw['rows']],national_turnout=raw['total']['participants']/raw['total']['electors'],case_id='early-election-june-2021')

def compile_observatory(register,inventory,ledger,fiscal,matched,cross,audit,armenian,history,research,turnout):
    cases=register['cases'];histories=compile_histories(register)
    return dict(schema='apw-observatory-v1',register_sha256=register['input_sha256'],cutoff=register['snapshot_date'],histories=histories,
      retrieval=compile_retrieval(register),wages=compile_wages(register),turnout=compile_turnout(turnout),
      coverage=dict(cases=len(cases),source_links=len({s['url'] for c in cases for s in [c['anchor'],*(e['source'] for e in c['evidence'])]}),evidence_items=sum(len(c['evidence']) for c in cases),historical=len(history),research=len(research),document_selected=inventory['selected'],document_extracted=inventory['extracted'],paragraphs=inventory['paragraphs'],by_period=inventory['by_period'],by_language=inventory['by_language'],pair_candidates=audit['pair_count'],source_families=audit['source_families'],development_statements=len(armenian['drafts']),source_matched=matched['matched'],position_pairs=len(ledger['pairs']),leads=len(ledger['queue']),fiscal_values=fiscal['observations'],independent_reviews=armenian['independent_reviews']),
      observed_model_audit=[m for m in matched['metrics'] if m['regime'] in ('document_held_out','speaker_held_out','target_held_out')],crossed_diagnostic=[m for m in cross['metrics'] if m['regime']=='zero_shot'])
