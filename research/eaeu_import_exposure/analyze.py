"""Armstat annual HS10 trade values linked to selected 2020 revisions.
Usage: python analyze.py FREEZE_CSV WORKBOOK_DIRECTORY OUTPUT_DIRECTORY
Downloads are not required when the four official workbooks are supplied.
"""
import csv,sys,json,hashlib,re,math
from pathlib import Path
import pandas as pd
import openpyxl
freeze,raw,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
F=pd.read_csv(freeze,dtype={'code':str,'hs2':str})
assert F.code.str.fullmatch(r'\d{10}').all() and F.code.is_unique
assert (F.revision_pp<=0).all()
def num(v):
 if isinstance(v,(int,float)):return float(v)
 if v=='-':return 0.
 return float('nan')
rows=[];audit=[]
for y,id in zip(range(2018,2022),[99531973,99531978,99531983,99535518]):
 p=raw/f'armstat{y}.xlsx'; w=openpyxl.load_workbook(p,data_only=True,read_only=True); data=[]; totals=[]
 for s in w:
  if 'transport total' in s.title.lower():continue
  for a,b,c,mass,val,_,imass,ival,en in s.iter_rows(max_col=9,values_only=True):
   if isinstance(en,str) and en.startswith('Total (without trade of physical persons)'):totals.append(num(ival))
   if not isinstance(a,(int,str)) or not re.fullmatch(r'\d{9,10}',str(a).strip()):continue
   code=str(a).strip().zfill(10)
   iv=num(ival); iq=num(imass)
   if iv==0:iq=0.
   data.append((y,code,iv,iq,num(val)))
 w.close()
 d=pd.DataFrame(data,columns=['year','code','import_usd','import_tonnes','export_usd'])
 assert (d.import_usd.dropna()>=0).all()
 dup=d.loc[d.code.duplicated(False),'code'].unique().tolist()
 audit.append(dict(year=y,url=f'https://www.armstat.am/file/doc/{id}.xlsx',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),rows=len(d),duplicates=dup,unknown_import_values=int(d.import_usd.isna().sum()),leaf_import_usd=float(d.import_usd.sum()),published_import_total=totals,positive_import_missing_mass=int(((d.import_usd>0)&d.import_tonnes.isna()).sum())))
 # Exclude duplicate codes from line comparisons, do not aggregate ambiguous records.
 rows.append(d[~d.code.isin(dup)])
D=pd.concat(rows)
T=F.merge(pd.DataFrame({'year':list(range(2018,2022))}),how='cross').merge(D,how='left',on=['code','year'])
T.to_csv(out/'line-observations.csv',index=False)
R=F[F.revision_pp<0].copy()
V=D.pivot(index='code',columns='year',values='import_usd')
Q=D.pivot(index='code',columns='year',values='import_tonnes')
B=R.set_index('code').join(V.add_prefix('v')).join(Q.add_prefix('q'))
base=B[B[['v2018','v2019']].notna().all(axis=1)].copy()
base['baseline_usd']=(base.v2018+base.v2019)/2
base['mechanical_usd']=base.baseline_usd*(-base.revision_pp)/100
base.to_csv(out/'baseline-exposure.csv')
by=[]
for h,g in base.groupby('hs2'):
 by.append(dict(hs2=h,lines=len(g),baseline_usd=float(g.baseline_usd.sum()),mechanical_usd=float(g.mechanical_usd.sum())))
by.sort(key=lambda x:-x['mechanical_usd'])
# Balanced sample across all years; comparison outside selected lines in same chapters is NOT untreated.
both=B[B[[f'v{y}' for y in range(2018,2022)]].notna().all(axis=1)].copy()
others=D[~D.code.isin(F.code)&D.code.str[:2].isin(R.hs2)].pivot(index='code',columns='year',values='import_usd').dropna()
bothq=both[both[[f'q{y}' for y in range(2018,2022)]].notna().all(axis=1)]
series=[]
for y in range(2018,2022):
 series.append(dict(year=y,selected_value_usd=float(both[f'v{y}'].sum()),other_value_usd=float(others[y].sum()),selected_quantity_tonnes=float(bothq[f'q{y}'].sum())))
counts=[dict(year=y,matched=int(B[f'v{y}'].notna().sum()),positive=int((B[f'v{y}']>0).sum()),matched_import_usd=float(B[f'v{y}'].sum())) for y in range(2018,2022)]
non71=both[both.hs2!='71']; other71=others[others.index.str[:2]!='71']; base71=base[base.hs2!='71']
sensitivity=dict(baseline_ex_hs71_usd=float(base71.baseline_usd.sum()),mechanical_ex_hs71_usd=float(base71.mechanical_usd.sum()),selected_ex_hs71_lines=len(non71),other_ex_hs71_lines=len(other71),series=[dict(year=y,selected_value_usd=float(non71[f'v{y}'].sum()),other_value_usd=float(other71[y].sum())) for y in range(2018,2022)])
result=dict(sensitivity=sensitivity,audit=audit,selected_lines=len(F),reduced_lines=len(R),baseline_complete_lines=len(base),baseline_positive_lines=int((base.baseline_usd>0).sum()),baseline_trade_usd=float(base.baseline_usd.sum()),mechanical_usd=float(base.mechanical_usd.sum()),weighted_pp=float(base.mechanical_usd.sum()/base.baseline_usd.sum()*100),baseline_2019_only_matched=int(B.v2019.notna().sum()),baseline_2019_only_trade_usd=float(B.v2019.sum()),baseline_2019_only_mechanical_usd=float((B.v2019*(-B.revision_pp)/100).sum()),matched_by_year=counts,chapter=by,balanced_selected_lines=len(both),balanced_other_lines=len(others),balanced_selected_quantity_lines=len(bothq),series=series,top_lines=[dict(code=k,baseline_usd=float(r.baseline_usd),mechanical_usd=float(r.mechanical_usd),revision_pp=float(r.revision_pp)) for k,r in base.nlargest(10,'mechanical_usd').iterrows()])
(out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False))
print(json.dumps(result,indent=2))
