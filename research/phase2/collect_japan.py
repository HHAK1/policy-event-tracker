"""Public Comtrade preview, bounded explicit dimensions, missingness and hashes retained.
No event-outcome selection. Run from repository root. See DESIGN.md.
"""
import argparse, datetime, hashlib, json, math, time
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError,URLError
from concurrent.futures import ThreadPoolExecutor,as_completed
COUNTRIES={'ARM':51,'AZE':31,'BLR':112,'EST':233,'GEO':268,'KAZ':398,'KGZ':417,
           'LVA':428,'LTU':440,'MDA':498,'TJK':762,'TKM':795,'UKR':804,'UZB':860,
           'ALB':8,'SRB':688,'MNE':499}
PRODUCTS=['8703','8704','8708','8407','8418','8450','8471','8504']
YEARS=list(range(2003,2016))
ROOT='https://comtradeapi.un.org/public/v1/preview/C/A/HS'
def query(y,codes,products,flow,partners):
    return ROOT+f"?period={y}&reporterCode={','.join(map(str,codes))}&cmdCode={','.join(products)}&flowCode={flow}&partnerCode={','.join(map(str,partners))}&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true"
def parse(raw,y,codes,products,flow,partners):
    p=json.loads(raw);rs=p.get('data')
    if p.get('error') or not isinstance(rs,list) or p.get('count')!=len(rs) or len(rs)>=500:raise ValueError('Provider error, missing or capped response')
    seen=set();rows=[]
    for r in rs:
        key=(r['reporterCode'],str(r['cmdCode']),r['partnerCode'])
        if (key in seen or key[0] not in codes or key[1] not in products or key[2] not in partners
            or r['refYear']!=y or r['flowCode']!=flow or r['typeCode']!='C' or r['freqCode']!='A'
            or r['partner2Code']!=0 or r['customsCode']!='C00' or r['motCode']!=0):raise ValueError('Unexpected dimensions or duplicate')
        val=r.get('primaryValue')
        if not isinstance(val,(int,float)) or not math.isfinite(val) or val<0:raise ValueError('Invalid primary value')
        seen.add(key)
        rows.append(dict(year=y,reporter=key[0],product=key[1],partner=key[2],flow=flow,
                         value=val,classification=r.get('classificationCode'),qty=r.get('qty'),
                         qty_unit_code=r.get('qtyUnitCode'),qty_unit_abbr=r.get('qtyUnitAbbr'),
                         estimated_qty=r.get('isQtyEstimated'),net_weight=r.get('netWgt'),
                         is_reported=r.get('isReported'),is_aggregate=r.get('isAggregate')))
    return sorted(rows,key=lambda a:(a['reporter'],a['product'],a['partner']))
def download(job,cache):
    y,codes,products,flow,partners=job
    u=query(*job);key=hashlib.sha256(u.encode()).hexdigest();p=cache/(key+'.json')
    reason=''
    for i in range(2):
        try:
            if p.exists():raw=p.read_bytes()
            else:
                with urlopen(Request(u,headers={'User-Agent':'PSL research reproducible data collection'}),timeout=35) as f:raw=f.read()
            rows=parse(raw,*job)
            if not p.exists():p.write_bytes(raw)
            time.sleep(.65)
            return {'source':u,'status':'retained' if rows else 'no records','count':len(rows),'sha256':hashlib.sha256(raw).hexdigest(),'rows':rows}
        except (HTTPError,URLError,TimeoutError,ValueError,KeyError) as e:
            reason='HTTP '+str(e.code) if isinstance(e,HTTPError) else str(e)[:150]
            if isinstance(e,HTTPError) and e.code==429:
                try: delay=max(10,int(e.headers.get('Retry-After','20')))
                except ValueError: delay=20
                if delay<=60 and i==0:time.sleep(delay);continue
            if i==0 and isinstance(e,(URLError,TimeoutError)) and not isinstance(e,HTTPError):time.sleep(3);continue
            break
    return {'source':u,'status':'unavailable','count':0,'reason':reason,'rows':[]}
def collect(dest,cache):
    cache.mkdir(parents=True,exist_ok=True);dest.mkdir(parents=True,exist_ok=True)
    codes=list(COUNTRIES.values());groups=[codes[i:i+5] for i in range(0,len(codes),5)]
    products=[PRODUCTS[:4],PRODUCTS[4:]]
    jobs=[(y,g,p,'M',[0,392]) for y in YEARS for g in groups for p in products]
    jobs += [(y,[392],p,'X',[0]) for y in YEARS for p in products]
    results=[]
    # Two sequential streams limit rate; do not circumvent throttling.
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures={pool.submit(download,j,cache):j for j in jobs}
        for f in as_completed(futures):
            j=futures[f];r=f.result();results.append(r)
            print(j[0],j[1],j[2],j[3],r['status'],r['count'],r.get('reason',''),flush=True)
    results.sort(key=lambda r:r['source'])
    rows=[x for r in results for x in r['rows']]
    keys=[(r['year'],r['reporter'],r['product'],r['partner'],r['flow']) for r in rows]
    if len(set(keys))!=len(keys):raise ValueError('Duplicate cross-query rows')
    pack={'schema':'apw-phase2-japan-v1','source':'UN Comtrade public preview API','retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'countries':COUNTRIES,'products':PRODUCTS,'years':YEARS,'queries':results}
    (dest/'japan_panel.json').write_text(json.dumps(pack,allow_nan=False),encoding='utf-8')
    print('TOTAL',len(results),'queries',sum(r['status']=='retained' for r in results),'retained',len(rows),'rows',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dest',type=Path,default=Path('phase2-output'));p.add_argument('--cache',type=Path,default=Path('phase2-raw'));a=p.parse_args();collect(a.dest,a.cache)
