"""Freeze observed Armenian exports and producer-reported shipment outcomes."""
from pathlib import Path
import pandas as pd, numpy as np, hashlib, json
P=Path(__file__).resolve().parent; R=P.parent; raw=P/'raw'
U=R/'domestic_acquisition/UN_HS2017_HS1992.xlsx'
c=pd.read_excel(U,sheet_name=0,dtype=str).rename(columns={'From HS 2017':'hs17','To HS 1992':'hs92'})
c=c[c.hs17.str.fullmatch(r'\d{6}',na=False)&c.hs92.str.fullmatch(r'\d{6}',na=False)].drop_duplicates();assert c.hs17.is_unique
src=[U]; audit=[]; rows=[]
for y in [2017,2019,2021,2023]:
 for version in ['HS92_archive','HS17_202601_converted']:
  if version=='HS92_archive':
   f=R/f'demand_inputs/exports_{y}.csv.gz';a=pd.read_csv(f,dtype={'hs1992':str});a=a[a.exporter==51].rename(columns={'hs1992':'hs92','value_thousand_usd':'value','quantity_tonnes':'quantity'});a.hs92=a.hs92.str.zfill(6);base=a.value.sum()
  else:
   f=R/f'resilience_panel/raw/BACI_HS17_Y{y}_V202601_ARM.csv.gz';a=pd.read_csv(f,dtype={'k':str}).rename(columns={'k':'hs17','j':'destination','v':'value','q':'quantity'});assert (a.i==51).all();a.hs17=a.hs17.str.zfill(6);base=a.value.sum();a=a.merge(c,on='hs17',validate='many_to_one')
  src.append(f);a['qvalue']=a.value.where(a.quantity.gt(0),0);a['quantity']=a.quantity.where(a.quantity.gt(0),0)
  a=a.groupby(['hs92','destination'],as_index=False)[['value','quantity','qvalue']].sum();audit.append(dict(year=y,version=version,original_usd_thousand=base,mapped_usd_thousand=float(a.value.sum()),pairs=len(a)));rows.append(a.assign(year=y,version=version))
p=pd.concat(rows,ignore_index=True);p.to_csv(raw/'exports.csv.gz',index=False,compression={'method':'gzip','mtime':0})
f=R/'productive_conversion/results/armstat_panel.csv';src.append(f);a=pd.read_csv(f,dtype={'nace':str});a=a[a.nace.str.fullmatch(r'\d{2}')][['nace','year','foreign','index','jobs']].rename(columns={'nace':'division'});a.to_csv(raw/'producer.csv',index=False)
(raw/'source.json').write_text(json.dumps(dict(audit=audit,sha256={str(x.relative_to(R)):hashlib.sha256(x.read_bytes()).hexdigest() for x in src}),indent=2))
for f in ['baseline.csv.gz','industrial.csv','input_provenance.json']+[f'full_{y}.{ext}' for y in [2017,2019,2021,2023] for ext in ['csv.gz','json']]:
 (raw/f).write_bytes((R/'full_demand/raw'/f).read_bytes())
print(pd.DataFrame(audit).to_string(index=False))
