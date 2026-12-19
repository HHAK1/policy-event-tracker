"""Collect public research series, official statistical data and broad administrative outlines.
Never infer missing observations or release tactical maps. Raw files retained in workflow artifact.
"""
import json, csv, io, zipfile, urllib.request, hashlib, math, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from macro_panel import CODES
OUT=Path('public-outcomes');OUT.mkdir(exist_ok=True)
WGI='https://datacatalogfiles.worldbank.org/ddh-published/0038026/DR0095947/WGI%202026%20Governance%20Estimates%20and%20Scores%20%281996-2025%29.xlsx'
SIPRI='https://www.sipri.org/sites/default/files/SIPRI-Milex-data-1949-2025_v1.2.xlsx'
WDI='https://databankfiles.worldbank.org/public/ddpext_download/WDI_CSV.zip'
NE='https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson'
CEC='https://res.elections.am/images/doc/reg20.06.21v_en.pdf'
GEO='https://www.geoboundaries.org/api/current/gbOpen/ARM/ADM1/'
def get(url,timeout=70):
    req=urllib.request.Request(url,headers={'User-Agent':'ArmeniaPolicyWatch AcademicResearch/1.0'})
    with urllib.request.urlopen(req,timeout=timeout) as f:return f.read()
def save(name,raw):
    (OUT/name).write_bytes(raw)
    print(name,len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
def write(name,d):save(name,json.dumps(d,ensure_ascii=False,separators=(',',':')).encode())
def spreadsheets():
    import openpyxl
    for name,url in [('wgi.xlsx',WGI),('sipri.xlsx',SIPRI)]:
        try:
            raw=get(url);save(name,raw)
            b=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
            print(name,b.sheetnames,flush=True)
            for s in b:
                print(s.title,s.max_row,s.max_column,flush=True)
                for r in list(s.iter_rows(min_row=1,max_row=8,max_col=min(18,s.max_column or 18),values_only=True)):
                    print(str(r)[:500],flush=True)
        except Exception as e:print(name,repr(e),flush=True)
def wbdata():
    ids=['MS.MIL.XPND.CD','MS.MIL.XPND.CN','MS.MIL.XPND.GD.ZS','MS.MIL.XPND.ZS','NY.GDP.MKTP.CD','FP.CPI.TOTL','FP.CPI.TOTL.ZG','VC.BTL.DETH','VC.IDP.TOCV','VC.IDP.TOTL.HE','SM.POP.REFG','SM.POP.REFG.OR','VC.IHR.PSRC.P5','SP.POP.TOTL']
    raw=get(WDI,120);z=zipfile.ZipFile(io.BytesIO(raw));a={}
    for n in z.namelist():
        if not n.lower().endswith('.csv'):continue
        with z.open(n) as f:
            for j in range(8):
                line=f.readline()
                if not line:break
                if {'Country Code','Indicator Code','1998','2025'}<=set(next(csv.reader([line.decode('utf-8-sig',errors='replace')]))):
                    with z.open(n) as ff:
                        t=io.TextIOWrapper(ff,encoding='utf-8-sig')
                        for _ in range(j):next(t)
                        for r in csv.DictReader(t):
                            if r['Country Code'] in ('ARM','AZE','GEO') and r['Indicator Code'] in ids:
                                a.setdefault(r['Country Code'],{})[r['Indicator Code']]={str(y):float(r[str(y)]) if r.get(str(y)) else None for y in range(1998,2026)}
                    break
    assert len(a.get('ARM',{}))>=10
    write('wdi-extra.json',{'source':WDI,'sha256':hashlib.sha256(raw).hexdigest(),'retrieved':datetime.now(timezone.utc).isoformat(),'data':a})
def borders():
    raw=get(NE);geo=json.loads(raw)
    countries=[x for x in geo['features'] if x['properties'].get('ADM0_A3') in ('ARM','AZE','GEO','TUR','IRN','RUS')]
    # Only broad outlines of sovereign countries, no military control lines or facilities.
    write('countries.json',{'source':NE,'sha256':hashlib.sha256(raw).hexdigest(),'features':[{'id':x['properties']['ADM0_A3'],'name':x['properties'].get('ADMIN'),'geometry':x['geometry']} for x in countries]})
def marzes():
    meta=json.loads(get(GEO));print('geo metadata',str(meta)[:1800],flush=True)
    spec=meta[0] if isinstance(meta,list) else meta
    url=spec.get('simplifiedGeometryGeoJSON') or spec.get('gjDownloadURL')
    raw=get(url);d=json.loads(raw)
    if not len(d['features'])==11:raise ValueError('expected 11 regions')
    write('marzes.json',{'source':url,'metadata':spec,'sha256':hashlib.sha256(raw).hexdigest(),'features':[{'name':x['properties']['shapeName'],'geometry':x['geometry']} for x in d['features']]})
def cec():
    save('cec.pdf',get(CEC))
def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs={pool.submit(fn):fn.__name__ for fn in (spreadsheets,wbdata,borders,marzes,cec)}
        for job in as_completed(jobs):
            try:job.result()
            except Exception as e:print(jobs[job],repr(e),flush=True)
    assert any(OUT.iterdir()),'no data collected'
if __name__=='__main__':main()
