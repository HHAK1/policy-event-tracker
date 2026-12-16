"""Retrieve a bounded speech sample for private research annotation; no automatic attribution."""
import argparse,csv,hashlib,json,random,re,time
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.error import HTTPError
from bulk_collect import HOSTS,AGENT,robots_policy,read_url

def select(rows,limit=120,seed=42):
    groups=defaultdict(list)
    for r in sorted(rows,key=lambda x:x['source']):
        if r['section'] in ('statements-and-messages','interviews-and-press-conferences'):
            groups[(r['language'],r['office'],r['period'],r['section'])].append(r)
    rng=random.Random(seed)
    for k in sorted(groups):rng.shuffle(groups[k])
    picked=[]
    while len(picked)<limit and any(groups.values()):
        for k in sorted(groups):
            if groups[k] and len(picked)<limit:picked.append(groups[k].pop())
    return picked

def extract(html):
    from bs4 import BeautifulSoup
    soup=BeautifulSoup(html,'html.parser')
    for s in soup(['script','style','nav','footer','header','aside','form','iframe']):s.decompose()
    # Prefer an explicit article container. Never fall back to whole-page text.
    selectors=['[itemprop="articleBody"]','.article-content','.article-text','.news-text','.news-content','.item-content','.text-content','article','main']
    for selector in selectors:
        for section in soup.select(selector):
            parts=[]
            for p in section.find_all('p'):
                text=' '.join(p.stripped_strings)
                text=re.sub(r'\s+',' ',text).strip()
                if len(text)>=60 and text not in parts:parts.append(text)
            if sum(map(len,parts))>=300:
                return selector,parts
    return None,[]

def run(rows,out,limit):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    records=[];audit=[];policies={};blocked=set()
    for r in select(rows,limit):
        url=r['source'];u=urlsplit(url)
        if u.scheme!='https' or u.hostname not in HOSTS.values():continue
        host=u.hostname
        if host in blocked:
            audit.append(dict(source=url,status='host_blocked'));continue
        try:
            if host not in policies:policies[host]=robots_policy('https://'+host)
            policy=policies[host]
            if not policy.can_fetch(AGENT,url):
                audit.append(dict(source=url,status='robots_disallowed'));continue
            time.sleep(max(2,policy.crawl_delay(AGENT) or 0,policy.crawl_delay('*') or 0))
            selector,parts=extract(read_url(url))
            if not parts:
                audit.append(dict(source=url,status='no_article_container'));continue
            doc_id=hashlib.sha256(url.encode()).hexdigest()[:20]
            records.append(dict(document_id=doc_id,source=url,language=r['language'],office=r['office'],publication_date=r['publication_date'],period=r['period'],section=r['section'],headline=r['headline'],selector=selector,paragraph_count=len(parts),text_sha256=hashlib.sha256('\n'.join(parts).encode()).hexdigest(),retrieved_at=datetime.now(timezone.utc).isoformat(),attribution_status='unreviewed',review_status='unreviewed'))
            audit.append(dict(source=url,status='candidate_extracted',paragraph_count=len(parts),selector=selector))
        except (OSError,ValueError) as e:
            audit.append(dict(source=url,status='error',error=str(e)))
            if isinstance(e,HTTPError) and e.code in (403,429):blocked.add(host)
    # Store only source metadata and extraction diagnostics in public CI artifacts.
    # Researchers open the linked originals to identify and code exact passages.
    fields=['document_id','source','language','office','publication_date','period','section','headline','selector','paragraph_count','text_sha256','retrieved_at','attribution_status','review_status','speaker','speech_date','passage_locator','target','proposition','stance','speech_act','conditions','deadline','review_notes']
    for name in ('reviewer_a.csv','reviewer_b.csv'):
        with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(records)
    (out/'audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    summary={'attempted':len(audit),'candidate_documents':len(records),'status_counts':dict(Counter(x['status'] for x in audit)),'by_language':dict(Counter(r['language'] for r in records)),'by_office':dict(Counter(r['office'] for r in records)),'by_period':dict(Counter(r['period'] for r in records)),'verified_speakers':0,'reviewed_stance_labels':0}
    (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary),flush=True)
    if not records:raise ValueError('No extractable speech candidates')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('corpus');p.add_argument('out');p.add_argument('--limit',type=int,default=120)
    a=p.parse_args()
    if not 1<=a.limit<=300:p.error('limit must be 1–300')
    run(json.loads(Path(a.corpus).read_text(encoding='utf-8')),a.out,a.limit)
