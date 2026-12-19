"""Frozen Armenian-reported annual total merchandise trade from UN Comtrade.

Preview is limited to 500 records and one year. Never substitute absent rows with
zero or concatenate capped responses. Source response hashes and record counts
are retained; missing years and reasons remain visible in the derived extract.
"""
from __future__ import annotations
import argparse, datetime, gzip, hashlib, json, math, os, ssl, time
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError

URL='https://comtradeapi.un.org/public/v1/preview/C/A/HS'
QUERY='period={year}&reporterCode=51&cmdCode=TOTAL&flowCode=X,M&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true'
START,END=2008,2025

def endpoint(year):return URL+'?'+QUERY.format(year=year)
def compile_year(year,raw):
    p=json.loads(raw)
    if p.get('error'):raise ValueError('Provider returned an error')
    data=p.get('data')
    if not isinstance(data,list) or p.get('count')!=len(data) or len(data)>=500:
        raise ValueError('Incomplete/capped response')
    if not data:return {'status':'no records','source':endpoint(year),'sha256':hashlib.sha256(raw).hexdigest(),'count':0,'rows':[]}
    rows=[];seen=set()
    for r in data:
        if not (r['refYear']==year and r['reporterCode']==51 and r['cmdCode']=='TOTAL' and r['partner2Code']==0 and r['customsCode']=='C00' and r['motCode']==0 and r['flowCode'] in ('X','M') and r['typeCode']=='C' and r['freqCode']=='A'):
            raise ValueError('Unexpected dimensions')
        k=(r['partnerCode'],r['flowCode'])
        if k in seen:raise ValueError('Duplicate partner and flow')
        seen.add(k)
        v=r['primaryValue']
        if not isinstance(v,(int,float)) or not math.isfinite(v) or v<0:raise ValueError('Invalid value')
        rows.append([r['partnerCode'],r['partnerISO'],r['partnerDesc'],r['flowCode'],v,r['isReported'],r['isAggregate'],r['classificationCode']])
    if not {(0,'X'),(0,'M')}<=seen:raise ValueError('Missing world denominator')
    rows.sort(key=lambda r:(r[0],r[3]))
    return {'status':'retained','source':endpoint(year),'sha256':hashlib.sha256(raw).hexdigest(),'count':len(rows),'rows':rows}

def verify(p):
    assert p['schema']=='apw-trade-network-v1' and p['provider']=='United Nations Comtrade' and p['reporter']=='ARM'
    assert list(p['years'])==list(map(str,range(START,END+1)))
    for y,a in p['years'].items():
        assert a['source']==endpoint(int(y))
        assert a['status'] in {'retained','no records','unavailable'}
        rows=a['rows'];assert a['count']==len(rows)<500
        if a['status']!='retained':
            assert not rows
            continue
        assert len(a['sha256'])==64
        keys=set();world={}
        for code,iso,name,flow,v,reported,aggregate,classification in rows:
            assert isinstance(code,int) and isinstance(iso,str) and isinstance(name,str) and flow in ('X','M') and math.isfinite(v) and v>=0 and isinstance(reported,bool) and isinstance(aggregate,bool) and isinstance(classification,str)
            assert (code,flow) not in keys;keys.add((code,flow))
            if code==0:world[flow]=v
        assert set(world)=={'X','M'} and all(v>0 for v in world.values())
        assert all(r[4]<=world[r[3]]*1.000001 for r in rows)
    return True

def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return json.load(f)
def save(p,path):
    Path(path).write_bytes(gzip.compress(json.dumps(p,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),mtime=0))
def collect(path,cache,delay):
    cache=Path(cache);cache.mkdir(parents=True,exist_ok=True)
    ctx=ssl.create_default_context(cafile=os.environ.get('CODEX_PROXY_CERT'))
    p={'schema':'apw-trade-network-v1','provider':'United Nations Comtrade','reporter':'ARM','retrieved':str(datetime.date.today()),'unit':'current USD','source':'https://comtrade.un.org/en/api-docs','years':{}}
    for y in range(START,END+1):
        f=cache/f'{y}.json'
        if f.exists():
            a=compile_year(y,f.read_bytes())
        else:
            a=None;reason=''
            for attempt in range(2):
                try:
                    with urlopen(endpoint(y),timeout=25,context=ctx) as r:raw=r.read()
                    a=compile_year(y,raw);f.write_bytes(raw);break
                except (HTTPError,URLError,TimeoutError,ValueError) as e:
                    reason='HTTP '+str(e.code) if isinstance(e,HTTPError) else type(e).__name__
                    if attempt==0 and isinstance(e,HTTPError) and e.code==429:
                        retry=e.headers.get('Retry-After','10')
                        try:seconds=max(10,int(retry))
                        except ValueError:seconds=10
                        if seconds>45:break
                        print(y,'rate limited; waiting',seconds,flush=True);time.sleep(seconds);continue
                    break
            if a is None:a={'status':'unavailable','source':endpoint(y),'reason':reason,'count':0,'rows':[]}
            time.sleep(delay)
        p['years'][str(y)]=a
        print(y,a['status'],a['count'],flush=True)
    verify(p);save(p,path)
    print('Retained',sum(a['status']=='retained' for a in p['years'].values()),'annual snapshots',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('path');parser.add_argument('--verify',action='store_true');parser.add_argument('--cache',default='/tmp/apw-trade-raw');parser.add_argument('--delay',type=float,default=2)
    a=parser.parse_args()
    if a.verify:verify(read(a.path));print('Trade extract verified')
    else:collect(a.path,a.cache,a.delay)
