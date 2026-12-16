"""Bulk public archive discovery. Stores metadata only, not full articles."""
import argparse
import hashlib
import json
import re
import time
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.robotparser import RobotFileParser
from collect import Links

HOSTS={'pm':'www.primeminister.am','president':'www.president.am'}
SECTIONS=('press-release','interviews-and-press-conferences','statements-and-messages')
PATTERN=re.compile(r'^/(hy|en)/(press-release|interviews-and-press-conferences|statements-and-messages)/item/(\d{4})/(\d{2})/(\d{2})/([^/]+)/?$')
AGENT='PolicyEventTracker/1.0 (academic archive discovery; https://github.com/HHAK1/policy-event-tracker)'

def discover_bulk(html,page):
    parser=Links()
    parser.feed(html)
    host=urlsplit(page).hostname
    expected_language=urlsplit(page).path.split('/')[1]
    expected_section=urlsplit(page).path.split('/')[2]
    found={}
    for href,label in parser.links:
        u=urlsplit(urljoin(page,href))
        if u.scheme!='https' or (u.hostname or '').removeprefix('www.')!=host.removeprefix('www.'):
            continue
        m=PATTERN.fullmatch(u.path)
        if not m:
            continue
        lang,section,y,mo,d,slug=m.groups()
        if lang!=expected_language or section!=expected_section:
            continue
        try:
            published=date(int(y),int(mo),int(d)).isoformat()
        except ValueError:
            continue
        canonical='https://'+host+u.path.rstrip('/')+'/'
        key=hashlib.sha256(canonical.encode()).hexdigest()
        if key in found and found[key]['text_origin']=='anchor':
            continue
        found[key]={'candidate_id':key,'source':canonical,'office':'pm' if host==HOSTS['pm'] else 'president',
                    'language':lang,'section':section,'publication_date':published,
                    'publication_date_basis':'URL path; pending verification',
                    'headline':label or slug.replace('-',' '),'text_origin':'anchor' if label else 'url_slug',
                    'review_status':'unreviewed','archive_page':page,
                    'collected_at':datetime.now(timezone.utc).isoformat()}
    return list(found.values())

def coverage(rows):
    dates=[r['publication_date'] for r in rows]
    return {'distinct_urls':len(rows),'earliest_url_date':min(dates,default=None),
            'latest_url_date':max(dates,default=None),
            'by_year':dict(sorted(Counter(d[:4] for d in dates).items())),
            'by_language':dict(Counter(r['language'] for r in rows)),
            'by_office':dict(Counter(r['office'] for r in rows)),
            'by_section':dict(Counter(r['section'] for r in rows))}

def read_url(url):
    with urlopen(Request(url,headers={'User-Agent':AGENT}),timeout=15) as response:
        return response.read(4_000_000).decode('utf-8',errors='replace')

def robots_policy(base):
    policy=RobotFileParser()
    url=base+'/robots.txt'
    try:
        policy.parse(read_url(url).splitlines())
    except HTTPError as exc:
        if exc.code!=404:
            raise
        policy.parse([])
    return policy

def crawl(office,lang,section,start,end,out):
    base='https://'+HOSTS[office]
    policy=robots_policy(base)
    delay=max(1.5,policy.crawl_delay(AGENT) or 0,policy.crawl_delay('*') or 0)
    found={}
    pages=[]
    for i in range(start,end+1):
        url=f'{base}/{lang}/{section}/'+(f'page/{i}/' if i else '')
        if not policy.can_fetch(AGENT,url):
            pages.append({'page':i,'status':'robots_disallowed'})
            continue
        time.sleep(delay)
        try:
            rows=discover_bulk(read_url(url),url)
            before=len(found)
            for row in rows:
                found.setdefault(row['candidate_id'],row)
            pages.append({'page':i,'status':'ok' if rows else 'empty','links':len(rows),'new':len(found)-before})
        except (OSError,ValueError) as exc:
            pages.append({'page':i,'status':'error','error':str(exc)})
            if isinstance(exc,HTTPError) and exc.code in (403,429):
                print('Access limited; stopping this shard.',flush=True)
                break
        if i%10==0:
            print(office,lang,section,'page',i,'unique',len(found),flush=True)
    out.mkdir(parents=True,exist_ok=True)
    with (out/'publications.jsonl').open('w',encoding='utf-8') as f:
        for r in found.values():
            f.write(json.dumps(r,ensure_ascii=False)+'\n')
    report=coverage(list(found.values()))
    report.update(office=office,language=lang,section=section,requested_start=start,requested_end=end,
                  attempted=len(pages),pages=pages)
    (out/'coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='pages'},ensure_ascii=False),flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--office',choices=HOSTS,required=True)
    p.add_argument('--lang',choices=('hy','en'),required=True)
    p.add_argument('--section',choices=SECTIONS,required=True)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--end',type=int,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if not 0<=a.start<=a.end<=2000 or a.end-a.start>299:
        p.error('Choose a nonnegative range of at most 300 pages.')
    crawl(a.office,a.lang,a.section,a.start,a.end,a.out)

if __name__=='__main__':
    main()
