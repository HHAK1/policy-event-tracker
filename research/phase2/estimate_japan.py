"""Prespecified continuous-exposure event study. No implicit zeros or imputation."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.linalg import qr
from scipy.stats import t as tdist, f as fdist

def prepare(data):
    c={v:k for k,v in data['countries'].items()}
    obs=pd.DataFrame([r for q in data['queries'] for r in q['rows']])
    if obs.empty:return pd.DataFrame(),{}
    m=obs[obs.flow.eq('M')].copy()
    m['country']=m.reporter.map(c)
    v=m.pivot(index=['country','product','year'],columns='partner',values='value').reset_index().rename(columns={0:'world',392:'japan'})
    for k in ['world','japan']:
        if k not in v:v[k]=np.nan
    v['cell']=v.country+'_'+v['product']
    b=v[v.year.between(2003,2005)&v.world.gt(0)&v.japan.notna()&v.japan.le(v.world)].groupby('cell').agg(n=('year','nunique'),j=('japan','sum'),w=('world','sum'))
    b=b[b.n.eq(3)]
    v['exp']=v.cell.map(b.j/b.w)
    v['alternative']=v.world-v.japan
    v.loc[v.alternative.lt(0),'alternative']=np.nan
    y=obs[(obs.flow=='X')&(obs.partner==0)&(obs.reporter==392)]
    shock={str(p):{str(int(z.year)):float(z.value) for z in g.itertuples()} for p,g in y.groupby('product')}
    coverage={'rows':len(obs),'queries':len(data['queries']),'retained_queries':sum(q['status']=='retained' for q in data['queries']),
              'failed_queries':sum(q['status']=='unavailable' for q in data['queries']),
              'base_cells':len(b),'base_possible_cells':len(c)*len(data['products']),
              'explicit_zero_japan':int(m[(m.partner==392)&m.value.eq(0)].shape[0]),'base_exposure_quantiles':dict(zip(['min','q25','median','q75','max'],map(float,(b.j/b.w).quantile([0,.25,.5,.75,1])))) if len(b) else {},
              'country_counts':v[v.exp.notna()].groupby('country').cell.nunique().to_dict(),'japan_exports':shock}
    # Strictly comparable car quantity: unestimated count, consistent unit.
    q=m[(m.partner==0)&(m['product']=='8703')].copy()
    q['quantity']=pd.to_numeric(q.qty,errors='coerce')
    q=q[q.qty_unit_abbr.astype(str).str.lower().isin(['u','number of items','number','no.'])&q.estimated_qty.eq(False)&q.quantity.gt(0)]
    v=v.merge(q[['country','product','year','quantity']],on=['country','product','year'],how='left')
    coverage['strict_car_quantity_rows']=len(q)
    return v,coverage

def fit(v,outcome='world',start=2006,end=2015,ref=2010,primary=2011,balanced=False,auto=False,omit=None,skip_wild=False):
    if v.empty:return {'status':'abandoned','reason':'no acquired rows'}
    d=v[v.year.between(start,end)&v.exp.notna()&v[outcome].gt(0)].copy()
    if auto:d=d[d['product'].isin(['8703','8704','8708','8407'])]
    if omit:d=d[d.country.ne(omit)]
    if balanced:
        cells=d.groupby('cell').year.nunique();d=d[d.cell.isin(cells[cells.eq(end-start+1)].index)]
    G=d.country.nunique(); n=len(d); cells=d.cell.nunique()
    ret={'n':n,'countries':G,'cells':cells,'products':d['product'].nunique(),'status':'abandoned'}
    if G<8 or cells<25 or ret['products']<4:return ret|{'reason':'prespecified minimum support not met'}
    yrs=[y for y in range(start,end+1) if y!=ref]
    x=np.array([d.exp.to_numpy()*10*(d.year.to_numpy()==y) for y in yrs]).T
    f=np.column_stack([pd.get_dummies(s,dtype=float).to_numpy() for s in [d.cell,d.country+'_'+d.year.astype(str),d['product']+'_'+d.year.astype(str)]])
    Q,R,p=qr(f,mode='economic',pivoting=True)
    rank=int(np.sum(np.abs(np.diag(R))>abs(R[0,0])*max(f.shape)*np.finfo(float).eps))
    Q=Q[:,:rank]; X=x-Q@(Q.T@x); y=np.log(d[outcome].to_numpy()); y=y-Q@(Q.T@y)
    k=len(yrs)
    if np.linalg.matrix_rank(X,tol=1e-8)<k or n-rank-k<=0:return ret|{'reason':'rank deficient'}
    bread=np.linalg.inv(X.T@X);beta=bread@X.T@y;u=y-X@beta
    cl=d.country.to_numpy(); groups=sorted(set(cl))
    scores=np.array([X[cl==g].T@u[cl==g] for g in groups])
    scale=G/(G-1)*(n-1)/(n-rank-k)
    V=scale*bread@scores.T@scores@bread
    se=np.sqrt(np.maximum(np.diag(V),0));crit=tdist.ppf(.975,G-1)
    coefs=[{'year':yr,'beta':float(b),'se':float(s),'lo':float(b-crit*s),'hi':float(b+crit*s)} for yr,b,s in zip(yrs,beta,se)]
    leads=[i for i,yr in enumerate(yrs) if yr<ref]
    pre=None
    if leads and np.linalg.matrix_rank(V[np.ix_(leads,leads)])==len(leads):
        pre=float(fdist.sf(beta[leads]@np.linalg.solve(V[np.ix_(leads,leads)],beta[leads])/len(leads),len(leads),G-1))
    # Sign-flip score sensitivity under restricted null, not an independent-shock bootstrap.
    wild=None
    if not skip_wild and primary in yrs:
        j=yrs.index(primary);oth=np.delete(X,j,axis=1)
        resid=y-oth@np.linalg.lstsq(oth,y,rcond=None)[0]; xp=X[:,j]-oth@np.linalg.lstsq(oth,X[:,j],rcond=None)[0]
        s=np.array([xp[cl==g]@resid[cl==g] for g in groups])
        rng=np.random.default_rng(42); signs=rng.choice([-1,1],(999,G))
        wild=float((1+np.sum(abs(signs@s)>=abs(s.sum())))/1000)
    return ret|{'status':'estimated','fe_rank':rank,'coefs':coefs,'pretrend_p':pre,'wild_score_p_primary':wild,'reference':ref,
                'exposure_cells':int(d[['cell','exp']].drop_duplicates().shape[0]),'country_list':groups}
def run(path,out):
    data=json.loads(path.read_text());v,c=prepare(data)
    res={'coverage':c,'primary':fit(v),'japan':fit(v,'japan'),'alternative':fit(v,'alternative'),
         'balanced':fit(v,balanced=True),'auto':fit(v,auto=True),'placebo_2008':fit(v,start=2006,end=2010,ref=2007,primary=2008),
         'quantity':{'status':'not estimated','reason':'car-only quantity cannot meet four-product design threshold'},
         'leave_one_out':{}}
    if res['primary']['status']=='estimated':
        for name in res['primary']['country_list']:
            r=fit(v,omit=name,skip_wild=True)
            res['leave_one_out'][name]=next((z['beta'] for z in r.get('coefs',[]) if z['year']==2011),None)
    out.write_text(json.dumps(res,indent=2,allow_nan=False))
    print('Japan: ',{k:{j:v for j,v in r.items() if j not in ['coefs','country_list']} for k,r in res.items() if k not in ['coverage','leave_one_out']})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('panel',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.panel,a.out)
