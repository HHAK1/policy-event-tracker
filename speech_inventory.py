"""Reproducible stratified source selection and retrieval diagnostics.

Only official source URL and extraction metadata are exported. No speaker
attribution, inferred stance, or verbatim passage text is published.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import time
from urllib.parse import urlsplit
from urllib.error import HTTPError

from bulk_collect import HOSTS, AGENT, PATTERN, robots_policy, read_url
from corpus_audit import url_family
from historical import period_of
from pair_review import digest, verify_pool
from speech_pilot import extract

SECTIONS = ('statements-and-messages','interviews-and-press-conferences')
SEED = 12001
PER_OFFICE = 120
SCHEMA = 'apw-speech-inventory-v1'


def metadata(row):
    """Validate metadata discovered in the earlier frozen archive."""
    u = urlsplit(row['source'])
    if u.scheme != 'https' or u.netloc not in HOSTS.values() or u.query or u.fragment:
        raise ValueError('Invalid source origin')
    match = PATTERN.fullmatch(u.path)
    if not match:
        raise ValueError('Unsupported archive URL')
    lang, section, year, month, day, _ = match.groups()
    publication = date(int(year), int(month), int(day)).isoformat()
    office = next(k for k,v in HOSTS.items() if v == u.hostname)
    if (lang,section,publication,office) != tuple(row[k] for k in ('language','section','publication_date','office')):
        raise ValueError('Archive metadata differs from URL')
    try:
        period = period_of(publication)
    except ValueError:
        period = 'pre2016' if publication < '2016-01-01' else 'other'
    return {'source':row['source'], 'family':url_family(row['source']), 'office':office,
            'language':lang, 'section':section, 'publication_date':publication, 'period':period}


def select(archive, pool, prior_urls, per_office=PER_OFFICE):
    pairs = verify_pool(pool)
    prior = {url_family(p[s]['source']) for p in pairs.values() for s in ('earlier','later')}
    prior.update(url_family(u) for u in prior_urls)
    rows = {}
    for raw in archive:
        if raw['section'] in SECTIONS:
            r = metadata(raw)
            rows[r['source']] = r
    family_count = len({r['family'] for r in rows.values()})
    available = [r for r in rows.values() if r['family'] not in prior]
    selected = []
    rng = random.Random(SEED)
    for office in sorted(HOSTS):
        groups = defaultdict(list)
        for r in sorted(available,key=lambda r:r['source']):
            if r['office']==office:
                groups[(r['period'],r['language'],r['section'])].append(r)
        for group in groups.values(): rng.shuffle(group)
        used=set()
        office_rows=[]
        while len(office_rows)<per_office and any(groups.values()):
            for key in sorted(groups):
                group=groups[key]
                while group and group[-1]['family'] in used: group.pop()
                if group and len(office_rows)<per_office:
                    r=group.pop()
                    used.add(r['family'])
                    office_rows.append(r)
        selected.extend(office_rows)
    content={'schema':SCHEMA,'archive_run':49716329485,'archive_artifact':16965636409,
             'prior_pair_packet':pool['packet_id'],'prior_family_count':len(prior),
             'prior_families':sorted(prior),'archive_candidates':len(rows),
             'archive_url_families':family_count,'seed':SEED,'requested_per_office':per_office,
             'rows':selected}
    return dict(content,packet_id=digest(content))


def verify(packet):
    content={k:v for k,v in packet.items() if k!='packet_id'}
    if content['schema']!=SCHEMA or digest(content)!=packet['packet_id']:
        raise ValueError('Invalid selection fingerprint')
    families=set()
    for r in packet['rows']:
        if metadata(r)!=r or r['section'] not in SECTIONS or r['family'] in families or r['family'] in packet['prior_families']:
            raise ValueError('Invalid or overlapping selected family')
        families.add(r['family'])
    if not families: raise ValueError('Empty selection')


def retrieve(packet, office, output):
    verify(packet)
    rows=[r for r in packet['rows'] if r['office']==office]
    host=HOSTS[office]
    blocked=False
    policy=None
    results=[]
    for i,r in enumerate(rows):
        if blocked:
            result={'status':'host_blocked'}
        else:
            try:
                if policy is None: policy=robots_policy('https://'+host)
                if not policy.can_fetch(AGENT,r['source']):
                    result={'status':'robots_disallowed'}
                else:
                    time.sleep(max(2,policy.crawl_delay(AGENT) or 0,policy.crawl_delay('*') or 0))
                    selector,parts=extract(read_url(r['source']))
                    if parts:
                        result={'status':'extracted','paragraph_count':len(parts),
                                'text_sha256':hashlib.sha256('\n'.join(parts).encode()).hexdigest(),
                                'selector':selector,'retrieved_at':datetime.now(timezone.utc).isoformat()}
                    else: result={'status':'no_article_container'}
            except (OSError,ValueError) as e:
                result={'status':'error','error_type':type(e).__name__}
                if isinstance(e,HTTPError):
                    result['http_status']=e.code
                    if e.code in (403,429): blocked=True
                # A robots-policy failure is not permission to proceed.
                if policy is None: blocked=True
        results.append(dict(result,source=r['source']))
        if (i+1)%10==0 or i+1==len(rows):
            print(office,i+1,'/',len(rows),dict(Counter(x['status'] for x in results)),flush=True)
    data={'packet_id':packet['packet_id'],'office':office,'results':results}
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    Path(output).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def summarize(packet, reports, prior_pool):
    verify(packet)
    pairs=verify_pool(prior_pool)
    if prior_pool['packet_id']!=packet['prior_pair_packet']: raise ValueError('Different prior packet')
    previous_hashes={p[s]['text_sha256'] for p in pairs.values() for s in ('earlier','later')}
    by_source={r['source']:r for r in packet['rows']}
    statuses=Counter()
    seen=set()
    extracted=[]
    for report in reports:
        if report['packet_id']!=packet['packet_id'] or report['office'] not in HOSTS:
            raise ValueError('Wrong extraction report')
        for result in report['results']:
            url=result['source']
            if url not in by_source or url in seen or by_source[url]['office']!=report['office']:
                raise ValueError('Unmatched or duplicate extraction result')
            seen.add(url)
            state=result['status']
            if state not in ('extracted','host_blocked','robots_disallowed','no_article_container','error'):
                raise ValueError('Invalid status')
            statuses[state]+=1
            if state=='extracted':
                h=result['text_sha256']
                if len(h)!=64 or any(c not in 'abcdef0123456789' for c in h) or not isinstance(result['paragraph_count'],int) or result['paragraph_count']<1 or not result['selector']:
                    raise ValueError('Invalid extraction metadata')
                datetime.fromisoformat(result['retrieved_at'])
                extracted.append(dict(by_source[url],**{k:result[k] for k in ('text_sha256','paragraph_count','selector','retrieved_at')}))
    if seen!=set(by_source): raise ValueError('Incomplete extraction reports')
    hashes=set()
    unique=[]
    for r in sorted(extracted,key=lambda r:r['source']):
        h=r['text_sha256']
        if h in previous_hashes or h in hashes: continue
        hashes.add(h)
        unique.append(r)
    return {'schema':SCHEMA,'packet_id':packet['packet_id'],'selected':len(by_source),
            'status_counts':dict(sorted(statuses.items())), 'extracted':len(extracted),
            'exact_hash_exclusions':len(extracted)-len(unique),'distinct_candidates':len(unique),
            'paragraphs':sum(r['paragraph_count'] for r in unique),
            'by_period':dict(sorted(Counter(r['period'] for r in unique).items())),
            'by_office':dict(sorted(Counter(r['office'] for r in unique).items())),
            'by_language':dict(sorted(Counter(r['language'] for r in unique).items())),
            'by_section':dict(sorted(Counter(r['section'] for r in unique).items())),
            'rows':unique}


def read_json(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def write_json(p,value): Path(p).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    s=sub.add_parser('select');s.add_argument('archive');s.add_argument('pool');s.add_argument('prior');s.add_argument('out')
    r=sub.add_parser('retrieve');r.add_argument('packet');r.add_argument('office',choices=HOSTS);r.add_argument('out')
    m=sub.add_parser('summarize');m.add_argument('packet');m.add_argument('pool');m.add_argument('out');m.add_argument('reports',nargs='+')
    a=p.parse_args()
    if a.command=='select':
        archive=[json.loads(line) for line in Path(a.archive).read_text(encoding='utf-8').splitlines() if line.strip()]
        write_json(a.out,select(archive,read_json(a.pool),read_json(a.prior)))
    elif a.command=='retrieve': retrieve(read_json(a.packet),a.office,a.out)
    else:
        summary=summarize(read_json(a.packet),[read_json(x) for x in a.reports],read_json(a.pool))
        write_json(a.out,summary)
        print(json.dumps({k:v for k,v in summary.items() if k!='rows'},indent=2),flush=True)
