"""Report HS6 MFN corroboration, never infer national-line identities or collections."""
import csv,json,hashlib,collections,gzip,xml.etree.ElementTree as ET
from pathlib import Path
from decimal import Decimal
P=Path(__file__).parent
RAW=P/'raw'
SITE=P/'repo/site'
if not SITE.exists():SITE=P.parents[1]/'site'
def parse(path,year,reporter):
 root=ET.parse(path).getroot()
 out={}
 for s in root.findall('.//{*}Series'):
  k={v.get('id'):v.get('value') for v in s.findall('{*}SeriesKey/{*}Value')}
  assert k['REPORTER']==reporter and k['PARTNER']=='000' and k['DATATYPE']=='Reported'
  code=k['PRODUCTCODE'];assert len(code)==6 and code.isdigit()
  for o in s.findall('{*}Obs'):
   a={v.get('id'):v.get('value') for v in o.findall('{*}Attributes/{*}Value')}
   assert o.find('{*}ObsDimension').get('value')==str(year)
   assert a['TARIFFTYPE']=='MFN' and a['OBS_VALUE_MEASURE']=='SimpleAverage'
   assert code not in out
   out[code]=dict(year=year,hs6=code,nomenclature=a['NOMENCODE'],mean=o.find('{*}ObsValue').get('value',''),min=a.get('MIN_RATE',''),max=a.get('MAX_RATE',''),total=a.get('TOTALNOOFLINES',''),mfn=a.get('NBR_MFN_LINES',''),na=a.get('NBR_NA_LINES',''),pref=a.get('NBR_PREF_LINES',''),sum_rates=a.get('SUM_OF_RATES',''))
 return out
def write(name,rows):
 with (SITE/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def numeric(x):
 try:
  r=Decimal(x)
  return r if r.is_finite() else None
 except: return None
def covered(r):
 return r is not None and numeric(r['min']) is not None and numeric(r['max']) is not None and numeric(r['total'])==numeric(r['mfn']) and numeric(r['na'])==0 and numeric(r['pref'])==0 and numeric(r['total'])>0
def evidence(r,v):
 if not r:return 'missing_hs6'
 if not covered(r):return 'incomplete_numeric_coverage'
 lo,hi=Decimal(r['min']),Decimal(r['max'])
 if v<lo or v>hi:return 'outside_reported_range'
 if lo==hi:return 'uniform_match'
 return 'inside_mixed_range'

# Fetch the six raw SDMX responses if missing; cached response hashes are recorded.
import urllib.request
for c in ['051','643','112']:
 for y in [2019,2020]:
  p=P/f'{c}-{y}.xml'
  if not p.exists():
   url=f'https://wits.worldbank.org/API/V1/SDMX/V21/rest/data/DF_WITS_Tariff_TRAINS/.{c}.000..reported/?startperiod={y}&endperiod={y}'
   with urllib.request.urlopen(url,timeout=60) as response:p.write_bytes(response.read())
D={(c,y):parse(P/f'{c}-{y}.xml',y,c) for c in ['051','643','112'] for y in [2019,2020]}
selected={r['code'][:6] for r in csv.DictReader((P.parents[1]/'site/eaeu-freeze-lines.csv').open())}
def d(r,k):return Decimal(r[k])
def stats(a,b,subset=None):
 keys=[h for h in sorted(set(a)&set(b)) if (subset is None or h in subset) and covered(a[h]) and covered(b[h]) and a[h]['nomenclature']==b[h]['nomenclature']]
 eq=lambda h,k:d(a[h],k)==d(b[h],k)
 diffs=[d(a[h],'mean')-d(b[h],'mean') for h in keys]
 return dict(n=len(keys),equal_mean=sum(x==0 for x in diffs),equal_range_and_mean=sum(all(eq(h,k) for k in ['min','max','mean']) for h in keys),equal_range_mean_count=sum(all(eq(h,k) for k in ['min','max','mean','total']) for h in keys),mean_diff=float(sum(diffs)/len(keys)),mean_abs_diff=float(sum(map(abs,diffs))/len(keys)),lower=sum(x<0 for x in diffs),higher=sum(x>0 for x in diffs))
S={}
for y in [2019,2020]:
 for c,e in [('051','643'),('051','112'),('643','112')]:
  for label,subset in [('all',None),('freeze',selected)]:
   S[f'{c}-{e}-{y}-{label}']=stats(D[c,y],D[e,y],subset)
print(json.dumps(S,indent=2))
for h in ['020210','390210','520811','853510']:
 print(h,{f'{c}-{y}':{k:D[c,y][h][k] for k in ['mean','min','max','total','mfn','na']} for c,y in D})
sources=[dict(reporter=c,year=y,url=f'https://wits.worldbank.org/API/V1/SDMX/V21/rest/data/DF_WITS_Tariff_TRAINS/.{c}.000..reported/?startperiod={y}&endperiod={y}',sha256=hashlib.sha256((P/f'{c}-{y}.xml').read_bytes()).hexdigest()) for c,y in D]
(P/'peer-results.json').write_text(json.dumps(dict(sources=sources,selected_hs6=len(selected),comparisons=S),indent=2))
balanced={h for h in D['051',2019] if all(h in a and covered(a[h]) and a[h]['nomenclature']=='H5' for a in D.values())}
for label,subset in [('all',balanced),('freeze',balanced&selected),('other',balanced-selected)]:
 for c in ['643','112']:
  for y in [2019,2020]: S[f'balance-051-{c}-{y}-{label}']=stats(D['051',y],D[c,y],subset)
  vals=[(d(D['051',2020][h],'mean')-d(D[c,2020][h],'mean'))-(d(D['051',2019][h],'mean')-d(D[c,2019][h],'mean')) for h in sorted(subset)]
  S[f'balance-change-051-{c}-{label}']=dict(n=len(vals),mean_change_gap_pp=float(sum(vals)/len(vals)))
print(json.dumps({k:v for k,v in S.items() if k.startswith('balance')},indent=2))
(P/'peer-results.json').write_text(json.dumps(dict(sources=sources,selected_hs6=len(selected),comparisons=S),indent=2))
