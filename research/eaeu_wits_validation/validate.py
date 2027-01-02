"""Report HS6 MFN corroboration, never infer national-line identities or collections."""
import csv,json,hashlib,collections,gzip,xml.etree.ElementTree as ET
from pathlib import Path
from decimal import Decimal
P=Path(__file__).parent
RAW=P/'raw'
SITE=P/'repo/site'
if not SITE.exists():SITE=P.parents[1]/'site'
def parse(path,year):
 root=ET.parse(path).getroot()
 out={}
 for s in root.findall('.//{*}Series'):
  k={v.get('id'):v.get('value') for v in s.findall('{*}SeriesKey/{*}Value')}
  assert k['REPORTER']=='051' and k['PARTNER']=='000' and k['DATATYPE']=='Reported'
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
def main():
 byyear={};sources=[]
 for year in range(2014,2024):
  f=RAW/f'wits-{year}.xml'
  url=f'https://wits.worldbank.org/API/V1/SDMX/V21/rest/data/DF_WITS_Tariff_TRAINS/.051.000..reported/?startperiod={year}&endperiod={year}'
  if not f.exists():sources.append(dict(year=year,status='not downloaded',url=url));continue
  try:r=parse(f,year)
  except ET.ParseError:
   sources.append(dict(year=year,status='no records' if f.read_text().strip()=='Not Found - NoRecordsFound' else 'invalid response',url=url,sha256=hashlib.sha256(f.read_bytes()).hexdigest()));continue
  byyear[year]=r
  sources.append(dict(year=year,status='reported HS6 MFN',url=url,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),nomenclature=next(iter(r.values()))['nomenclature'],hs6_count=len(r),complete_numeric=sum(covered(x) for x in r.values())))
 write('eaeu-wits-hs6-panel.csv',[r for d in byyear.values() for r in d.values()])
 (SITE/'eaeu-wits-hs6-panel.csv.gz').write_bytes(gzip.compress((SITE/'eaeu-wits-hs6-panel.csv').read_bytes(),mtime=0))
 frozen=list(csv.DictReader((SITE/'eaeu-freeze-lines.csv').open()))
 comparison=[]
 for row in frozen:
  code=row['code'];h=code[:6];a=byyear[2019].get(h);b=byyear[2020].get(h)
  base,plan,amend=map(Decimal,[row['baseline_2019'],row['planned_2020'],row['amended_2020']])
  ae=evidence(a,base);be=evidence(b,amend);pe=evidence(b,plan)
  c={**row,'hs6':h,'wits2019_status':ae,'wits2020_amended_status':be,'wits2020_planned_status':pe}
  for label,r in [('wits2019',a),('wits2020',b)]:
   for k in ['mean','min','max','total','mfn','na','nomenclature']:c[label+'_'+k]=r[k] if r else ''
  if plan>base:
   c['discriminating_evidence']=('supports_amended_over_planned' if ae=='uniform_match' and be=='uniform_match' and pe=='outside_reported_range' else 'supports_planned_over_amended' if ae=='uniform_match' and pe=='uniform_match' and be=='outside_reported_range' else 'not_discriminating')
  else:c['discriminating_evidence']='no_scheduled_increase'
  comparison.append(c)
 write('eaeu-wits-freeze-validation.csv',comparison)
 # Same nomenclature only; no automatic join across HS revisions.
 a,b=byyear[2019],byyear[2020];pairs=[]
 for h in sorted(set(a)&set(b)):
  x,y=a[h],b[h]
  if not covered(x) or not covered(y) or x['nomenclature']!=y['nomenclature']:continue
  p,q=Decimal(x['mean']),Decimal(y['mean'])
  pairs.append(dict(hs6=h,nomenclature=x['nomenclature'],mfn_2019=str(p),mfn_2020=str(q),delta_pp=str(q-p),lines_2019=x['total'],lines_2020=y['total'],same_line_count=x['total']==y['total']))
 write('eaeu-wits-2019-2020.csv',pairs)
 counts=lambda vals:dict(collections.Counter(vals))
 summary=dict(sources=sources,panel_observations=sum(len(d) for d in byyear.values()),freeze_lines=len(comparison),distinct_freeze_hs6=len({x['hs6'] for x in comparison}),baseline_status=counts(x['wits2019_status'] for x in comparison),amended_status=counts(x['wits2020_amended_status'] for x in comparison),planned_status=counts(x['wits2020_planned_status'] for x in comparison),discrimination=counts(x['discriminating_evidence'] for x in comparison),discriminating_hs6={k:len({x['hs6'] for x in comparison if x['discriminating_evidence']==k}) for k in ['supports_amended_over_planned','supports_planned_over_amended']},hs6_pairs=len(pairs),hs6_changes=counts('higher' if Decimal(x['delta_pp'])>0 else 'lower' if Decimal(x['delta_pp'])<0 else 'unchanged' for x in pairs),hs6_mean_change_pp=float(sum(Decimal(x['delta_pp']) for x in pairs)/len(pairs)),hs6_same_line_count=sum(x['same_line_count'] for x in pairs),gate='BLOCKED: HS6 validation is not national-line WTO IDB validation or effective collections; industry treatment and outcomes not estimated')
 selected=[x for x in pairs if x['hs6'] in {r['hs6'] for r in comparison}]
 joint=[r for r in comparison if r['wits2020_amended_status']=='outside_reported_range' and r['wits2020_planned_status']=='uniform_match']
 summary.update(joint_original_uniform=len(joint),joint_original_uniform_hs6=len({r['hs6'] for r in joint}),joint_original_uniform_single_line=sum(r['wits2020_total']=='1' for r in joint),amended_outside_distinct_hs6=len({r['hs6'] for r in comparison if r['wits2020_amended_status']=='outside_reported_range'}),freeze_hs6_pairs=len(selected),freeze_hs6_changes=counts('higher' if Decimal(x['delta_pp'])>0 else 'lower' if Decimal(x['delta_pp'])<0 else 'unchanged' for x in selected),freeze_hs6_mean_change_pp=float(sum(Decimal(x['delta_pp']) for x in selected)/len(selected)),sample_case=next(x for x in comparison if x['code']=='0202100008'))
 (SITE/'eaeu-wits-validation.json').write_text(json.dumps(summary,indent=2))
 print(json.dumps({k:v for k,v in summary.items() if k!='sources'},indent=2))
if __name__=='__main__':main()
