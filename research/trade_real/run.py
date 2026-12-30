"""Exploratory external-demand exposure vs subsequent Armstat industrial volume/jobs.
Run from archive root, python real_desk/research/trade_real/run.py; archived inputs below.
"""
from pathlib import Path
import pandas as pd, numpy as np, json, hashlib
from scipy.stats import t
P=Path(__file__).resolve().parent
R=P.parents[2]
F=R/'demand_inputs'
X=R/'productive_conversion/results'
U=R/'domestic_acquisition/UN_HS2017_HS1992.xlsx'
sources=[U,X/'hs_nace_crosswalk.csv',X/'armstat_panel.csv']+[F/f'exports_{y}.csv.gz' for y in [2015,2016]]+[F/f'demand_{y}.csv.gz' for y in [2017,2019,2021,2023]]
c=pd.read_excel(U,sheet_name=0,dtype=str).rename(columns={'From HS 2017':'hs17','To HS 1992':'hs92'})
c=c[c.hs17.str.fullmatch(r'\d{6}',na=False)&c.hs92.str.fullmatch(r'\d{6}',na=False)].drop_duplicates()
assert c.hs17.is_unique
m=pd.read_csv(X/'hs_nace_crosswalk.csv',dtype=str).rename(columns={'hs':'hs17'})
def consensus(s): return s.iloc[0] if s.notna().all() and s.nunique()==1 else None
division=c.merge(m[['hs17','division']],on='hs17',how='left').groupby('hs92').division.agg(consensus).dropna()
division=division[division.isin([f'{i:02}' for i in [7,8,9,*range(10,33)]])]
# Alternative mapping uses strictly one-to-one correlation, not merely a conversion table singleton.
corr=pd.read_excel(U,sheet_name=1,header=1,dtype=str).iloc[:,:2];corr.columns=['hs17','hs92']
corr=corr[corr.hs17.str.fullmatch(r'\d{6}',na=False)&corr.hs92.str.fullmatch(r'\d{6}',na=False)].drop_duplicates()
strict=corr[corr.groupby('hs17').hs92.transform('size').eq(1)&corr.groupby('hs92').hs17.transform('size').eq(1)]
strict=strict.merge(c,on=['hs17','hs92']).merge(m[['hs17','division']],on='hs17').set_index('hs92').division.dropna()
strict=strict[strict.isin(division.unique())]
b=pd.concat([pd.read_csv(F/f'exports_{y}.csv.gz',dtype={'hs1992':str}) for y in [2015,2016]])
b=b[b.exporter==51].groupby(['hs1992','destination'],as_index=False).value_thousand_usd.sum().rename(columns={'hs1992':'hs92','value_thousand_usd':'mass'})
b.hs92=b.hs92.str.zfill(6)
d={}
for y in [2017,2019,2021,2023]:
 a=pd.read_csv(F/f'demand_{y}.csv.gz',dtype={'hs2017':str},usecols=['hs2017','destination','external_competitor_imports_thousand_usd']).rename(columns={'hs2017':'hs17','external_competitor_imports_thousand_usd':'demand'})
 a.hs17=a.hs17.str.zfill(6); assert not a.duplicated(['hs17','destination']).any()
 d[y]=a
p=pd.read_csv(X/'armstat_panel.csv',dtype={'nace':str}).rename(columns={'nace':'division'})
p=p[p.division.str.fullmatch(r'\d{2}')].set_index(['division','year'])
def outcomes(i,end):
 def vol(start,end):
  q=[p.at[(i,y),'index'] for y in range(start+1,end+1)]
  return sum(np.log(np.array(q)/100))*100 if all(pd.notna(v) and v>0 for v in q) else np.nan
 def jobs(start,end):
  a,b=[p.at[(i,y),'jobs'] for y in [start,end]]
  return 100*np.log(b/a) if pd.notna(a) and pd.notna(b) and a>0 and b>0 else np.nan
 return dict(real_next=vol(end,end+2),jobs_next=jobs(end,end+2),real_same=vol(end-2,end),real_prior=vol(end-4,end-2),jobs_prior=jobs(end-4,end-2))
rows=[]; audit=[]
for mapping,dm,conv in [('consensus',division,c),('strict',strict,strict.reset_index()[['hs92']].merge(c,on='hs92'))]:
 bm=b.merge(dm.rename('division'),on='hs92')
 audit.append(dict(mapping=mapping,baseline_total_usd_thousand=b.mass.sum(),industrial_mapped_usd_thousand=bm.mass.sum(),divisions=bm.division.nunique(),products=bm.hs92.nunique()))
 for start,end in [(2017,2019),(2019,2021),(2021,2023)]:
  # Common constituent HS17 codes *within pair*, retaining >=80% of start-period observed demand.
  aa=d[start].merge(conv,on='hs17'); bb=d[end].merge(conv,on='hs17')
  full=aa.groupby(['hs92','destination']).demand.sum().rename('full')
  both=aa.merge(bb,on=['hs17','hs92','destination'],suffixes=('_0','_1')).groupby(['hs92','destination'])[['demand_0','demand_1']].sum().join(full)
  both['g']=np.where(both.demand_0+both.demand_1>0,200*(both.demand_1-both.demand_0)/(both.demand_1+both.demand_0),0)
  both['valid']=(both.full>0)&(both.demand_0/both.full>=.8)
  for scheme,ex in [('external7',[51,268,498,688,807,398,417]),('external7_no_russia',[51,268,498,688,807,398,417,643])]:
   eligible=bm[~bm.destination.isin(ex)].merge(both.reset_index()[['hs92','destination','g','valid']],on=['hs92','destination'],how='left')
   eligible['covered']=eligible.mass*eligible.valid.eq(True).astype(int);eligible['contribution']=eligible.covered*eligible.g.fillna(0)
   for i,z in eligible.groupby('division'):
    if (i,end) not in p.index: continue
    base=z.mass.sum(); cover=z.covered.sum()
    if base<=0:continue
    rows.append(dict(mapping=mapping,scheme=scheme,division=i,shock_end=end,outcome_end=end+2,base_usd_thousand=base,coverage=cover/base,exposure=z.contribution.sum()/cover if cover else np.nan,**outcomes(i,end)))
panel=pd.DataFrame(rows)
def fit(q,col):
 q=q.dropna(subset=[col,'exposure']).copy()
 if q.division.nunique()<5 or len(q)<12:return None
 controls=np.column_stack([np.ones(len(q)),pd.get_dummies(q.division,drop_first=True,dtype=float),pd.get_dummies(q.shock_end,drop_first=True,dtype=float)])
 u,s,_=np.linalg.svd(controls,full_matrices=False);u=u[:,s>s[0]*1e-10]
 x=q.exposure.to_numpy(); y=q[col].to_numpy();x=x-u@(u.T@x);y=y-u@(u.T@y)
 xx=x@x; k=u.shape[1]+1; G=q.division.nunique()
 if xx<1e-8 or len(q)<=k:return None
 beta=x@y/xx; e=y-beta*x; ss=np.bincount(pd.factorize(q.division)[0],weights=x*e)
 se=np.sqrt(ss@ss/xx**2*G/(G-1)*(len(q)-1)/(len(q)-k));cv=t.ppf(.975,G-1)
 return dict(n=len(q),divisions=G,beta=beta,lo=beta-cv*se,hi=beta+cv*se)
results=[]; forecasts=[]; plotted=[]; leaveout=[]
for (mapping,scheme),q0 in panel.groupby(['mapping','scheme']):
 for threshold in [.5,.7,.9]:
  # cohort intersection across three exposure periods, descriptive; forecast uses no future outcome.
  good=q0.groupby('division').agg(cov=('coverage','min'),periods=('shock_end','nunique'),base=('base_usd_thousand','min'))
  good=good[(good['cov']>=threshold)&(good.periods==3)&(good.base>=100)]
  q=q0[q0.division.isin(good.index)].dropna(subset=['real_next','jobs_next','real_prior','jobs_prior','real_same'])
  for col in ['real_next','jobs_next','real_same','real_prior','jobs_prior']:
   r=fit(q,col)
   if r:results.append(dict(mapping=mapping,scheme=scheme,threshold=threshold,outcome=col,**r))
  if mapping=='consensus' and scheme=='external7_no_russia' and threshold==.7:
   plotted=q.to_dict('records')
   for omitted in sorted(q.division.unique()):
    for col in ['real_next','jobs_next']:
     r=fit(q[q.division!=omitted],col)
     if r:leaveout.append(dict(omitted=omitted,outcome=col,**r))
 # Honest temporal split: use pair-specific coverage, select divisions observed in training, no future outcomes or year FE.
 for col in ['real_next','jobs_next']:
  q=q0[(q0.coverage>=.7)&(q0.base_usd_thousand>=100)].dropna(subset=[col,'exposure'])
  train=q[q.shock_end<2023].copy(); test=q[q.shock_end==2023].copy()
  means=train.groupby('division')[[col,'exposure']].mean(); test=test[test.division.isin(means.index)].copy()
  if len(test)<5:continue
  # train within division association; no future outcome used to fit.
  train=train.join(means, on='division',rsuffix='_m');xx=train.exposure-train.exposure_m; yy=train[col]-train[col+'_m']
  if xx@xx<1e-8:continue
  beta=xx@yy/(xx@xx);test=test.join(means,on='division',rsuffix='_m');pred=test[col+'_m']+beta*(test.exposure-test.exposure_m)
  forecasts.append(dict(mapping=mapping,scheme=scheme,outcome=col,n=len(test),train_n=len(train),beta=beta,rmse_baseline=float(np.sqrt(np.mean((test[col]-test[col+'_m'])**2))),rmse_exposure=float(np.sqrt(np.mean((test[col]-pred)**2)))))
out=dict(schema=1,units='100 × log changes in volume/employment; symmetric nominal USD external imports growth in percent',audit=audit,estimates=results,holdout=forecasts,leaveout=leaveout,primary=plotted,source_sha256={str(s.relative_to(R)):hashlib.sha256(s.read_bytes()).hexdigest() for s in sources})
(P/'panel.csv').write_text(panel.to_csv(index=False));(P/'estimates.csv').write_text(pd.DataFrame(results).to_csv(index=False))
(P.parents[1]/'site/trade-real-data.json').write_text(json.dumps(out,allow_nan=False,indent=2))
print(pd.DataFrame(audit).to_string(index=False));print(pd.DataFrame(results).query('threshold==.7').to_string(index=False));print(pd.DataFrame(forecasts).to_string(index=False))
