"""Exploratory commercial-to-productive transmission diagnostics. No IV."""
from pathlib import Path
import pandas as pd,numpy as np,json,hashlib
from scipy.stats import t
P=Path(__file__).resolve().parent;raw=P/'raw'
b=pd.read_csv(raw/'baseline.csv.gz',dtype={'hs92':str,'consensus':str,'strict':str})
own=pd.read_csv(raw/'exports.csv.gz',dtype={'hs92':str});prod=pd.read_csv(raw/'producer.csv',dtype={'division':str}).set_index(['division','year'])
d={y:pd.read_csv(raw/f'full_{y}.csv.gz',dtype={'hs92':str}) for y in [2017,2019,2021,2023]}
def sym(a,b):
 return (200*(b-a)/(a+b).replace(0,np.nan)).fillna(0)
def vol(i,s,e):
 x=np.array([prod.at[(i,y),'index'] for y in range(s+1,e+1)])
 return 100*np.log(x/100).sum() if np.isfinite(x).all() and (x>0).all() else np.nan
def logchange(i,s,e,col):
 x,y=prod.at[(i,s),col],prod.at[(i,e),col]
 return 100*np.log(y/x) if np.isfinite([x,y]).all() and x>0 and y>0 else np.nan
def outcomes(i,e):
 return {k:v for k,v in [('real_same',vol(i,e-2,e)),('real_next',vol(i,e,e+2)),('jobs_same',logchange(i,e-2,e,'jobs')),('jobs_next',logchange(i,e,e+2,'jobs')),('shipments_same',logchange(i,e-2,e,'foreign')),('shipments_next',logchange(i,e,e+2,'foreign')),('real_prior',vol(i,e-4,e-2)),('jobs_prior',logchange(i,e-4,e-2,'jobs'))]}
links=[];industry=[]
for version,z in own.groupby('version'):
 for start,end in zip([2017,2019,2021],[2019,2021,2023]):
  key=['hs92','destination'];a=b.merge(d[start],on=key,validate='one_to_one').merge(d[end],on=key,suffixes=('_0','_1'),validate='one_to_one')
  for y,k in [(start,'0'),(end,'1')]:
   v=z[z.year==y][key+['value']].rename(columns={'value':'own_'+k});a=a.merge(v,on=key,how='left',validate='one_to_one');a['own_'+k]=a['own_'+k].fillna(0)
  a['ext_ok']=(a.value_0>0)&(a.value_1>0)
  a['qty_ok']=a.ext_ok&(a.quantity_observed_tonnes_0>0)&(a.quantity_observed_tonnes_1>0)&(a.quantity_value_0>=.9*a.value_0)&(a.quantity_value_1>=.9*a.value_1)
  a['external_value']=sym(a.value_0,a.value_1);a['external_qty']=sym(a.quantity_observed_tonnes_0,a.quantity_observed_tonnes_1);a['own_growth']=sym(a.own_0,a.own_1);a['own_log']=100*(np.log1p(a.own_1)-np.log1p(a.own_0))
  a['shock_end']=end;a['version']=version
  links.append(a[['version','hs92','destination','mass','consensus','strict','shock_end','ext_ok','qty_ok','external_value','external_qty','own_growth','own_log','own_0','own_1']])
  for mapping in ['consensus','strict']:
   for scheme in ['external7','external7_no_russia']:
    q=a[a[mapping].notna()].copy()
    if scheme.endswith('no_russia'):q=q[q.destination!=643]
    for mode,mask,col in [('nominal','ext_ok','external_value'),('quantity','qty_ok','external_qty'),('nominal_qty_support','qty_ok','external_value')]:
     q['covered']=q.mass*q[mask];q['z']=q.covered*q[col]
     for i,h in q.groupby(mapping):
      if (i,end) not in prod.index:continue
      base=h.mass.sum();cover=h.covered.sum()
      a0,a1=h.own_0.sum(),h.own_1.sum();expg=200*(a1-a0)/(a1+a0) if a0+a1>0 else 0
      # Realized export response for fixed basket; identical fixed outcome for all demand modes.
      industry.append(dict(version=version,mapping=mapping,scheme=scheme,mode=mode,division=i,shock_end=end,base=base,coverage=cover/base,demand=h.z.sum()/cover if cover else np.nan,export_growth=expg,exports_start=a0,exports_end=a1,**outcomes(i,end)))
links=pd.concat(links,ignore_index=True);panel=pd.DataFrame(industry)
def fe_fit(q,xcol,ycol,controls=[]):
 q=q.dropna(subset=[xcol,ycol,*controls]).copy()
 if q.division.nunique()<5 or len(q)<12:return None
 C=np.column_stack([np.ones(len(q)),pd.get_dummies(q.division,drop_first=True,dtype=float),pd.get_dummies(q.shock_end,drop_first=True,dtype=float),*[q[c].to_numpy() for c in controls]])
 U,S,_=np.linalg.svd(C,full_matrices=False);U=U[:,S>S[0]*1e-10];x=q[xcol].to_numpy();y=q[ycol].to_numpy();x=x-U@(U.T@x);y=y-U@(U.T@y)
 xx=x@x;df=len(q)-U.shape[1]-1;G=q.division.nunique()
 if xx<1e-8 or df<=0:return None
 beta=x@y/xx;err=y-beta*x;ss=np.bincount(pd.factorize(q.division)[0],weights=x*err);se=np.sqrt(ss@ss/xx**2*G/(G-1)*(len(q)-1)/df);crit=t.ppf(.975,G-1)
 return dict(n=len(q),divisions=G,beta=beta,lo=beta-crit*se,hi=beta+crit*se,partial_r2=float((x@y)**2/(xx*(y@y))) if y@y>0 else 0)
def link_fit(q,x,y,weight):
 q=q.copy()
 # Recursively remove singleton groups; observations otherwise carry no residual variation.
 for _ in range(20):
  n=len(q)
  q=q[q.groupby(['hs92','destination']).hs92.transform('size')>1]
  q=q[q.groupby(['hs92','shock_end']).hs92.transform('size')>1]
  q=q[q.groupby(['destination','shock_end']).hs92.transform('size')>1]
  if len(q)==n:break
 if len(q)<100:return None
 w=np.ones(len(q)) if weight=='equal' else q.mass.to_numpy()
 if weight=='capped':w=np.minimum(w,np.quantile(w,.95))
 w=w/w.mean();z=q[[x,y]].to_numpy(float)
 groups=[pd.factorize(pd.MultiIndex.from_frame(q[cols]))[0] for cols in [['hs92','destination'],['hs92','shock_end'],['destination','shock_end']]]
 for j in range(1000):
  old=z.copy()
  for g in groups:
   den=np.bincount(g,weights=w);z-=np.column_stack([np.bincount(g,weights=w*z[:,k])[g]/den[g] for k in range(2)])
  if np.max(np.abs(z-old))<1e-8:break
 else:raise RuntimeError('FE convergence failure')
 vx,vy=z.T;xx=(w*vx*vx).sum()
 if xx<1e-8:return None
 beta=(w*vx*vy).sum()/xx;e=vy-beta*vx;score=w*vx*e
 ch=q.hs92.str[:2];dest=q.destination
 def variance(g):
  ix=pd.factorize(g)[0];G=ix.max()+1;s=np.bincount(ix,weights=score);return (s@s)*G/(G-1)
 va=variance(ch)+variance(dest)-variance(pd.MultiIndex.from_arrays([ch,dest]));G=min(ch.nunique(),dest.nunique());se=np.sqrt(va)/xx if va>=0 else np.nan;crit=t.ppf(.975,G-1)
 return dict(n=len(q),pairs=q[['hs92','destination']].drop_duplicates().shape[0],products=q.hs92.nunique(),destinations=dest.nunique(),chapters=ch.nunique(),beta=beta,lo=beta-crit*se if np.isfinite(se) else None,hi=beta+crit*se if np.isfinite(se) else None)
linktests=[];results=[];robust=[];primary=[];holdout=[]
for (version),q in links.groupby('version'):
 for scheme in ['external7','external7_no_russia']:
  a=q[q.consensus.notna()&q.ext_ok].copy()
  if scheme.endswith('no_russia'):a=a[a.destination!=643]
  for mode,x in [('nominal','external_value'),('quantity','external_qty'),('nominal_qty_support','external_value')]:
   r=a[a.qty_ok] if mode!='nominal' else a
   for weight in ['equal','capped','baseline']:
    for y in ['own_growth','own_log']:
     f=link_fit(r,x,y,weight)
     if f:linktests.append(dict(version=version,scheme=scheme,mode=mode,weight=weight,outcome=y,**f))
for (version,mapping,scheme,mode),a in panel.groupby(['version','mapping','scheme','mode']):
 for threshold in [.5,.7,.9]:
  g=a.groupby('division').agg(cov=('coverage','min'),periods=('shock_end','size'),base=('base','min'));g=g[(g['cov']>=threshold)&(g.periods==3)&(g.base>=100)]
  q=a[a.division.isin(g.index)].dropna(subset=['demand','export_growth','real_same','real_next','jobs_same','jobs_next','real_prior','jobs_prior'])
  pairs=[('demand','export_growth'),('demand','real_same'),('demand','real_next'),('demand','jobs_same'),('demand','jobs_next'),('export_growth','real_same'),('export_growth','real_next'),('export_growth','jobs_same'),('export_growth','jobs_next'),('demand','real_prior'),('demand','jobs_prior')]
  for x,y in pairs:
   f=fe_fit(q,x,y)
   if f:results.append(dict(version=version,mapping=mapping,scheme=scheme,mode=mode,threshold=threshold,predictor=x,outcome=y,sample='common',**f))
  # separate complete-case producer shipments cohort: compare entire chain on exact same observations.
  qq=q.dropna(subset=['shipments_same','shipments_next'])
  for x,y in [('demand','export_growth'),('demand','shipments_same'),('export_growth','shipments_same'),('export_growth','real_next'),('shipments_same','real_same'),('shipments_same','real_next'),('shipments_same','jobs_next')]:
   f=fe_fit(qq,x,y)
   if f:results.append(dict(version=version,mapping=mapping,scheme=scheme,mode=mode,threshold=threshold,predictor=x,outcome=y,sample='producer',**f))
  if (version,mapping,scheme,mode,threshold)==('HS92_archive','consensus','external7_no_russia','nominal',.7):
   primary=q.to_dict('records')
   for kind,vals in [('division',sorted(q.division.unique())),('shock_end',sorted(q.shock_end.unique()))]:
    for omit in vals:
     for x,y in [('demand','export_growth'),('export_growth','real_next'),('export_growth','jobs_next')]:
      f=fe_fit(q[q[kind]!=omit],x,y)
      if f:robust.append(dict(kind=kind,omitted=str(omit),predictor=x,outcome=y,**f))
   for x,y in [('demand','export_growth'),('export_growth','real_next'),('export_growth','jobs_next')]:
    f=fe_fit(q,x,y,['real_prior','jobs_prior'])
    if f:robust.append(dict(kind='prior_controls',omitted='none',predictor=x,outcome=y,**f))
 # Holdout: prediction using actual exports during exposure window, no causal or real-time forecast claim.
 if mapping=='consensus' and mode=='nominal':
  for y,recent in [('real_next','real_same'),('jobs_next','jobs_same')]:
   s=a[(a.coverage>=.7)&(a.base>=100)].dropna(subset=[y,'demand','export_growth',recent]);train=s[s.shock_end<2023].copy();test=s[s.shock_end==2023].copy()
   cols=[y,'demand','export_growth',recent];means=train.groupby('division')[cols].mean();test=test[test.division.isin(means.index)].copy()
   if len(test)<5:continue
   tr=train.join(means,on='division',rsuffix='_m');te=test.join(means,on='division',rsuffix='_m')
   yy=tr[y]-tr[y+'_m'];base=te[y+'_m']
   def rmse(cs):
    if not cs:pred=base
    else:
     X=np.column_stack([tr[c]-tr[c+'_m'] for c in cs]);T=np.column_stack([te[c]-te[c+'_m'] for c in cs]);pred=base+T@np.linalg.lstsq(X,yy,rcond=None)[0]
    return float(np.sqrt(np.mean((te[y]-pred)**2)))
   holdout.append(dict(version=version,scheme=scheme,outcome=y,n=len(test),mean=rmse([]),recent=rmse([recent]),recent_demand=rmse([recent,'demand']),recent_exports=rmse([recent,'export_growth']),recent_both=rmse([recent,'demand','export_growth'])))
# Descriptive accounting of all observed eligible exports, including links not in the fixed basket.
composition=[]
for version,q in own.groupby('version'):
 for scheme in ['external7','external7_no_russia']:
  bb=b if scheme=='external7' else b[b.destination!=643]
  z=q[~q.destination.isin([51,268,398,417,498,688,807])].copy()
  if scheme.endswith('no_russia'):z=z[z.destination!=643].copy()
  z=z.merge(bb[['hs92','destination']].assign(legacy=True),on=['hs92','destination'],how='left',validate='many_to_one')
  z['category']=np.where(z.legacy.eq(True),'legacy_link',np.where(z.hs92.isin(bb.hs92),'new_destination_existing_product','new_product_in_eligible_markets'))
  for y in [2017,2019,2021,2023]:
   a=z[z.year==y];tot=a.value.sum()
   for cat in ['legacy_link','new_destination_existing_product','new_product_in_eligible_markets']:
    val=a.loc[a.category==cat,'value'].sum();composition.append(dict(version=version,scheme=scheme,year=y,category=cat,value_usd_thousand=float(val),total_usd_thousand=float(tot),share=float(val/tot)))
def clean(x):
 if isinstance(x,float) and not np.isfinite(x):return None
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,list):return [clean(v) for v in x]
 return x
dct=clean(dict(schema=1,link_estimates=linktests,industry_estimates=results,robustness=robust,holdout=holdout,composition=composition,primary=primary,export_audit=json.loads((raw/'source.json').read_text())['audit'],input_sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in raw.iterdir() if f.is_file()}))
(P/'dashboard.json').write_text(json.dumps(dct,allow_nan=False,indent=2));panel.to_csv(P/'panel.csv',index=False);pd.DataFrame(linktests).to_csv(P/'link_estimates.csv',index=False);pd.DataFrame(results).to_csv(P/'industry_estimates.csv',index=False)
print('PRIMARY LINK');print(pd.DataFrame(linktests).query('version=="HS92_archive" and scheme=="external7_no_russia" and outcome=="own_growth"').to_string(index=False))
print('PRIMARY INDUSTRY');print(pd.DataFrame(results).query('version=="HS92_archive" and mapping=="consensus" and scheme=="external7_no_russia" and mode=="nominal" and threshold==.7').to_string(index=False))
print('HOLDOUT');print(pd.DataFrame(holdout).to_string(index=False))
