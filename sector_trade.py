"""Frozen product-level UN Comtrade observations and descriptive exposure diagnostics.
No imputation: each query has explicit coverage, source and status. No causal inference.
"""
from __future__ import annotations
import argparse, datetime, gzip, hashlib, json, math, os, ssl, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from trade_network import read as read_trade
from un_vote_research import read as read_votes
from geopolitical_regimes import ROOT, VOTE_PATH, TRADE_PATH, sha

OUTPUT=ROOT/'data/sector_trade.json.gz'
SCHEMA='apw-sector-trade-v1'
YEARS=list(range(2019,2026))
DETAIL_YEARS=[2021,2022,2023,2024,2025]
# Deliberate theory-led sample; no claim that these are all critical goods.
PRODUCTS={'10':'Cereals','27':'Mineral fuels','30':'Pharmaceuticals','31':'Fertilizers',
          '71':'Precious stones/metals and articles','84':'Machinery','85':'Electrical machinery','87':'Vehicles',
          '1001':'Wheat and meslin','2711':'Petroleum gases and other gaseous hydrocarbons',
          '3004':'Medicaments in measured doses or retail packs','7108':'Gold, unwrought/semi-manufactured/powder',
          '7102':'Diamonds'}
URL='https://comtradeapi.un.org/public/v1/preview/C/A/HS'
def endpoint(year,product):
    # For AG2 explicitly query the World and Russia; for one commodity
    # query all partners including World. Both flows.
    return (URL+f'?period={year}&reporterCode=51&cmdCode={product}&flowCode=X,M'
            +('&partnerCode=0,643' if product=='AG2' else '')
            +'&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true')
def compile_response(year,product,raw):
    p=json.loads(raw)
    if p.get('error'):raise ValueError('Provider returned an error')
    ds=p.get('data')
    if not isinstance(ds,list) or p.get('count')!=len(ds) or len(ds)>=500:raise ValueError('Missing or capped response')
    keys=set();rows=[];classifications=set()
    for r in ds:
        cmd=str(r['cmdCode']); flow=r['flowCode'];code=r['partnerCode']
        valid=(r['typeCode']=='C' and r['freqCode']=='A' and r['refYear']==year and r['reporterCode']==51
               and r['partner2Code']==0 and r['customsCode']=='C00' and r['motCode']==0 and flow in ('X','M')
               and (len(cmd)==2 and cmd.isdigit() and code in (0,643) if product=='AG2' else cmd==product))
        if not valid:raise ValueError('Unexpected dimensions')
        k=(cmd,code,flow)
        if k in keys:raise ValueError('Duplicate commodity-partner-flow')
        keys.add(k);v=r['primaryValue'];classification=r['classificationCode'];classifications.add(classification)
        if not isinstance(v,(int,float)) or not math.isfinite(v) or v<0:raise ValueError('Invalid primaryValue')
        rows.append([cmd,code,r['partnerISO'],r['partnerDesc'],flow,v,classification,r['isReported'],r['isAggregate']])
    if len(classifications)>1:raise ValueError('Mixed classification')
    if not rows:return {'status':'no records','source':endpoint(year,product),'sha256':hashlib.sha256(raw).hexdigest(),'count':0,'rows':[]}
    rows.sort(key=lambda r:(r[0],r[1],r[4]))
    return {'status':'retained','source':endpoint(year,product),'sha256':hashlib.sha256(raw).hexdigest(),'count':len(rows),'rows':rows}

def collect_one(year,product,cache):
    path=cache/f'{year}-{product}.json'
    if path.exists():
        return compile_response(year,product,path.read_bytes())
    ctx=ssl.create_default_context(cafile=os.environ.get('CODEX_PROXY_CERT'))
    reason='unknown'
    for attempt in range(2):
        try:
            with urlopen(endpoint(year,product),timeout=30,context=ctx) as r:raw=r.read()
            a=compile_response(year,product,raw);path.write_bytes(raw);time.sleep(.4);return a
        except (HTTPError,URLError,TimeoutError,ValueError) as e:
            reason='HTTP '+str(e.code) if isinstance(e,HTTPError) else type(e).__name__
            if isinstance(e,HTTPError) and e.code==429:
                try:delay=max(10,int(e.headers.get('Retry-After','15')))
                except ValueError:delay=15
                if delay>60:break
                if attempt==0:time.sleep(delay);continue
            if attempt==0 and not isinstance(e,ValueError):time.sleep(3);continue
            break
    return {'status':'unavailable','source':endpoint(year,product),'reason':reason,'count':0,'rows':[]}
def collect(cache,workers=3):
    cache=Path(cache);cache.mkdir(parents=True,exist_ok=True)
    jobs=[(y,'AG2') for y in YEARS]+[(y,c) for y in DETAIL_YEARS for c in PRODUCTS]
    results={}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(collect_one,y,c,cache):(y,c) for y,c in jobs}
        for f in as_completed(futures):
            y,c=futures[f];a=f.result();results[(y,c)]=a
            print(y,c,a['status'],a['count'],flush=True)
    return {str(y):{c:results[(y,c)] for yy,c in jobs if yy==y} for y in YEARS}

def side(r):return r[4]
def ratio(a,b):return a/b if a is not None and b is not None and b>0 else None
def decompose_two(a,b):
    # Two mutually exclusive groups HS71 and remaining gross flow. Exactly
    # decompose change in total Russia share into trade composition and sourcing.
    w0,w1=a['group_share'],b['group_share'];g0,g1=a['group_russia_share'],b['group_russia_share'];r0,r1=a['rest_russia_share'],b['rest_russia_share']
    mix=(w1-w0)*((g0+g1)-(r0+r1))/2
    within=(w0+w1)/2*(g1-g0)+(2-w0-w1)/2*(r1-r0)
    return {'mix':mix,'within':within,'delta':b['russia_share']-a['russia_share']}

def aggregate_panel(raw,trade):
    result={f:[] for f in ('M','X')}
    for y in YEARS:
        chunk=raw[str(y)]['AG2']; totals=trade['years'][str(y)]
        tab={(r[0],r[3]):r[4] for r in totals['rows']}
        rows=chunk['rows']; vals={(r[0],r[1],r[4]):r[5] for r in rows}
        for f in ('M','X'):
            w=tab.get((0,f));r=tab.get((643,f));gw=vals.get(('71',0,f));gr=vals.get(('71',643,f))
            out={'year':y,'status':chunk['status'],'world':w,'russia':r,'russia_share':ratio(r,w),
                 'group_world':gw,'group_russia':gr,'group_share':ratio(gw,w),'group_russia_share':ratio(gr,gw),
                 'rest_world':None,'rest_russia':None,'rest_russia_share':None,'chapter_coverage_world':None,
                 'chapter_coverage_russia':None,'top_russia_chapters':[]}
            if w and r and rows:
                wc=math.fsum(x[5] for x in rows if x[1]==0 and x[4]==f);rc=math.fsum(x[5] for x in rows if x[1]==643 and x[4]==f)
                out['chapter_coverage_world']=wc/w;out['chapter_coverage_russia']=rc/r
                out['top_russia_chapters']=[[x[0],x[5],ratio(x[5],r)] for x in sorted([x for x in rows if x[1]==643 and x[4]==f],key=lambda x:-x[5])[:15]]
            if (all(x is not None for x in (w,r,gw,gr)) and 0<gw<w and 0<=gr<=r and gr<=gw and r-gr<=w-gw
                and abs(out['chapter_coverage_world']-1)<.001 and abs(out['chapter_coverage_russia']-1)<.001):
                out.update(rest_world=w-gw,rest_russia=r-gr,rest_russia_share=(r-gr)/(w-gw))
            result[f].append(out)
    changes={}
    for f,arr in result.items():
        changes[f]=[]
        for a,b in zip(arr,arr[1:]):
            if all(x['rest_russia_share'] is not None for x in (a,b)):
                d=decompose_two(a,b);assert abs(d['mix']+d['within']-d['delta'])<1e-10
                changes[f].append({'from':a['year'],'to':b['year'],**d})
    return result,changes

def detail_panel(raw,known):
    detail={}
    for product,label in PRODUCTS.items():
        detail[product]={'label':label,'years':{}}
        for y in DETAIL_YEARS:
            chunk=raw[str(y)][product]
            detail[product]['years'][str(y)]={}
            for f in ('M','X'):
                rs=[r for r in chunk['rows'] if r[4]==f]
                world=next((r[5] for r in rs if r[1]==0),None)
                partners=sorted([r for r in rs if r[2] in known and r[1]!=0 and r[2]!='ARM'],key=lambda x:(-x[5],x[1]))
                status=chunk['status'] if world is not None else 'world denominator missing'
                if world is None or world<=0: detail[product]['years'][str(y)][f]={'status':status,'world':world,'rows':[]};continue
                total=math.fsum(x[5] for x in partners)
                # Reconciliation can fail for anomalous trade records. Retain but do not
                # present an HHI interval/partner shares if reported country flows exceed world.
                if total>world*(1+1e-7):detail[product]['years'][str(y)][f]={'status':'country total exceeds world','world':world,'rows':[]};continue
                shares=[(r[2],r[3],r[5],min(1,r[5]/world)) for r in partners]
                hhi=math.fsum(r[3]**2 for r in shares);coverage=min(1,total/world);resid=max(0,1-coverage)
                detail[product]['years'][str(y)][f]={'status':'retained','world':world,'coverage':coverage,
                    'hhi_low':hhi,'hhi_high':hhi+resid**2,'rows':[list(x) for x in shares],
                    'classification':rs[0][6],'russia_share':next((r[3] for r in shares if r[0]=='RUS'),None)}
    return detail
def build(raw,trade,votes):
    known=set(votes['country_codes'])
    d,ch=aggregate_panel(raw,trade);detail=detail_panel(raw,known)
    return {'schema':SCHEMA,'provider':'United Nations Comtrade','retrieved':'2026-12-20','unit':'current USD',
            'source':'https://comtrade.un.org/en/api-docs','source_hashes':{'trade':sha(TRADE_PATH),'votes':sha(VOTE_PATH)},
            'years':YEARS,'detail_years':DETAIL_YEARS,'raw':raw,'aggregate':d,'changes':ch,'detail':detail}
def verify(p):
    assert p['schema']==SCHEMA and p['source_hashes']=={'trade':sha(TRADE_PATH),'votes':sha(VOTE_PATH)}
    assert p['years']==YEARS and p['detail_years']==DETAIL_YEARS
    for y,queries in p['raw'].items():
        assert set(queries)==({'AG2'}|set(PRODUCTS) if int(y) in DETAIL_YEARS else {'AG2'})
        for product,v in queries.items():
            assert v['source']==endpoint(int(y),product) and v['count']==len(v['rows'])<500
            assert v['status'] in {'retained','no records','unavailable'}
            if v['status']=='retained':assert len(v['sha256'])==64 and v['count']>0
            else:assert not v['rows']
    for f,rows in p['aggregate'].items():
        assert [x['year'] for x in rows]==YEARS
        for x in rows:
            if x['rest_russia_share'] is not None:
                assert abs(x['group_share']*x['group_russia_share']+(1-x['group_share'])*x['rest_russia_share']-x['russia_share'])<1e-10
        for d in p['changes'][f]:assert abs(d['mix']+d['within']-d['delta'])<1e-10
    for z in p['detail'].values():
        for a in z['years'].values():
            for d in a.values():
                if d['status']!='retained':continue
                assert 0<=d['coverage']<=1 and 0<=d['hhi_low']<=d['hhi_high']<=1+1e-7
                assert abs(sum(x[3] for x in d['rows'])-d['coverage'])<1e-6
                assert all(0<=x[3]<=1 and x[2]>=0 for x in d['rows'])
    return True
def read(path=OUTPUT):
    with gzip.open(path,'rt',encoding='utf8') as f:return json.load(f)
def save(p,path=OUTPUT):Path(path).write_bytes(gzip.compress(json.dumps(p,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),mtime=0))
def main():
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a.add_argument('--cache',default='/tmp/apw-sector-raw');a.add_argument('--workers',type=int,default=3);args=a.parse_args()
    if args.verify:verify(read());print('Sector trade source lineage and accounting identities verified');return
    p=build(collect(args.cache,args.workers),read_trade(TRADE_PATH),read_votes(VOTE_PATH));verify(p);save(p)
    print('retained queries',sum(a['status']=='retained' for y in p['raw'].values() for a in y.values()),'of',sum(len(q) for q in p['raw'].values()))
    for f,rows in p['aggregate'].items():
        print(f,[(x['year'],x['russia_share'],x['rest_russia_share'],x['group_share'],x['chapter_coverage_world'],x['chapter_coverage_russia']) for x in rows])
        print(p['changes'][f])
    for c in PRODUCTS:
        d=p['detail'][c]['years']['2024'];print(c,[(f,a.get('world'),a.get('rows',[])[:2]) for f,a in d.items()])
if __name__=='__main__':main()
