from pathlib import Path
import numpy as np,pandas as pd,json,hashlib
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score,roc_auc_score,brier_score_loss
from scipy.stats import t
P=Path(__file__).resolve().parent; R=P/'raw'
years=list(range(2017,2025)); data={}
for y in years:
 f=R/f'BACI_HS17_Y{y}_V202601_ARM.csv.gz';a=pd.read_csv(f,dtype={'k':str});assert (a.i==51).all() and (a.t==y).all()
 a.k=a.k.str.zfill(6);assert not a.duplicated(['k','j']).any();data[y]=a[['k','j','v']].copy()
cross=pd.read_csv(R/'hs_nace_crosswalk.csv',dtype=str);assert cross.hs.is_unique
mapdiv=cross.set_index('hs').division
ind=pd.read_csv(R/'industrial.csv',dtype={'division':str}).set_index(['division','year'])
BASE=['p_degree','d_degree','p_value','d_value','p_histdegree','d_histdegree','chapter_count','pair_prior']
GRAPH=['paths','resource','cosine']
def matrix(a,ps,ds):
 pivot=a.pivot(index='k',columns='j',values='v').reindex(index=ps,columns=ds).fillna(0)
 return pivot.to_numpy(float)
def build(th,scope):
 dd={y:(a[a.j!=643].copy() if scope=='no_russia' else a.copy()) for y,a in data.items()}
 rows=[];audit=[];events=[]
 for end in range(2019,2025):
  # All nodes are discovered only from the past. No future-only nodes in candidate grid.
  past=pd.concat([dd[y] for y in range(2017,end)])
  prior=past[past.v>=th];ps=sorted(prior.k.unique());ds=sorted(prior.j.unique())
  hist=matrix(prior.groupby(['k','j'],as_index=False).v.max(),ps,ds)>=th
  recent=matrix(pd.concat([dd[end-2],dd[end-1]]).groupby(['k','j'],as_index=False).v.sum(),ps,ds)
  # Active in either prior year, not sum crossing threshold.
  B=np.maximum(matrix(dd[end-2],ps,ds)>=th,matrix(dd[end-1],ps,ds)>=th).astype(float)
  prior_max=matrix(past.groupby(['k','j'],as_index=False).v.max(),ps,ds)
  target=matrix(dd[end],ps,ds);next_=matrix(dd[end+1],ps,ds) if end<2024 else None
  pi,di=np.where(~hist)
  pdeg=B.sum(1);ddeg=B.sum(0);pdg=np.maximum(1,pdeg);ddg=np.maximum(1,ddeg)
  # Bipartite length-three path, inverse intermediate node degree weights, and cosine projection.
  paths=B@(B.T@B);resource=(B/ddg)@((B.T/pdg)@B);C=B/np.sqrt(pdg)[:,None];cos=C@(C.T@B)
  chapters=np.array([p[:2] for p in ps]);chap=np.zeros_like(B)
  for ch in np.unique(chapters):ix=chapters==ch;chap[ix]=B[ix].sum(0)
  feat={'year':np.full(len(pi),end,dtype=np.int16),'hs':np.array(ps)[pi],'destination':np.array(ds)[di],
    'p_degree':pdeg[pi],'d_degree':ddeg[di],'p_value':recent.sum(1)[pi],'d_value':recent.sum(0)[di],
    'p_histdegree':hist.sum(1)[pi],'d_histdegree':hist.sum(0)[di],'chapter_count':chap[pi,di],'pair_prior':prior_max[pi,di],
    'paths':paths[pi,di],'resource':resource[pi,di],'cosine':cos[pi,di],'entry':(target[pi,di]>=th).astype(np.int8),'entry_value':target[pi,di]}
  feat['durable']=((target[pi,di]>=th)&(next_[pi,di]>=th)).astype(np.int8) if next_ is not None else np.full(len(pi),-1,dtype=np.int8)
  frame=pd.DataFrame(feat);rows.append(frame)
  new_all=dd[end][dd[end].v>=th].merge(prior[['k','j']].drop_duplicates().assign(old=True),on=['k','j'],how='left');new_all=new_all[new_all.old.isna()].copy()
  known=new_all.k.isin(ps)&new_all.j.isin(ds);num=int(frame.entry.sum());assert num==known.sum()
  audit.append(dict(year=end,threshold=th,scope=scope,candidates=len(frame),products=len(ps),destinations=len(ds),entries=num,all_entries=len(new_all),covered_entry_share=num/len(new_all) if len(new_all) else None,durable=int(frame.durable.sum()) if end<2024 else None,prevalence=num/len(frame)))
  if th==10 and scope=='all':
   q=frame[frame.entry==1][['year','hs','destination','entry_value','durable','resource','paths','cosine']].copy();events.append(q)
 return pd.concat(rows,ignore_index=True),audit,pd.concat(events,ignore_index=True) if events else None
def fit(frame,features,target,conditional=False):
 q=frame[frame.year<=2021]
 if conditional:q=q[q.entry==1]
 if target=='durable':q=q[q.durable>=0]
 X=np.log1p(q[features].to_numpy(dtype=float));y=q[target].to_numpy()
 assert set(y)=={0,1}
 return make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=500,random_state=0)).fit(X,y)
def score(model,q,cols):return model.predict_proba(np.log1p(q[cols].to_numpy(dtype=float)))[:,1]
def metrics(y,p):
 order=np.argsort(-p,kind='stable');n=len(y);positive=int(y.sum());m=dict(n=n,events=positive,prevalence=float(y.mean()),ap=float(average_precision_score(y,p)),auc=float(roc_auc_score(y,p)),brier=float(brier_score_loss(y,p)))
 for k in [100,500,1000]:
  k=min(k,n);v=int(y[order[:k]].sum());m[f'top{k}_hits']=v;m[f'top{k}_precision']=v/k;m[f'top{k}_recall']=v/positive
 return m
def bootstrap(q,y,p0,p1,seed):
 # Product-chapter resampling; approximate AP difference intervals, not shock-level inference.
 chap=q.hs.str[:2].to_numpy();groups=np.unique(chap);ix=np.searchsorted(groups,chap);rng=np.random.default_rng(seed)
 def prep(p):
  o=np.argsort(-p,kind='stable');last=np.r_[np.flatnonzero(np.diff(p[o])!=0),len(o)-1];return o,last
 def ap(w,pr):
  o,l=pr;cw=np.cumsum(w[o]);tp=np.cumsum(w[o]*y[o]);wp=np.diff(np.r_[0,tp[l]]);return np.sum(wp*np.divide(tp[l],cw[l],out=np.zeros(len(l)),where=cw[l]>0))/tp[-1] if tp[-1] else np.nan
 a,b=prep(p0),prep(p1); vals=[]
 for _ in range(199):
  count=np.bincount(rng.integers(len(groups),size=len(groups)),minlength=len(groups));w=count[ix];val=ap(w,b)-ap(w,a)
  if np.isfinite(val):vals.append(val)
 return dict(chapters=len(groups),draws=len(vals),lo=float(np.percentile(vals,2.5)),hi=float(np.percentile(vals,97.5)))
audit=[];results=[];boots=[];top=[];main_events=None
for th,scope in [(10,'all'),(10,'no_russia'),(1,'all'),(100,'all')]:
 print('building',th,scope,flush=True);f,aa,event=build(th,scope);audit+=aa
 if event is not None:main_events=event
 for task in ['entry','durable','retention']:
  target='entry' if task=='entry' else 'durable';conditional=task=='retention'
  cols0=BASE+(['entry_value'] if conditional else []);cols1=cols0+GRAPH
  m0=fit(f,cols0,target,conditional);m1=fit(f,cols1,target,conditional)
  for y in [2022,2023,2024] if task=='entry' else [2022,2023]:
   q=f[f.year==y]
   if conditional:q=q[q.entry==1]
   if not q[target].sum() or q[target].sum()==len(q):continue
   yy=q[target].to_numpy();p0=score(m0,q,cols0);p1=score(m1,q,cols1)
   for model,pp in [('baseline',p0),('graph',p1)]:results.append(dict(threshold=th,scope=scope,task=task,year=y,model=model,**metrics(yy,pp)))
   if th==10 and scope=='all' and y>=2023:
    boots.append(dict(task=task,year=y,delta_ap=float(average_precision_score(yy,p1)-average_precision_score(yy,p0)),**bootstrap(q,yy,p0,p1,y+len(task))))
    if task=='entry':
     ix=np.argsort(-p1,kind='stable')[:100]
     for j in ix:
      r=q.iloc[j];top.append(dict(year=y,hs=r.hs,destination=int(r.destination),predicted=float(p1[j]),entered=bool(r.entry),actual_usd_thousand=float(r.entry_value),durable=None if r.durable<0 else bool(r.durable)))
 print('done',th,scope,flush=True)
 del f
# Domestic outcomes and destination concentration. First-observed active links, including cold-start nodes
# (entry denominator and numerators defined using same observed history). Typical-producing division only.
def grow(i,s,e,k):
 if k=='index':
  a=np.array([ind.at[(i,y),k] for y in range(s+1,e+1)]);return float(100*np.log(a/100).sum()) if np.isfinite(a).all() and (a>0).all() else np.nan
 a,b=ind.at[(i,s),k],ind.at[(i,e),k];return float(100*np.log(b/a)) if np.isfinite([a,b]).all() and a>0 and b>0 else np.nan
dom=[]
for scope in ['all','no_russia']:
 past=set()
 for y in years:
  a=data[y].copy()
  if scope=='no_russia':a=a[a.j!=643].copy()
  a['division']=a.k.map(mapdiv);a=a[a.division.isin([f'{i:02}' for i in [7,8,9,*range(10,33)]])].copy()
  a['active']=a.v>=10;a['new']=[(k,d) not in past and s for k,d,s in a[['k','j','active']].itertuples(index=False,name=None)]
  nxt=data[y+1] if y<2024 else None;nextactive=set(nxt.loc[nxt.v>=10,['k','j']].itertuples(index=False,name=None)) if nxt is not None else set()
  for i,q in a.groupby('division'):
   if y<2019 or (i,y+1) not in ind.index:continue
   act=int(q.active.sum());ent=int(q.new.sum());dur=sum((k,d) in nextactive for k,d in q.loc[q.new,['k','j']].itertuples(index=False,name=None)) if y<2024 else None
   sh=q.groupby('j').v.sum()/q.v.sum();hhi=float((sh*sh).sum())
   dom.append(dict(scope=scope,division=i,year=y,active=act,entries=ent,durable=dur,entry_share=100*ent/act if act else None,export_value=float(q.v.sum()),hhi=hhi,real_next=grow(i,y,y+1,'index'),jobs_next=grow(i,y,y+1,'jobs'),real_prior=grow(i,y-1,y,'index'),jobs_prior=grow(i,y-1,y,'jobs')))
  past.update(a.loc[a.active,['k','j']].itertuples(index=False,name=None))
dom=pd.DataFrame(dom);dom['hhi_change']=dom.sort_values('year').groupby(['scope','division']).hhi.diff()*100
def fit_dom(q,x,y,prior=False):
 cols=[x,y]+(['real_prior','jobs_prior'] if prior else []);q=q.dropna(subset=cols)
 if len(q)<20 or q.division.nunique()<5:return
 C=np.column_stack([np.ones(len(q)),pd.get_dummies(q.division,drop_first=True,dtype=float),pd.get_dummies(q.year,drop_first=True,dtype=float),*[q[c] for c in cols[2:]]]);u,s,_=np.linalg.svd(C,full_matrices=False);u=u[:,s>s[0]*1e-10];X=q[x].to_numpy();Y=q[y].to_numpy();X=X-u@(u.T@X);Y=Y-u@(u.T@Y);xx=X@X
 if xx<1e-10 or len(q)<=u.shape[1]+1:return
 be=X@Y/xx;e=Y-X*be;G=q.division.nunique();ss=np.bincount(pd.factorize(q.division)[0],weights=X*e);se=np.sqrt(ss@ss/xx**2*G/(G-1)*(len(q)-1)/(len(q)-u.shape[1]-1));cv=t.ppf(.975,G-1);return dict(n=len(q),divisions=G,beta=float(be),lo=float(be-cv*se),hi=float(be+cv*se))
domfit=[]
for scope,q in dom.groupby('scope'):
 for y in ['real_next','jobs_next','hhi_change']:
  for prior in [False,True]:
   r=fit_dom(q,'entry_share',y,prior)
   if r:domfit.append(dict(scope=scope,outcome=y,prior_controls=prior,**r))
def clean(x):
 if isinstance(x,float) and not np.isfinite(x):return None
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,list):return [clean(v) for v in x]
 return x
out=clean(dict(schema=1,audit=audit,metrics=results,bootstrap=boots,top_examples=top,domestic_estimates=domfit,domestic=dom.to_dict('records'),source_sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in R.iterdir() if f.is_file()}))
(P/'dashboard.json').write_text(json.dumps(out,indent=2,allow_nan=False));pd.DataFrame(results).to_csv(P/'metrics.csv',index=False);pd.DataFrame(audit).to_csv(P/'audit.csv',index=False);dom.to_csv(P/'domestic.csv',index=False);main_events.to_csv(P/'entry_events.csv',index=False)
print(pd.DataFrame(results).query('threshold==10 and scope=="all"')[['task','year','model','n','events','ap','auc','top100_hits','top500_hits']].to_string(index=False));print(pd.DataFrame(boots).to_string(index=False));print(pd.DataFrame(domfit).to_string(index=False))
