"""Directed Armenia -> product -> destination graph, without raw redistribution."""
import csv,sys,json,math,hashlib
from pathlib import Path
import pycountry
from acquire import PRODUCTS,url
EU=set('AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split())
assert len(EU)==27
def parse(body,p,y):
    d=json.loads(body); rows=d['data']
    assert len(rows)==d['count']<500 and not d.get('error')
    seen=set(); vals={};mass=[];world=None;rev=set()
    for r in rows:
        assert (r['reporterCode'],r['flowCode'],r['freqCode'],r['typeCode'],r['cmdCode'],r['refYear'],r['partner2Code'],r['motCode'],r['customsCode'])==(51,'X','A','C',p,y,0,0,'C00')
        assert r['partnerCode'] not in seen
        seen.add(r['partnerCode']);rev.add(r['classificationCode'])
        v=r['primaryValue'];k=r['partnerISO']
        assert math.isfinite(v) and v>=0
        if r['partnerCode']==0:world=v
        elif pycountry.countries.get(alpha_3=k):
            assert k not in vals
            vals[k]=v
            if k in EU:mass.append(r['netWgt'] if r['isNetWgtEstimated'] is False else None)
    if not world:return None
    assert len(rev)==1
    gap=world-math.fsum(vals.values())
    assert gap>=-0.05, (p,y,gap)
    if abs(gap)<0.05:gap=0
    return dict(year=y,hs6=p,revision=rev.pop(),world=world,unassigned=gap,eu=sum(v for k,v in vals.items() if k in EU),
                eu_kg=sum(mass) if mass and all(x is not None and x>0 for x in mass) else None,
                weights={k:v/world for k,v in vals.items() if v>0})
def snapshot(a):
    s=a['weights'];m=a['unassigned']/a['world'];h=sum(x*x for x in s.values());top=max(s,key=s.get)
    return {**{k:v for k,v in a.items() if k!='weights'},'eu_share_low':a['eu']/a['world'],'eu_share_high':a['eu']/a['world']+m,
            'observed_destinations':len(s),'leading_observed':top,'leading_share':s[top],'hhi_low':h,'hhi_high':h+2*m*s[top]+m*m}
def change(a,b):
    x,y=a['weights'],b['weights'];u=a['unassigned']/a['world'];v=b['unassigned']/b['world']
    diff={k:y.get(k,0)-x.get(k,0) for k in sorted(x.keys()|y.keys())}
    tv=sum(abs(i) for i in diff.values())/2
    lo=max(0,tv-(u+v)/2);hi=min(1,tv+(u+v)/2)
    d=b['eu']/b['world']-a['eu']/a['world']
    exact=(u==v==0)
    if exact:assert lo+1e-8>=abs(d)
    return dict(hs6=a['hs6'],start=a['year'],end=b['year'],tv_low=lo,tv_high=hi,
                eu_change_low=d-u,eu_change_high=d+v,within_bloc_turnover=tv-abs(d) if exact else None,
                eu_usd_change=b['eu']-a['eu'] if exact else None,
                outside_usd_change=b['world']-a['world']-b['eu']+a['eu'] if exact else None,
                largest_share_gain=max(diff,key=diff.get) if exact else None,
                largest_share_loss=min(diff,key=diff.get) if exact else None)
def write(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def run(root,out):
    out.mkdir(exist_ok=True,parents=True)
    data={};manifest=[]
    for p in PRODUCTS:
        for y in range(2017,2026):
            f=root/f'{p}-{y}.json'
            if not f.exists():continue
            b=f.read_bytes();a=parse(b,p,y)
            manifest.append(dict(url=url(p,y),sha256=hashlib.sha256(b).hexdigest(),rows=json.loads(b)['count'],usable=bool(a)))
            if a:data[p,y]=a
    snap=[snapshot(a) for a in data.values()]
    changes=[change(data[p,i],data[p,j]) for p in PRODUCTS for i,j in [(2021,2022),(2021,2025),(2019,2025)] if (p,i) in data and (p,j) in data]
    write(out/'annual.csv',snap);write(out/'changes.csv',changes);write(out/'sources.csv',manifest)
    mirror=[]
    with (Path(__file__).parent.parent/'eu_access/results/annual.csv').open() as f:
        for r in csv.DictReader(f):
            p,y=r['hs6'],int(r['year']);a=data.get((p,y))
            if r['partner']!='AM' or not a:continue
            am=a['eu_kg'];eu=float(r['kg']) if r['kg'] else None
            mirror.append(dict(hs6=p,year=y,am_outbound_kg=am,eu_inbound_kg=eu,gap_over_eu=am/eu-1 if eu and am and not a['unassigned'] else None))
    write(out/'mirror.csv',mirror)
    print(len(manifest),'responses',len(data),'usable',len(changes),'comparisons',len([s for s in snap if s['unassigned']]),'with residuals')
    for s in snap:
        if s['year'] in (2019,2021,2022,2025):print(s['hs6'],s['year'],*[round(s[k]/1e6,3) for k in ('world','eu')],round(s['eu_share_low']*100,1),s['leading_observed'],round(s['hhi_low'],3))
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
