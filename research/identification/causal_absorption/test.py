"""Balanced differential-exposure design. No outcome-based model selection.
Run from any directory; Python/pandas/numpy/scipy only.
"""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t, f
P=Path(__file__).resolve().parent; R=P.parent
D=pd.read_csv(P/'industrial_input.csv',dtype={'industry':str})
A=pd.read_csv(R/'statutory_industrial/exposure.csv',dtype={'industry':str})
E=pd.read_csv(R/'industrial_external_shocks/exposure.csv',dtype={'industry':str})
Y=list(range(2017,2024)); B=2021
# Realized trade contraction is a rival descriptive exposure, not a control in the primary legal design.
E=E.pivot(index=['exporter','industry'],columns='year',values='z')
E['realized']=E[2023]-E[2021]
A=A.merge(E[['realized']].reset_index(),on=['exporter','industry'],how='left')
def controls(q):
    return np.column_stack([np.ones(len(q)),q.s,pd.get_dummies(q.exporter,drop_first=True,dtype=float),pd.get_dummies(q.industry,drop_first=True,dtype=float)])
def fit(q,y,exposure='z',wild=False):
    # FWL: industry-clustered CR1, exact residualization of nuisance regressors.
    C=controls(q);z=q[exposure].to_numpy();y=np.asarray(y)
    Q=np.linalg.svd(C,full_matrices=False);rank=(Q[1]>Q[1][0]*1e-10).sum();U=Q[0][:,:rank]
    x=z-U@(U.T@z);r=y-U@(U.T@y);xx=x@x
    if xx<1e-12: raise ValueError('no residual treatment')
    beta=x@r/xx;e=r-x*beta;groups,ind=np.unique(q.industry,return_inverse=True)
    G=len(groups);N=len(x);k=rank+1;adj=G/(G-1)*(N-1)/(N-k)
    scores=np.bincount(ind,weights=x*e);se=np.sqrt(adj*(scores@scores))/xx
    p=2*t.sf(abs(beta/se),G-1);crit=t.ppf(.975,G-1);crit90=t.ppf(.95,G-1)
    # null-imposed wild cluster bootstrap-t, fixed seed, 9999 draws.
    wp=np.nan
    if wild:
        rng=np.random.default_rng(20261227)
        W=rng.choice([-1,1],(G,9999)); v=r[:,None]*W[ind]
        rv=v-U@(U.T@v); b=x@rv/xx;ev=rv-x[:,None]*b
        S=np.zeros((G,len(x)));S[ind,np.arange(len(x))]=x
        sb=np.sqrt(adj*np.sum((S@ev)**2,axis=0))/xx
        wp=(1+np.sum(np.abs(b/sb)>=abs(beta/se)))/(1+len(b))
    return dict(n=N,countries=q.exporter.nunique(),clusters=G,beta=beta,se=se,p=p,wild_p=wp,lo=beta-crit*se,hi=beta+crit*se,lo90=beta-crit90*se,hi90=beta+crit90*se,exposure_sd=z.std(),resid_sd=x.std(),max_group_leverage=max(np.bincount(ind,weights=x*x))/xx), (x,r,e,ind,adj,xx)
def panel(outcome):
    p=D[D.outcome==outcome].pivot(index=['exporter','industry'],columns='year',values='v').reset_index().merge(A,on=['exporter','industry'])
    return p.dropna(subset=Y).reset_index(drop=True)
def dif(q,y):return np.log(q[y]/q[B])
def contrast(q,kind):
    L=np.log(q[Y].to_numpy())
    if kind=='post_2023':return L[:,6]-L[:,4]
    if kind=='post_2022':return L[:,5]-L[:,4]
    if kind=='placebo_2019_21':return L[:,4]-L[:,2]
    if kind=='acceleration':return L[:,6]-2*L[:,4]+L[:,2]
    if kind=='detrended':
        x=np.arange(5)-2; slope=L[:,:5]@x/(x@x)
        return L[:,6]-L[:,4]-2*slope
    raise ValueError(kind)
outcomes=['employment','establishments','output_usd','value_added_usd','capital_formation_usd']
rows=[];events=[];loo=[];covers=[];pre=[]
for outcome in outcomes:
    q=panel(outcome);covers.append(dict(outcome=outcome,n=len(q),countries=q.exporter.nunique(),industries=q.industry.nunique(),positive_z=int(q.z.gt(0).sum()),z_max=q.z.max()))
    if len(q)<30 or q.exporter.nunique()<3:continue
    for year in Y:
        if year==B:continue
        res,_=fit(q,dif(q,year));events.append(dict(outcome=outcome,year=year,**res))
    # joint lead test using clustered covariance of coefficients from common sample.
    es=[fit(q,dif(q,year))[1] for year in Y if year<B];x,_,_,ind,adj,xx=es[0]
    scores=np.stack([np.bincount(ind,weights=x*e) for _,_,e,_,_,_ in es],axis=1);V=adj*scores.T@scores/xx**2
    b=np.array([x@r/xx for _,r,_,_,_,_ in es]);df=np.linalg.matrix_rank(V)
    stat=float(b@np.linalg.pinv(V)@b/df);pre.append(dict(outcome=outcome,statistic=stat,df=df,p=f.sf(stat,df,len(np.unique(ind))-1)))
    for kind in ['post_2022','post_2023','placebo_2019_21','acceleration','detrended']:
        res,_=fit(q,contrast(q,kind),wild=outcome=='employment')
        rows.append(dict(outcome=outcome,design='legal_screen',contrast=kind,**res))
    # same sample for legal and realized comparisons, not causal instruments
    same=q.dropna(subset=['realized']).reset_index(drop=True)
    if len(same)>=30:
        for exp in ['z','realized']:
            res,_=fit(same,contrast(same,'post_2023'),exposure=exp)
            rows.append(dict(outcome=outcome,design='same_sample_'+exp,contrast='post_2023',**res))
    if outcome=='employment':
        for key in ['exporter','industry']:
            for omit in sorted(q[key].unique()):
                a=q[q[key]!=omit]
                res,_=fit(a,contrast(a,'post_2023'))
                loo.append(dict(omit_type=key,omitted=omit,**res))
res=pd.DataFrame(rows)
# Holm adjustment across five outcomes for post_2023 primary horizon, conventional p values.
m=(res.design=='legal_screen')&(res.contrast=='post_2023')
pp=res.loc[m,'p'].sort_values();res.loc[pp.index,'holm_p']=np.minimum(1,np.maximum.accumulate(pp.to_numpy()*(len(pp)-np.arange(len(pp)))))
for name,df in [('estimates',res),('event_study',pd.DataFrame(events)),('leave_one_out',pd.DataFrame(loo)),('coverage',pd.DataFrame(covers)),('joint_pretrends',pd.DataFrame(pre))]:
    df.to_csv(P/(name+'.csv'),index=False,float_format='%.10g')
print(res[['outcome','design','contrast','n','beta','p','wild_p','lo','hi','holm_p']].to_string(index=False))
print(pd.DataFrame(covers));print(pd.DataFrame(pre))
