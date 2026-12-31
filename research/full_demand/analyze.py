"""Fixed-preperiod universe, full BACI annual scans; exploratory, not causal."""

from pathlib import Path
import pandas as pd, numpy as np, json, hashlib
from scipy.stats import t
P=Path(__file__).resolve().parent
R=P.parent
raw=P/'raw'
bs=pd.read_csv(raw/'baseline.csv.gz',dtype={'hs92':str,'consensus':str,'strict':str})
b=bs[['hs92','destination','mass']]
division=bs[['hs92','consensus']].drop_duplicates().dropna().set_index('hs92').consensus
strict=bs[['hs92','strict']].drop_duplicates().dropna().set_index('hs92').strict
assert division.index.is_unique and strict.index.is_unique
p=pd.read_csv(raw/'industrial.csv',dtype={'division':str}).set_index(['division','year'])
sources=[raw/'baseline.csv.gz',raw/'industrial.csv',raw/'input_provenance.json',raw/'old_panel.csv']+[raw/f'full_{y}.csv.gz' for y in [2017,2019,2021,2023]]
def outcomes(i,end):
 def vol(start,end):
  q=[p.at[(i,y),'index'] for y in range(start+1,end+1)]
  return sum(np.log(np.array(q)/100))*100 if all(pd.notna(v) and v>0 for v in q) else np.nan
 def jobs(start,end):
  a,b=[p.at[(i,y),'jobs'] for y in [start,end]]
  return 100*np.log(b/a) if pd.notna(a) and pd.notna(b) and a>0 and b>0 else np.nan
 return dict(real_next=vol(end,end+2),jobs_next=jobs(end,end+2),real_same=vol(end-2,end),real_prior=vol(end-4,end-2),jobs_prior=jobs(end-4,end-2),jobs_same=jobs(end-2,end))
def fit(q,col,adjust=False):
 q=q.dropna(subset=[col,'exposure']).copy()
 if q.division.nunique()<5 or len(q)<12:return None
 controls=np.column_stack([np.ones(len(q)),pd.get_dummies(q.division,drop_first=True,dtype=float),pd.get_dummies(q.shock_end,drop_first=True,dtype=float)])
 if adjust:controls=np.column_stack([controls,q['real_prior'],q['jobs_prior']])
 u,s,_=np.linalg.svd(controls,full_matrices=False);u=u[:,s>s[0]*1e-10]
 x=q.exposure.to_numpy(); y=q[col].to_numpy();x=x-u@(u.T@x);y=y-u@(u.T@y)
 xx=x@x; k=u.shape[1]+1; G=q.division.nunique()
 if xx<1e-8 or len(q)<=k:return None
 beta=x@y/xx; e=y-beta*x; ss=np.bincount(pd.factorize(q.division)[0],weights=x*e)
 se=np.sqrt(ss@ss/xx**2*G/(G-1)*(len(q)-1)/(len(q)-k));cv=t.ppf(.975,G-1)
 return dict(n=len(q),divisions=G,beta=beta,lo=beta-cv*se,hi=beta+cv*se)
EX=[51,268,498,688,807,398,417]
b=b[~b.destination.isin(EX)&(b.mass>0)].copy()
yrs=[2017,2019,2021,2023]
d={}
for y in yrs:
 q=pd.read_csv(P/'raw'/f'full_{y}.csv.gz',dtype={'hs92':str})
 assert q[['hs92','destination']].drop_duplicates().shape[0]==len(b)==len(q)
 assert (q.quantity_value<=q.value+1e-6).all()
 d[y]=q
old=pd.read_csv(raw/'old_panel.csv',dtype={'division':str})
rows=[]; audits=[]
for mapping,dm in [('consensus',division),('strict',strict)]:
 bm=b.merge(dm.rename('division'),on='hs92',validate='many_to_one')
 for start,end in zip(yrs[:-1],yrs[1:]):
  a=d[start].merge(d[end],on=['hs92','destination'],suffixes=('_0','_1'),validate='one_to_one')
  z=bm.merge(a,on=['hs92','destination'],validate='one_to_one')
  for scheme,exclude in [('external7',False),('external7_no_russia',True)]:
   x=z[z.destination!=643].copy() if exclude else z.copy()
   v0=x.value_0; v1=x.value_1; q0=x.quantity_observed_tonnes_0; q1=x.quantity_observed_tonnes_1
   positive=(v0>0)&(v1>0)
   dest_obs=(x.destination_rows_0>0)&(x.destination_rows_1>0)
   quant=positive&(q0>0)&(q1>0)&(x.quantity_value_0>=.9*v0)&(x.quantity_value_1>=.9*v1)
   def symmetric(a,b):return (200*(b-a)/(a+b).replace(0,np.nan)).fillna(0)
   specs=[('value_positive',positive,symmetric(v0,v1)),('value_absence_zero',dest_obs,symmetric(v0,v1)),('quantity',quant,symmetric(q0,q1)),('value_quantity_support',quant,symmetric(v0,v1))]
   for mode,mask,g in specs:
    x['covered']=x.mass*mask.astype(int);x['weighted']=x.covered*g
    audit=dict(mapping=mapping,scheme=scheme,shock_end=end,mode=mode,eligible_pairs=len(x),covered_pairs=int(mask.sum()),eligible_mass=float(x.mass.sum()),covered_mass=float(x.covered.sum()),coverage=float(x.covered.sum()/x.mass.sum()))
    if mode=='value_positive':
     # Compare coverage on identical mapped baseline weights (prior restricted archive).
     oldp=old[(old.mapping==mapping)&(old.scheme==scheme)&(old.shock_end==end)]
     audit['old_coverage']=float((oldp.coverage*oldp.base_usd_thousand).sum()/oldp.base_usd_thousand.sum())
    audits.append(audit)
    for i,zz in x.groupby('division'):
     if (i,end) not in p.index:continue
     base=zz.mass.sum();cover=zz.covered.sum()
     rows.append(dict(mapping=mapping,scheme=scheme,mode=mode,division=i,shock_end=end,outcome_end=end+2,base_usd_thousand=base,coverage=cover/base,exposure=zz.weighted.sum()/cover if cover else np.nan,**outcomes(i,end)))
panel=pd.DataFrame(rows)
results=[]; comparisons=[]; forecasts=[]; robust=[]; primary=[]
for (mapping,scheme,mode),q0 in panel.groupby(['mapping','scheme','mode']):
 for threshold in [.5,.7,.9]:
  good=q0.groupby('division').agg(cov=('coverage','min'),periods=('shock_end','nunique'),base=('base_usd_thousand','min'))
  good=good[(good['cov']>=threshold)&(good.periods==3)&(good.base>=100)]
  q=q0[q0.division.isin(good.index)].dropna(subset=['real_next','jobs_next','real_prior','jobs_prior','real_same','jobs_same'])
  for col in ['real_next','jobs_next','real_same','real_prior','jobs_prior']:
   r=fit(q,col)
   if r:results.append(dict(mapping=mapping,scheme=scheme,mode=mode,threshold=threshold,outcome=col,adjusted=False,**r))
   if col in ['real_next','jobs_next']:
    r=fit(q,col,True)
    if r:results.append(dict(mapping=mapping,scheme=scheme,mode=mode,threshold=threshold,outcome=col,adjusted=True,**r))
  if threshold==.7 and mode=='value_positive':
   # Matched new and old on complete joint sample including old min-coverage threshold.
   oo=old[(old.mapping==mapping)&(old.scheme==scheme)]
   o=oo.groupby('division').coverage.min();o=o[o>=threshold]
   joint=q[q.division.isin(o.index)].merge(oo[['division','shock_end','exposure']],on=['division','shock_end'],suffixes=('','_old'),validate='one_to_one').dropna(subset=['exposure_old'])
   for col in ['real_next','jobs_next']:
    for version,dd in [('full',joint),('selected',joint.assign(exposure=joint.exposure_old))]:
     r=fit(dd,col)
     if r:comparisons.append(dict(mapping=mapping,scheme=scheme,outcome=col,version=version,**r))
  if threshold==.7 and mapping=='consensus' and scheme=='external7_no_russia' and mode=='value_positive':
   primary=q.to_dict('records')
   for kind,vals in [('division',sorted(q.division.unique())),('shock_end',sorted(q.shock_end.unique()))]:
    for omit in vals:
     for col in ['real_next','jobs_next']:
      r=fit(q[q[kind]!=omit],col)
      if r:robust.append(dict(kind=kind,omitted=str(omit),outcome=col,**r))
 for col,recent in [('real_next','real_same'),('jobs_next','jobs_same')]:
  q=q0[(q0.coverage>=.7)&(q0.base_usd_thousand>=100)].dropna(subset=[col,'exposure',recent])
  train=q[q.shock_end<2023].copy(); test=q[q.shock_end==2023].copy()
  means=train.groupby('division')[[col,'exposure',recent]].mean()
  test=test[test.division.isin(means.index)].copy()
  if len(test)<5:continue
  train=train.join(means,on='division',rsuffix='_m');test=test.join(means,on='division',rsuffix='_m')
  y=train[col]-train[col+'_m']; base=test[col+'_m']
  def predict(cols):
   X=np.column_stack([train[c]-train[c+'_m'] for c in cols]);T=np.column_stack([test[c]-test[c+'_m'] for c in cols])
   coef=np.linalg.lstsq(X,y,rcond=None)[0];return base+T@coef
  def rmse(pred):return float(np.sqrt(np.mean((test[col]-pred)**2)))
  forecasts.append(dict(mapping=mapping,scheme=scheme,mode=mode,outcome=col,n=len(test),train_n=len(train),rmse_mean=rmse(base),rmse_exposure=rmse(predict(['exposure'])),rmse_recent=rmse(predict([recent])),rmse_recent_exposure=rmse(predict([recent,'exposure']))))
out=dict(schema=1,units='100 × log changes in domestic outcomes; exposure symmetric percent growth',audit=audits,estimates=results,comparison=comparisons,holdout=forecasts,robustness=robust,primary=primary,scans=[json.loads((P/'raw'/f'full_{y}.json').read_text()) for y in yrs],source_sha256={str(s.relative_to(P)):hashlib.sha256(s.read_bytes()).hexdigest() for s in sources})
(P/'panel.csv').write_text(panel.to_csv(index=False));(P/'estimates.csv').write_text(pd.DataFrame(results).to_csv(index=False));(P/'dashboard.json').write_text(json.dumps(out,allow_nan=False,indent=2))
for name,arr in [('audit',audits),('estimate',results),('common',comparisons),('holdout',forecasts),('robust',robust)]:
 print(name);x=pd.DataFrame(arr)
 if 'mapping' in x:x=x[x.mapping.eq('consensus')&x.scheme.eq('external7_no_russia')]
 if 'threshold' in x:x=x[(x.threshold==.7)&(~x.adjusted)]
 print(x.to_string(index=False))
