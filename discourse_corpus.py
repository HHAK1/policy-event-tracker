"""V19: bounded, source-grounded discourse inventory; no claim of speaker stance.

The unit is one URL family, sampled before 2024 and disjoint from all earlier
speech inventory / review families. Only hashes, counts, matched dictionary
IDs and source locators leave extraction; no verbatim body is republished.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import argparse, csv, json, random, re, time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
from bulk_collect import HOSTS, AGENT, PATTERN, robots_policy, read_url
from corpus_atlas import ENTITIES, TOPICS, ENTITY_PATTERNS, TOPIC_PATTERNS, normalized, pattern, tags
from corpus_audit import url_family
from speech_inventory import metadata

SCHEMA='apw-discourse-v1'
SEED=19001
PER_OFFICE=48
CUTOFF='2024-01-01'
WINDOW=12
# Additional unambiguous full-name patterns, same lexical method across both languages.
EXTRA=[
 ('terpetrosyan','Levon Ter-Petrosyan','Լևոն Տեր-Պետրոսյան','person',r'levon\s+ter[-\s]petros(?:y|i)an',r'լ[եևւ]+ոն\s+տեր[-\s]պետրոսյան\w*|լեւոն\s+տեր[-\s]պետրոսյան\w*'),
 ('karapetyan','Karen Karapetyan','Կարեն Կարապետյան','person',r'karen\s+karapetyan',r'կարեն\s+կարապետյան\w*'),
 ('abrahamyan','Hovik Abrahamyan','Հովիկ Աբրահամյան','person',r'hovik\s+abrahamyan',r'հովիկ\s+աբրահամյան\w*'),
 ('nalbandian','Edward Nalbandian','Էդվարդ Նալբանդյան','person',r'edward\s+nalband(?:i|y)an',r'էդվարդ\s+նալբանդյան\w*'),
 ('mnatsakanyan','Zohrab Mnatsakanyan','Զոհրաբ Մնացականյան','person',r'zohrab\s+mnatsakanyan',r'զոհրաբ\s+մնացականյան\w*'),
 ('grigoryan','Armen Grigoryan','Արմեն Գրիգորյան','person',r'armen\s+grigoryan',r'արմեն\s+գրիգորյան\w*'),
 ('tsarukyan','Gagik Tsarukyan','Գագիկ Ծառուկյան','person',r'gagik\s+tsarukyan',r'գագիկ\s+ծառուկյան\w*'),
 ('russia','Russia','Ռուսաստան','country',r'russia(?:n\s+federation)?',r'ռուսաստան\w*|ռուսաստանի\s+դաշնությ\w*'),
 ('france','France','Ֆրանսիա','country',r'france',r'ֆրանսիա\w*'),
 ('azerbaijan','Azerbaijan','Ադրբեջան','country',r'azerbaijan',r'ադրբեջան\w*'),
 ('turkey','Türkiye / Turkey','Թուրքիա','country',r'turkey|türkiye|turkiye',r'թուրքիա\w*'),
 ('iran','Iran','Իրան','country',r'iran',r'apwiran\w*'),
 ('georgia','Georgia','Վրաստան','country',r'georgia',r'վրաստան\w*'),
 ('usa','United States','ԱՄՆ','country',r'united\s+states(?:\s+of\s+america)?|u\.s\.a\.|usa',r'ամն(?:ի|ը|ում|ից)?|միացյալ\s+նահանգ\w*'),
]
ALL_ENTITIES=ENTITIES+EXTRA
ENTITY_RULES=ENTITY_PATTERNS+[(x[0],pattern(x[4]),pattern(x[5])) for x in EXTRA]
# Lexical cues are deliberately narrow, not labels of support/opposition.
CUES=[
 ('welcome','positive',r'welcom(?:e|es|ed|ing)',r'ողջուն\w*'),
 ('appreciation','positive',r'appreciat(?:e|es|ed|ion|ing)|gratitude',r'երախտագիտությ\w*|գնահատ\w*'),
 ('support','positive',r'support(?:s|ed|ing)?',r'աջակց\w*'),
 ('cooperation','positive',r'cooperat(?:ion|e|es|ed|ing)|collaborat(?:ion|e|es|ed|ing)',r'համագործակց\w*'),
 ('constructive','positive',r'constructive|fruitful',r'կառուցողական\w*|արդյունավետ\w*'),
 ('condemn','critical',r'condemn(?:s|ed|ation|ing)?',r'դատապարտ\w*'),
 ('concern','critical',r'concern(?:s|ed|ing)?',r'մտահոգ\w*'),
 ('violation','critical',r'violation[s]?|violat(?:e|es|ed|ing)',r'խախտ\w*'),
 ('unacceptable','critical',r'unacceptable|inadmissible',r'անընդունելի\w*|անթույլատրելի\w*'),
 ('threat','critical',r'threat[s]?|threaten(?:s|ed|ing)?',r'սպառնալիք\w*|սպառն\w*'),
 ('disagree','critical',r'disagree(?:s|d|ment|ing)?|reject(?:s|ed|ion|ing)?',r'համաձայն\s+չ\w*|մերժ\w*')
]
CUE_RULES=[(x[0],x[1],pattern(x[2]),pattern(x[3])) for x in CUES]
NEG={'en':pattern(r'not|never|no|cannot|can.t|don.t|doesn.t|didn.t|without|neither|nor'),
     'hy':pattern(r'ոչ|չի|չեն|չէ|չեմ|չենք|չեք|չկար|չուն\w*|չպետք|չհամաձայն\w*|առանց')}
STATES=('positive_cue','critical_cue','mixed_cues','ambiguous','no_cue')
def norm(s,lang):
    if lang=='hy':s=re.sub(r'(?<!\w)Իրան(?=\w*\b)','apwiran',s)
    for acronym,marker in ((('EU' if lang=='en' else 'ԵՄ'),'apweu'),(('UN' if lang=='en' else 'ՄԱԿ'),'apwun')):
        s=re.sub(r'(?<!\w)'+acronym+r'(?!\w)',marker,s)
    return normalized(s)
def entities(text,lang):
    v=norm(text,lang);col=1 if lang=='en' else 2
    return [r[0] for r in ENTITY_RULES if r[col].search(v)]
def topic_ids(text,lang):return tags(text,lang,TOPIC_PATTERNS)
def digest(obj):return sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def load(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def save(path,data):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')

def select(archive,prior, prior_hashes=(), per_office=PER_OFFICE):
    excluded=set(prior['prior_families'])|{r['family'] for r in prior['rows']}
    buckets=defaultdict(list);eligible=set();seen=set()
    for r in sorted(archive,key=lambda k:k['source']):
        m=metadata(r)
        if m['family'] in excluded or m['publication_date']>=CUTOFF:continue
        if r['source'] in seen:raise ValueError('Duplicate archive entry')
        seen.add(r['source']);eligible.add(m['family'])
        anchor=r['headline'][:400]
        e=entities(anchor,m['language']);t=topic_ids(anchor,m['language'])
        m.update(anchor_sha256=sha256(anchor.encode()).hexdigest(),anchor_entities=e,anchor_topics=t,stratum='anchor_entity' if e else 'no_anchor_entity')
        buckets[(m['office'],m['stratum'],m['period'],m['language'],m['section'])].append(m)
    rng=random.Random(SEED)
    for k in sorted(buckets):rng.shuffle(buckets[k])
    picked=[];used=set()
    for office in sorted(HOSTS):
        for stratum in ('anchor_entity','no_anchor_entity'):
            groups={k:v for k,v in buckets.items() if k[:2]==(office,stratum)}
            selected=[]
            while len(selected)<per_office//2 and any(groups.values()):
                for key in sorted(groups):
                    g=groups[key]
                    while g and g[-1]['family'] in used:g.pop()
                    if g and len(selected)<per_office//2:
                        r=g.pop();used.add(r['family']);selected.append(r)
            if len(selected)!=per_office//2:raise ValueError('Insufficient eligible stratum')
            picked.extend(selected)
    packet={'schema':SCHEMA,'seed':SEED,'cutoff':CUTOFF,'archive_run':49716329485,
            'eligible_families':len(eligible),'previous_packet_id':prior['packet_id'],
            'excluded_families':sorted(excluded),'excluded_hashes':sorted(set(prior_hashes)),
            'per_office':per_office,'rows':picked}
    return dict(packet,packet_id=digest(packet))

def verify_packet(p):
    if digest({k:v for k,v in p.items() if k!='packet_id'})!=p['packet_id'] or p['schema']!=SCHEMA or p['cutoff']!=CUTOFF:raise ValueError('Invalid packet')
    fam=set()
    for r in p['rows']:
        m=metadata(r)
        if any(m[k]!=r[k] for k in m) or r['publication_date']>=CUTOFF or r['family'] in fam or r['family'] in p['excluded_families']:raise ValueError('Overlap / metadata error')
        fam.add(r['family'])
        if r['stratum']!=('anchor_entity' if r['anchor_entities'] else 'no_anchor_entity'):raise ValueError('Invalid stratum')
    expected=Counter({(o,s):p['per_office']//2 for o in HOSTS for s in ('anchor_entity','no_anchor_entity')})
    if Counter((r['office'],r['stratum']) for r in p['rows'])!=expected:raise ValueError('Unbalanced packet')
    return True

def extract_strict(html):
    from bs4 import BeautifulSoup
    soup=BeautifulSoup(html,'html.parser')
    # Both previous office runs used this exact container; no whole-page fallback.
    for block in soup.select('.news-text'):
        for node in block.select('script,style,nav,footer,header,aside,form,iframe'):node.decompose()
        parts=[]
        for node in block.find_all('p'):
            s=re.sub(r'\s+',' ',' '.join(node.stripped_strings)).strip()
            if len(s)>=20 and s not in parts:parts.append(s)
        if sum(map(len,parts))>=200:return parts
    return []

def sentences(text):
    # Armenian terminator ։ and English terminal punctuation. Ordinals are
    # within retained paragraphs; punctuation/abbreviations can cause splits.
    return [s.strip() for s in re.split(r'(?<=[.!?։])\s+',text) if s.strip()]

def sentence_states(s,lang):
    st=norm(s,lang);col=1 if lang=='en' else 2
    tokens=list(re.finditer(r'\w+',st))
    def span(mid):
        start,end=mid.span()
        overlap=[i for i,t in enumerate(tokens) if t.start()<end and t.end()>start]
        return (min(overlap),max(overlap)) if overlap else (0,0)
    def distance(a,b):return max(0,a[0]-b[1]-1,b[0]-a[1]-1)
    mentions=[(r[0],span(m)) for r in ENTITY_RULES for m in r[col].finditer(st)]
    by_entity=defaultdict(list)
    for ent,pos in mentions:by_entity[ent].append(pos)
    values={e:{'directions':set(),'cue_ids':set(),'ambiguous':False} for e in by_entity}
    for cue,direction,en,hy in CUE_RULES:
        for mt in (en if lang=='en' else hy).finditer(st):
            p=span(mt);dist={e:min(distance(p,x) for x in positions) for e,positions in by_entity.items()}
            near={e:d for e,d in dist.items() if d<=WINDOW}
            if not near:continue
            # A cue attaching to multiple entities is deliberately withheld.
            left=max(0,p[0]-5);right=min(len(tokens),p[1]+6)
            clause=' '.join(t.group() for t in tokens[left:right])
            unclear=len(near)>1 or bool(NEG[lang].search(clause))
            for e in near:
                v=values[e];v['cue_ids'].add(cue)
                if unclear:v['ambiguous']=True
                else:v['directions'].add(direction)
    result=[]
    for e,v in sorted(values.items()):
        d=v['directions']
        state='ambiguous' if v['ambiguous'] else 'mixed_cues' if len(d)>1 else 'positive_cue' if 'positive' in d else 'critical_cue' if 'critical' in d else 'no_cue'
        result.append({'entity':e,'state':state,'cue_ids':sorted(v['cue_ids'])})
    return result

def analyze(parts,lang):
    events=[];e_all=set();t_all=set();sc=0
    for pi,p in enumerate(parts,1):
        e_all.update(entities(p,lang));t_all.update(topic_ids(p,lang))
        for si,s in enumerate(sentences(p),1):
            sc+=1
            for event in sentence_states(s,lang):events.append(dict(event,paragraph=pi,sentence=si))
    return {'paragraph_count':len(parts),'sentence_count':sc,'characters':sum(map(len,parts)),
            'text_sha256':sha256('\n'.join(parts).encode()).hexdigest(),
            'body_entities':sorted(e_all),'body_topics':sorted(t_all),'contexts':events}

def read_article(url):
    with urlopen(Request(url,headers={'User-Agent':AGENT}),timeout=15) as response:
        final=response.geturl()
        if url_family(final)!=url_family(url) or urlsplit(final).scheme!='https':
            raise ValueError('Redirect did not resolve to the requested URL family')
        return response.read(4_000_000).decode('utf-8',errors='replace')

def retrieve(packet,office,out):
    verify_packet(packet);rows=[r for r in packet['rows'] if r['office']==office]
    policy=None;blocked=False;results=[]
    for i,r in enumerate(rows):
        if blocked:result={'status':'host_blocked'}
        else:
            try:
                if policy is None:policy=robots_policy('https://'+HOSTS[office])
                if not policy.can_fetch(AGENT,r['source']):result={'status':'robots_disallowed'}
                else:
                    time.sleep(max(2,policy.crawl_delay(AGENT) or 0,policy.crawl_delay('*') or 0))
                    parts=extract_strict(read_article(r['source']))
                    result=dict(status='extracted',selector='.news-text',retrieved_at=datetime.now(timezone.utc).isoformat(),**analyze(parts,r['language'])) if parts else {'status':'no_article_container'}
            except (OSError,ValueError) as e:
                result={'status':'error','error_type':type(e).__name__}
                if isinstance(e,HTTPError):
                    result['http_status']=e.code
                    if e.code in (403,429):blocked=True
                if policy is None:blocked=True
        results.append(dict(result,source=r['source']))
        if (i+1)%8==0 or i+1==len(rows):print(office,i+1,len(rows),dict(Counter(x['status'] for x in results)),flush=True)
    save(out,{'packet_id':packet['packet_id'],'office':office,'results':results})

def compile_report(packet,reports):
    verify_packet(packet)
    rows={r['source']:r for r in packet['rows']};seen=set();docs=[];status=Counter();hashes=set(packet['excluded_hashes']);duplicate=0
    entity_ids={e[0] for e in ALL_ENTITIES};topic_keys={e[0] for e in TOPICS};cue_ids={c[0] for c in CUES}
    for report in sorted(reports,key=lambda r:r['office']):
        if report['packet_id']!=packet['packet_id'] or report['office'] not in HOSTS:raise ValueError('Wrong report')
        for r in report['results']:
            url=r['source'];m=rows.get(url)
            if m is None or url in seen or m['office']!=report['office']:raise ValueError('Invalid source')
            seen.add(url);st=r['status'];status[st]+=1
            if st not in ('extracted','host_blocked','robots_disallowed','no_article_container','error'):raise ValueError('Unknown status')
            if st!='extracted':continue
            if r['selector']!='.news-text' or not re.fullmatch('[a-f0-9]{64}',r['text_sha256']) or r['paragraph_count']<1 or r['sentence_count']<1 or r['characters']<200:raise ValueError('Invalid article metadata')
            datetime.fromisoformat(r['retrieved_at'])
            if not set(r['body_entities'])<=entity_ids or not set(r['body_topics'])<=topic_keys:raise ValueError('Unknown tags')
            keys=set()
            for c in r['contexts']:
                k=(c['paragraph'],c['sentence'],c['entity'])
                if k in keys or not (1<=c['paragraph']<=r['paragraph_count'] and 1<=c['sentence']<=r['sentence_count']) or c['entity'] not in entity_ids or c['state'] not in STATES or not set(c['cue_ids'])<=cue_ids:raise ValueError('Invalid context')
                if c['state']=='no_cue' and c['cue_ids'] or c['state']!='no_cue' and not c['cue_ids']:raise ValueError('Inconsistent cue state')
                keys.add(k)
            if r['text_sha256'] in hashes:duplicate+=1;continue
            hashes.add(r['text_sha256']);docs.append({**m,**r})
    if seen!=set(rows):raise ValueError('Incomplete extraction reports')
    docs.sort(key=lambda d:d['source'])
    def summary(ds):
        state=Counter(c['state'] for d in ds for c in d['contexts']);n=len(ds)
        return {'documents':n,'paragraphs':sum(d['paragraph_count'] for d in ds),'sentences':sum(d['sentence_count'] for d in ds),
                'contexts':sum(state.values()),'states':dict(state),'anchor_entities':sum(len(d['anchor_entities']) for d in ds),
                'body_entities':sum(len(d['body_entities']) for d in ds),
                'anchor_overlap':sum(len(set(d['anchor_entities'])&set(d['body_entities'])) for d in ds),
                'body_only':sum(len(set(d['body_entities'])-set(d['anchor_entities'])) for d in ds),
                'anchor_only':sum(len(set(d['anchor_entities'])-set(d['body_entities'])) for d in ds),
                'anchor_topics':sum(len(d['anchor_topics']) for d in ds),'body_topics':sum(len(d['body_topics']) for d in ds),
                'topic_overlap':sum(len(set(d['anchor_topics'])&set(d['body_topics'])) for d in ds)}
    total=summary(docs)
    value={'schema':SCHEMA,'packet_id':packet['packet_id'],'selected':len(rows),'statuses':dict(status),'duplicate_exclusions':duplicate,'summary':total,
           'by_language':{l:summary([d for d in docs if d['language']==l]) for l in ('en','hy')},
           'by_office':{o:summary([d for d in docs if d['office']==o]) for o in HOSTS},
           'by_stratum':{s:summary([d for d in docs if d['stratum']==s]) for s in ('anchor_entity','no_anchor_entity')},
           'entities':[dict(id=e[0],en=e[1],hy=e[2],kind=e[3]) for e in ALL_ENTITIES],
           'topics':[dict(id=e[0],en=e[1],hy=e[2]) for e in TOPICS],
           'cues':[dict(id=c[0],direction=c[1]) for c in CUES],'documents':docs}
    return value

def review_rows(report,limit=96):
    # Blind stratification (labels omitted). Target one source-locator per entity /
    # sentence. Includes no-cue and ambiguous cases, and both languages.
    buckets=defaultdict(list)
    for d in report['documents']:
        for c in d['contexts']:
            marker=digest([d['source'],c['paragraph'],c['sentence'],c['entity']])[:20]
            buckets[(d['language'],c['state'])].append(dict(review_id=marker,source=d['source'],language=d['language'],date=d['publication_date'],selector=d['selector'],paragraph=c['paragraph'],sentence=c['sentence'],entity=c['entity'],document_sha256=d['text_sha256']))
    for v in buckets.values():v.sort(key=lambda x:x['review_id'])
    out=[]
    while len(out)<limit and any(buckets.values()):
        for k in sorted(buckets):
            if buckets[k] and len(out)<limit:out.append(buckets[k].pop(0))
    return sorted(out,key=lambda x:x['review_id'])

def write_review(path,report):
    fields=['review_id','source','language','date','selector','paragraph','sentence','entity','document_sha256','reviewer','source_status','entity_correct','attributed_speaker','proposition','target_of_evaluation','stance','context_notes']
    with Path(path).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(review_rows(report))

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    c=sub.add_parser('select');c.add_argument('archive');c.add_argument('prior');c.add_argument('out');c.add_argument('--inventory',required=True);c.add_argument('--pool',required=True)
    r=sub.add_parser('retrieve');r.add_argument('packet');r.add_argument('office',choices=HOSTS);r.add_argument('out')
    m=sub.add_parser('compile');m.add_argument('packet');m.add_argument('out');m.add_argument('reports',nargs='+')
    a=p.parse_args()
    if a.command=='select':
        inventory=load(a.inventory)
        hashes=[r['text_sha256'] for r in inventory['rows'] if 'text_sha256' in r]
        from pair_review import verify_pool
        hashes.extend(v[s]['text_sha256'] for v in verify_pool(load(a.pool)).values() for s in ('earlier','later'))
        p=select(load(a.archive),load(a.prior),hashes);save(a.out,p)
        print('selected',len(p['rows']),'from',p['eligible_families'],'families')
    elif a.command=='retrieve':retrieve(load(a.packet),a.office,a.out)
    else:
        report=compile_report(load(a.packet),[load(p) for p in a.reports]);save(a.out,report)
        print(json.dumps({k:report[k] for k in ('selected','statuses','duplicate_exclusions','summary','by_language','by_stratum')},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
