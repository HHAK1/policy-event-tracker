"""World Bank API country-year panel. Fixed sample before target outcomes.
Metadata is fetched along with series; preserve nulls and query provenance.
"""
import json,csv,hashlib,time,datetime,argparse
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import URLError,HTTPError
from concurrent.futures import ThreadPoolExecutor,as_completed
from collect_japan import COUNTRIES
INDICATORS={
'NY.GDP.MKTP.KD.ZG':'real GDP growth percent','NY.GDP.PCAP.KD':'real GDP per capita constant USD','NY.GDP.MKTP.CD':'GDP current USD',
'SP.POP.TOTL':'population','FP.CPI.TOTL.ZG':'CPI inflation percent','NV.IND.MANF.KD.ZG':'real manufacturing growth percent',
'NE.IMP.GNFS.ZS':'imports goods/services percent GDP','NE.EXP.GNFS.ZS':'exports goods/services percent GDP',
'NE.TRD.GNFS.ZS':'trade percent GDP','TM.VAL.FUEL.ZS.UN':'fuel imports percent merchandise imports',
'TX.VAL.FUEL.ZS.UN':'fuel exports percent merchandise exports','BX.TRF.PWKR.DT.GD.ZS':'remittance receipts percent GDP',
'BX.KLT.DINV.WD.GD.ZS':'FDI net inflows percent GDP','DT.DOD.DECT.GN.ZS':'external debt stocks percent GNI',
'DT.DOD.DSTC.ZS':'short-term debt percent total external debt','DT.TDS.DECT.EX.ZS':'total debt service percent exports',
'FS.AST.PRVT.GD.ZS':'domestic credit to private sector percent GDP','FD.AST.PRVT.GD.ZS':'domestic credit by banks percent GDP',
'FB.BNK.CAPA.ZS':'bank capital to assets percent','FB.AST.NPER.ZS':'bank nonperforming loans percent',
'FI.RES.TOTL.MO':'reserves months imports','BN.CAB.XOKA.GD.ZS':'current account balance percent GDP',
'RQ.EST':'regulatory quality estimate','RL.EST':'rule of law estimate','GE.EST':'government effectiveness estimate',
'CC.EST':'control of corruption estimate','PV.EST':'political stability estimate','VA.EST':'voice and accountability estimate',
'NY.GDP.TOTL.RT.ZS':'natural resource rents percent GDP','LP.LPI.CUST.XQ':'logistics customs rating',
'TM.TAX.MRCH.WM.AR.ZS':'weighted applied tariff percent','EG.IMP.CONS.ZS':'net energy imports percent energy use'}
BASE='https://api.worldbank.org/v2'
YEARS=list(range(2000,2026))
def get(u):
    for i in range(2):
        try:
            with urlopen(Request(u,headers={'User-Agent':'PSL research'}),timeout=30) as f:return f.read()
        except (URLError,TimeoutError) as e:
            if i==0:time.sleep(2);continue
            raise
def acquire(ind):
    url=BASE+'/country/'+';'.join(COUNTRIES)+'/indicator/'+ind+'?date=2000:2025&format=json&per_page=20000'
    meta_url=BASE+'/indicator/'+ind+'?format=json'
    try:
        raw=get(url);data=json.loads(raw)
        if not isinstance(data,list) or len(data)!=2 or not isinstance(data[1],list) or data[0].get('pages')!=1:raise ValueError('unexpected API response')
        meta_raw=get(meta_url);meta=json.loads(meta_raw)
        if not isinstance(meta,list) or len(meta)!=2 or not meta[1]:raise ValueError('metadata unavailable')
        rows={};dupes=0
        for r in data[1]:
            c=r['countryiso3code'];y=int(r['date']);key=(c,y)
            if c not in COUNTRIES or y not in YEARS or r['indicator']['id']!=ind:raise ValueError('unexpected dimensions')
            if key in rows:raise ValueError('duplicate cell')
            rows[key]=r['value']
        metadata=meta[1][0]
        return ind,rows,dict(status='retained',source=url,metadata_url=meta_url,sha256=hashlib.sha256(raw).hexdigest(),
                               meta_sha256=hashlib.sha256(meta_raw).hexdigest(),api_total=data[0].get('total'),
                               series_name=metadata.get('name'),source_note=metadata.get('sourceNote'),source_org=metadata.get('sourceOrganization'),
                               source_id=metadata.get('source'),unit=metadata.get('unit'))
    except (URLError,TimeoutError,ValueError,TypeError,KeyError) as e:
        return ind,{},dict(status='unavailable',source=url,metadata_url=meta_url,reason=str(e)[:250])
def main(dest):
    dest.mkdir(parents=True,exist_ok=True);data={};logs={}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for fut in as_completed([pool.submit(acquire,i) for i in INDICATORS]):
            i,rows,log=fut.result();data[i]=rows;logs[i]=log
            print(i,log['status'],sum(x is not None for x in rows.values()),log.get('reason',''),flush=True)
    with (dest/'wdi_panel.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['country','year',*INDICATORS])
        for c in COUNTRIES:
            for y in YEARS:writer.writerow([c,y,*[data[i].get((c,y)) for i in INDICATORS]])
    (dest/'wdi_metadata.json').write_text(json.dumps({'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
       'source':'World Bank Indicators API: WDI and WGI','countries':COUNTRIES,'years':YEARS,'metadata':logs,'definitions':INDICATORS},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dest',type=Path,default=Path('phase2-output'));a=p.parse_args();main(a.dest)
