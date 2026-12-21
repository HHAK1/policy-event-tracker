"""Decode sparse JSON-stat with explicit coordinate checks. No external dependencies."""
from collect import PRODUCTS,ORIGINS,source
from pathlib import Path
import math,csv,json,hashlib,sys
MONTHS=[f'{y}-{m:02}' for y in range(2017,2026) for m in range(1,13)]
def decode(d,p,origins=ORIGINS):
    dims=d['id']
    expected=dict(freq=['M'],reporter=['EU27_2020'],partner=origins,product=[p],flow=['1'],time=MONTHS)
    if d['source']!='ESTAT' or set(dims)!=set(expected)|{'indicators'} or len(dims)!=7:raise ValueError('dimensions')
    idx={k:d['dimension'][k]['category']['index'] for k in dims}
    if d['dimension']['flow']['category']['label']['1']!='IMPORT':raise ValueError('flow')
    for k,n in zip(dims,d['size'],strict=True):
        if sorted(idx[k].values())!=list(range(n)) or (k in expected and set(idx[k])!=set(expected[k])): raise ValueError(k)
    if d.get('status'):raise ValueError('review flags before use')
    def get(o,t,i):
        pos=0
        key=dict(freq='M',reporter='EU27_2020',partner=o,product=p,flow='1',time=t,indicators=i)
        for k,n in zip(dims,d['size']):pos=pos*n+idx[k][key[k]]
        x=d['value'].get(str(pos))
        if x is not None and (not math.isfinite(x) or x<0):raise ValueError('value')
        return x
    for o in origins:
        for t in MONTHS:
            v,q=get(o,t,'VALUE_IN_EUROS'),get(o,t,'QUANTITY_IN_100KG')
            yield o,p,t,v,None if q is None else 100*q
def summarize(rows,origins=ORIGINS,products=PRODUCTS):
    a=[]
    for o in origins:
        for p in products:
            for y in range(2017,2026):
                z=[(v,q) for i,j,t,v,q in rows if (i,j,t[:4])==(o,p,str(y))]
                if len(z)!=12:raise ValueError('missing grid')
                ok=sum(bool(v and q) for v,q in z)
                v,q,u=None,None,None
                if ok==12:
                    v=sum(x for x,_ in z);q=sum(x for _,x in z);u=v/q
                a.append((o,p,y,sum(x is not None for x,_ in z),sum(x is not None for _,x in z),ok,v,q,u))
    return a
def write(path,headers,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(headers.split());w.writerows(rows)
def run(root,out):
    out.mkdir(exist_ok=True,parents=True)
    rows=[];meta=[]
    for p in PRODUCTS:
        b=(root/(p+'.json')).read_bytes();d=json.loads(b)
        meta.append(dict(product=p,source=source(p),updated=d['updated'],sha256=hashlib.sha256(b).hexdigest()))
        rows.extend(decode(d,p))
    if len(set(r[:3] for r in rows))!=2592:raise ValueError('non-unique')
    (out/'sources.json').write_text(json.dumps(meta,indent=2)+'\n')
    write(out/'monthly.csv','partner hs6 month eur kg',rows)
    a=summarize(rows)
    write(out/'annual.csv','partner hs6 year value_months mass_months paired_positive_months eur kg eur_per_kg',a)
    print('positive pairs',sum(r[5] for r in a))
    for p in PRODUCTS:
        print(p,{o:sum(r[5] for r in a if r[:2]==(o,p)) for o in ORIGINS})
        pair=[r for r in a if r[:2]==('AM',p) and r[2] in [2021,2022]]
        print(pair)
        if all(r[5]==12 for r in pair):print([round(100*(pair[1][k]/pair[0][k]-1),2) for k in (6,7,8)])
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
