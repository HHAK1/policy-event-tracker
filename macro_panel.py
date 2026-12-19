"""Reproducible, fixed-cohort annual WDI extraction; no imputation or selection by results."""
import csv, io, json, math, sys, urllib.request, zipfile, hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
CODES=['ARM','AZE','BLR','EST','GEO','KAZ','KGZ','LVA','LTU','MDA','RUS','TJK','TKM','UKR','UZB','WLD']
INDICATORS=['NY.GDP.MKTP.KD.ZG','NY.GDP.PCAP.KD.ZG','NY.GDP.PCAP.KD','NY.GDP.PCAP.PP.KD','NE.CON.PRVT.PC.KD.ZG','SL.UEM.TOTL.ZS','SL.EMP.TOTL.SP.ZS','SP.DYN.LE00.IN','SH.DYN.MORT','SI.POV.UMIC','SI.POV.NAHC','SI.POV.GINI','FP.CPI.TOTL.ZG','NY.GDP.DEFL.KD.ZG','NE.GDI.FTOT.ZS','NE.EXP.GNFS.ZS','NE.EXP.GNFS.KD.ZG','NE.IMP.GNFS.ZS','GC.DOD.TOTL.GD.ZS','GC.BAL.CASH.GD.ZS','GC.TAX.TOTL.GD.ZS','MS.MIL.XPND.GD.ZS','SP.POP.TOTL','SM.POP.NETM','SP.DYN.TFRT.IN','SE.SEC.ENRR','SH.XPD.CHEX.GD.ZS','SL.GDP.PCAP.EM.KD']
START,END=1998,2025
BULK=['https://databank.worldbank.org/data/download/WDI_CSV.zip','https://databankfiles.worldbank.org/public/ddpext_download/WDI_CSV.zip']
def read(url,timeout=60):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ArmeniaPolicyWatch AcademicResearch/1.0'}),timeout=timeout) as f:return f.read()
def blank():return {c:{i:{str(y):None for y in range(START,END+1)} for i in INDICATORS} for c in CODES}
def val(x):
    if x in (None,''):return None
    v=float(x)
    if not math.isfinite(v):raise ValueError('nonfinite observation')
    return v
def bulk(url):
    raw=read(url,100)
    z=zipfile.ZipFile(io.BytesIO(raw))
    ns=[]
    print('bulk archive members',z.namelist()[:20],flush=True)
    for n in z.namelist():
        if not n.lower().endswith('.csv'):continue
        with z.open(n) as f:
            # DataBank varies member names and sometimes precedes headers with metadata rows.
            for line in range(8):
                rawline=f.readline()
                if not rawline:break
                cols=next(csv.reader([rawline.decode('utf-8-sig',errors='replace')]))
                if {'Country Code','Indicator Code','1998','2024'}<=set(cols):
                    ns.append((n,line));break
    if len(ns)!=1:raise ValueError('WDI data file not found: '+str(ns))
    d=blank();seen=set()
    with z.open(ns[0][0]) as f:
        txt=io.TextIOWrapper(f,encoding='utf-8-sig')
        for _ in range(ns[0][1]):next(txt)
        for r in csv.DictReader(txt):
            c=r['Country Code'];i=r['Indicator Code']
            if c in CODES and i in INDICATORS:
                if (c,i) in seen:raise ValueError('duplicate country indicator')
                seen.add((c,i));d[c][i]={str(y):val(r.get(str(y))) for y in range(START,END+1)}
    return d,{'method':'WDI bulk CSV','url':url,'sha256':hashlib.sha256(raw).hexdigest(),'rows':len(seen)}
def api_group(ids):
    url='https://api.worldbank.org/v2/country/'+';'.join(CODES)+'/indicator/'+';'.join(ids)+'?source=2&date=1998:2025&format=json&per_page=20000'
    raw=read(url,35);p=json.loads(raw)
    if not isinstance(p,list) or len(p)!=2 or not isinstance(p[1],list) or int(p[0]['pages'])!=1:raise ValueError('Unexpected WDI response')
    d={};seen=set()
    for r in p[1]:
        c,i,y=r['countryiso3code'],r['indicator']['id'],r['date'];k=(c,i,y)
        if c not in CODES or i not in ids or not START<=int(y)<=END or k in seen:raise ValueError('API unexpected row')
        seen.add(k);d[k]=val(r['value'])
    return d,{'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'rows':len(seen)}
def api():
    d=blank();sources=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(api_group,INDICATORS[k:k+4]) for k in range(0,len(INDICATORS),4)]
        for fut in as_completed(futures):
            try:
                rows,source=fut.result();sources.append(source)
                for (c,i,y),v in rows.items():d[c][i][y]=v
            except Exception as e:print('API group error',repr(e),flush=True)
    return d,{'method':'WDI API v2','sources':sources}
def coverage(d,c,i):return sum(v is not None for v in d[c][i].values())
def valid(d):
    return sum(coverage(d,'ARM',i)>=15 for i in INDICATORS)>=10 and sum(coverage(d,c,'NY.GDP.PCAP.KD.ZG')>=20 for c in CODES[1:-1])>=8
def verify(p):
    assert p['schema']=='apw-macro-panel-v1' and p['countries']==CODES and p['indicators']==INDICATORS
    d=p['data'];assert set(d)==set(CODES)
    for c in CODES:
        assert set(d[c])==set(INDICATORS)
        for i in INDICATORS:
            assert set(d[c][i])=={str(y) for y in range(START,END+1)}
            assert all(v is None or isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v) for v in d[c][i].values())
    assert valid(d),'Insufficient coverage; no publish'
    assert p['provenance']['method'] in ('WDI bulk CSV','WDI API v2')
    return p
def main(out):
    # Race the official bulk and API routes, prefer bulk if it works (single consistent vintage).
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs=[pool.submit(bulk,url) for url in BULK]+[pool.submit(api)]
        candidates=[]
        for fut in as_completed(jobs):
            try:
                d,source=fut.result();print('source',source['method'],source.get('url',''), 'ARM series available',sum(coverage(d,'ARM',i)>0 for i in INDICATORS),flush=True)
                if valid(d):candidates.append((d,source))
            except Exception as e:print('download error',repr(e),flush=True)
    if not candidates:raise RuntimeError('No valid WDI panel')
    d,source=max(candidates,key=lambda x:(sum(coverage(x[0],c,i) for c in CODES for i in INDICATORS),x[1]['method']=='WDI bulk CSV'))
    p=verify({'schema':'apw-macro-panel-v1','retrieved':datetime.now(timezone.utc).isoformat(),'countries':CODES,'indicators':INDICATORS,'provenance':source,'data':d})
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(json.dumps(p,separators=(',',':'))+'\n')
    print('retained observations',sum(coverage(d,c,i) for c in CODES for i in INDICATORS),'ARM',sum(coverage(d,'ARM',i) for i in INDICATORS),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='verify':verify(json.loads(Path(sys.argv[2]).read_text()));print('Macro panel verified')
    else:main(sys.argv[1])
