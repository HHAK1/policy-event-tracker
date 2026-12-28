"""Extract full ADB MRIO and attribute Armenian value added to foreign final demand.
Run with OPENBLAS_NUM_THREADS=4. Workbook retrieved from official portal.
"""
from pathlib import Path
import zipfile,re,time,os,sys,json
from lxml import etree
import numpy as np,pandas as pd,openpyxl
P=Path(__file__).resolve().parent; O=P/'results'; year=int(sys.argv[1]) if len(sys.argv)>1 else 2025; src=P/f'raw/ADB_MRIO72_{year}.xlsx'; w=openpyxl.load_workbook(src,data_only=True,read_only=True);s=w.worksheets[0]
head=list(s.iter_rows(min_row=5,max_row=7,values_only=True)); names,geo,code=head
# first 73x35 industries, then 73x5 final uses; verify actual codes.
cols=[i for i,c in enumerate(code) if isinstance(c,str) and re.fullmatch(r'c\d+',c)]; fcols=[i for i,c in enumerate(code) if isinstance(c,str) and re.fullmatch(r'F\d+',c)]; print('industry/final columns',len(cols),len(fcols),cols[:2],cols[-2:],fcols[:2],fcols[-2:],flush=True)
n=len(cols); assert n==73*35 and cols==list(range(4,4+n)); countries=list(dict.fromkeys(geo[i] for i in cols)); print('countries',countries,flush=True)
assert len(fcols)==73*5; assert len(countries)==73
h=[(i+1,geo[i],code[i],names[i]) for i in range(len(code)) if code[i] is not None];pd.DataFrame(h,columns=['excel_col','country','code','name']).to_csv(O/f'mrio_column_index_{year}.csv',index=False)
# get row labels only from worksheet, use XML streaming for numeric cells. Cache columns to avoid per-cell conversion.
F=np.zeros((n,len(countries)),float); Z=np.zeros((n,n),float); extras={}; start=time.time(); dest={c:k for k,c in enumerate(countries)}; fidx={i:dest[geo[i]] for i in fcols}; totalcol=next((i for i in range(n+4,len(names)) if isinstance(names[i],str) and names[i].strip().lower()=='total'),None); print('totalcol',totalcol,flush=True)
letter=lambda z: re.match(r'[A-Z]+',z).group(); ccache={}
for i in range(len(names)):
 from openpyxl.utils import get_column_letter
 ccache[get_column_letter(i+1)]=i
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'; X=np.zeros(n); row_meta=[]
with zipfile.ZipFile(src) as zf, zf.open('xl/worksheets/sheet1.xml') as f:
 for _,row in etree.iterparse(f,events=('end',),tag=ns+'row'):
  r=int(row.get('r')); idx=r-8
  if r>=8 and r<=n+25:
   vals=np.zeros(n) if idx>=n else None; label=[]
   for cell in row:
    if cell.tag!=ns+'c': continue
    ci=ccache.get(letter(cell.get('r')),-1)
    cv=cell.find(ns+'v')
    if cv is None or cv.text is None:continue
    if ci<4:
     label.append((ci,cv.text));continue
    if cell.get('t') in ['s','inlineStr','str','e']:continue
    val=float(cv.text)
    if 4<=ci<4+n:
     if idx<n: Z[idx,ci-4]=val
     else: vals[ci-4]=val
    elif idx<n and ci in fidx:F[idx,fidx[ci]]+=val
    elif idx<n and ci==totalcol:X[idx]=val
   if idx>=n: extras[r]=vals; row_meta.append((r,label))
  row.clear()
  while row.getprevious() is not None: del row.getparent()[0]
  if r%500==0:print('parsed',r,'elapsed',round(time.time()-start),flush=True)
  if r>n+25: break
# Openpyxl strings from selected row labels (stream 2nd pass only if required; shared_strings via w internals not reliable)
print('extra row labels (raw shared-string IDs)',row_meta,flush=True)
# output by accounting on row side; check against reported total if present (including FD inventory negatives)
calc=Z.sum(1)+F.sum(1)
if np.max(abs(X))>0: print('row output residual',np.max(abs(X-calc)),flush=True)
else:X=calc
# direct row labels via shared string IDs
from openpyxl.reader.strings import read_string_table
with zipfile.ZipFile(src) as zp:
 with zp.open('xl/sharedStrings.xml') as fh: strings=read_string_table(fh)
labels={r:' | '.join(strings[int(val)] if val.isdigit() and int(val)<len(strings) else val for ci,val in lab) for r,lab in row_meta};print(labels,flush=True)
for r,name in labels.items():
 if 'value added' in name.lower(): VA=extras[r].copy();print('VA row',r,name,flush=True);break
else:raise ValueError('could not identify VA')
assert np.max(abs(X-calc))<1e-4; assert np.min(Z)>-1e-6 and np.min(X)>-1e-6
active=X>1e-9; assert np.max(abs(Z[~active,:]),initial=0)<1e-6 and np.max(abs(Z[:,~active]),initial=0)<1e-6
Z=Z[np.ix_(active,active)];F=F[active];VA=VA[active];X=X[active]; geoarr=np.array([geo[i] for i in cols])[active]; codearr=np.array([code[i] for i in cols])[active]
A=Z/X; I=np.eye(len(X)); print('solving dimension',len(X),'max colsum',A.sum(0).max(),flush=True)
# Perron iteration on nonnegative coefficients (bound via residual).
z=np.ones(len(X));
for _ in range(250):
 znew=A@z; lam=np.max(znew); z=znew/lam
print('power spectral radius estimate',lam,flush=True); assert lam<1
Y=np.linalg.solve(I-A,F); resid=np.max(abs((I-A)@Y-F)); assert resid<1e-5; assert np.max(abs(Y.sum(1)-X))<1e-4
arm=geoarr=='ARM'; gva=VA/X; value=gva[arm,None]*Y[arm]; total=value.sum(0); direct=(gva[arm,None]*F[arm]).sum(0); gross_arm_final=F[arm].sum(0)
# Decompose into domestic final goods/services route + foreign industry route.
Larm=np.linalg.inv(np.eye(sum(arm))-A[np.ix_(arm,arm)]); domestic_route=(gva[arm,None]*(Larm@F[arm])).sum(0); foreign_route=(gva[arm,None]*(Larm@(A[np.ix_(arm,~arm)]@Y[~arm]))).sum(0); assert np.allclose(domestic_route+foreign_route,total,atol=1e-5)
# 20% shock to each destination's total final demand; includes service exports, indirect third-country flows; not comparable as same shock to customs exports.
rows=pd.DataFrame({'destination':countries,'arm_value_added_usdm':total,'direct_arm_final_goods_services_usdm':gross_arm_final,'direct_arm_value_added_usdm':direct,'via_arm_final_output_usdm':domestic_route,'via_foreign_industries_usdm':foreign_route,'shock_20pct_arm_gva_bn':total*.2*386.82/1000}); rows.to_csv(O/f'mrio_final_demand_exposure_{year}.csv',index=False)
pd.DataFrame(value,index=codearr[arm],columns=countries).to_csv(O/f'mrio_arm_sector_va_by_final_demand_{year}.csv')
json.dump(dict(year=year,active_industries=int(active.sum()),countries=len(countries),power_spectral_radius=float(lam),solve_residual_usdm=float(resid),output_identity_max_usdm=float(np.max(abs(Y.sum(1)-X))),arm_gva_usdm=float(VA[arm].sum()),arm_gva_all_destinations_usdm=float(total.sum()),arm_gva_foreign_final_demand_usdm=float(total[np.array(countries)!='ARM'].sum())),open(O/f'mrio_audit_{year}.json','w'),indent=2)
print('global identity max residual',resid,'Armenia VA total',VA[arm].sum(),'attribution sum',total.sum(),flush=True);print(rows.query('destination!="ARM"').sort_values('arm_value_added_usdm',ascending=False).head(15).to_string(index=False),flush=True)
