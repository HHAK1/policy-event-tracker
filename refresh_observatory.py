"""Incremental, source-linked metadata refresh; frozen research inputs never change.

GitHub Pages is static. A scheduled build checks official listing pages, carries
forward previously accepted URLs, updates the public relationship graph, and
refreshes WDI annual observations. Failed listings/API calls preserve prior data.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import json
from pathlib import Path
import math
import time
from urllib.parse import urlsplit
from urllib.error import HTTPError
from bulk_collect import HOSTS, SECTIONS, AGENT, discover_bulk, robots_policy, read_url
from corpus_audit import url_family
from political_graph import compile_graph
from geopolitical_attention import write_attention
from historical import period_of
from media_refresh import refresh as refresh_media

def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
def key(r): return (url_family(r['source']),r['language'])
def normalize(r,today):
    if r['text_origin']!='anchor' or not r['headline'].strip() or r['publication_date']>today:return None
    d=date.fromisoformat(r['publication_date'])
    if d.year<2008:return None
    try:period=period_of(r['publication_date'])
    except ValueError:period='pre2016' if d.year<2016 else 'other'
    # Keep only verified URL shape metadata, not slug-inferred text or invented dates.
    return dict(**{k:r[k] for k in ('source','office','language','section','publication_date','text_origin')},
                headline=r['headline'][:400],tone=None,period=period)
def merge(base, prior, incoming):
    seen={key(r):r for r in base}
    extra={}
    for r in [*prior,*incoming]:
        k=key(r)
        if k not in seen and k not in extra:extra[k]=r
    return sorted(extra.values(),key=lambda r:(r['publication_date'],r['source']),reverse=True)
def collect(today,pages=2):
    rows=[];checks=[]
    for office,host in HOSTS.items():
        base='https://'+host
        try:policy=robots_policy(base)
        except (OSError,ValueError) as e:
            checks.extend(dict(office=office,language=l,section=s,status='robots_unavailable') for l in ('en','hy') for s in SECTIONS)
            continue
        delay=max(1.5,policy.crawl_delay(AGENT) or 0,policy.crawl_delay('*') or 0)
        stopped=False
        for lang in ('en','hy'):
            for section in SECTIONS:
                status='ok';found=[]
                for i in range(pages):
                    u=f'{base}/{lang}/{section}/'+(f'page/{i}/' if i else '')
                    if stopped:status='access_limited';break
                    if not policy.can_fetch(AGENT,u):status='robots_disallowed';break
                    time.sleep(delay)
                    try:
                        new=discover_bulk(read_url(u),u)
                        if not new:status='empty';break
                        found.extend(x for r in new if (x:=normalize(r,today)) is not None)
                    except (OSError,ValueError) as e:
                        status='error'
                        if isinstance(e,HTTPError) and e.code in (403,429):stopped=True
                        break
                rows.extend(found);checks.append(dict(office=office,language=lang,section=section,status=status,records=len(found)))
    return rows,checks

def fetch_wdi(series, today):
    # WDI API: annual observations for Armenia; null means missing.
    link=f"https://api.worldbank.org/v2/country/ARM/indicator/{series['id']}?date=2008:{today[:4]}&format=json&per_page=100"
    payload=json.loads(read_url(link))
    if not isinstance(payload,list) or len(payload)!=2 or not isinstance(payload[1],list):raise ValueError('Unexpected WDI response')
    values={}
    for row in payload[1]:
        if row.get('countryiso3code')!='ARM' or row['indicator']['id']!=series['id']:raise ValueError('WDI identity mismatch')
        year=int(row['date']);v=row['value']
        if not 2008<=year<=int(today[:4]) or year in values:raise ValueError('WDI year mismatch')
        if v is not None and (not isinstance(v,(int,float)) or not math.isfinite(v)):raise ValueError('Invalid WDI value')
        values[year]=v
    if not any(v is not None for v in values.values()):raise ValueError('No valid observations')
    return dict(series,values={str(k):v for k,v in sorted(values.items())},origin='World Bank WDI API',snapshot_source=link,api_checked=today)
def refresh_wdi(seed,prior,today,reader=fetch_wdi):
    previous={s['id']:s for s in prior.get('series',[])}
    def one(s):
        last=previous.get(s['id'],s)
        try:return reader(s,today),True
        except (OSError,ValueError,TypeError,KeyError,IndexError):return last,False
    with ThreadPoolExecutor(max_workers=4) as pool:out=list(pool.map(one,seed['series']))
    return dict(seed,attempted=today,series=[s for s,_ in out]),sum(ok for _,ok in out)

def run(base_path,out,checkpoint,state,offline=False):
    base=load(base_path);out=Path(out);checkpoint=Path(checkpoint);state=Path(state)
    prior=load(checkpoint/'extra.json') if (checkpoint/'extra.json').exists() else []
    seed=load(out/'national-indicators.json');previous=load(checkpoint/'national-indicators.json') if (checkpoint/'national-indicators.json').exists() else seed
    now=datetime.now(timezone.utc).isoformat();today=now[:10]
    incoming,checks=([],[]) if offline else collect(today)
    extra=merge(base,prior,incoming)
    graph=compile_graph(base+extra)
    macro,wdi_ok=(previous,0) if offline else refresh_wdi(seed,previous,today)
    # Research and benchmark inputs remain byte-identical.
    save(out/'live-political-map.json',graph)
    write_attention(base+extra,out/'geopolitical-attention.json')
    save(out/'national-indicators.json',macro)
    save(state/'extra.json',extra)
    save(state/'national-indicators.json',macro)
    prior_media=load(checkpoint/'media.json')['records'] if (checkpoint/'media.json').exists() else []
    media=refresh_media(prior_media,today,offline)
    save(state/'media.json',media)
    save(out/'media.json',media)

    report=dict(attempted=now,added=len(extra),new_this_run=len(extra)-len(merge(base,prior,[])),baseline=len(base),total=len(base)+len(extra),
                latest=max(r['publication_date'] for r in base+extra),successful_listings=sum(c['status']=='ok' for c in checks),total_listings=12,
                wdi_series_updated=wdi_ok,wdi_series_total=len(macro['series']),checks=checks,media_articles=len(media['records']),media_added=media['added'],
                latest_sources=[{k:r[k] for k in ('source','headline','publication_date','office','language')} for r in extra[:15]],
                scope='Official listing metadata. Outcomes and coded statement reviews remain a frozen evidence sample. Not a real-time Kafka service.')
    save(out/'refresh-status.json',report)
    print({k:v for k,v in report.items() if k not in ('checks','latest_sources')},flush=True)
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('out');p.add_argument('--checkpoint',default='previous-refresh');p.add_argument('--state',default='refresh-state');p.add_argument('--offline',action='store_true');a=p.parse_args()
    run(a.base,a.out,a.checkpoint,a.state,a.offline)
