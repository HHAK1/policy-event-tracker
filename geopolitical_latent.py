"""Dynamic nominal item-response factorization on historical recurring UN titles.
A regularized latent representation, not an ideological ideal point or alliance.
Fit title parameters using 2008-20 alone; evaluate 2021-25 before yearly updates.
"""
from __future__ import annotations
import argparse, gzip, json, math
from collections import Counter
from pathlib import Path
from geopolitical_regimes import ROOT, VOTE_PATH, YEARS, normalize, matched_titles, clean, sha, pairwise
from un_vote_research import read as read_votes

OUTPUT=ROOT/'data/geopolitical_latent.json.gz'
SCHEMA='apw-geopolitical-latent-v1'
LABELS='YNA'
TRAIN_END=2020
K=2
LAMBDA_X=1.5
LAMBDA_STEP=5.
LAMBDA_ITEM=4.
SEEDS=(7,19)

def unpack(theta,T,N,J):
    a=T*N*K;b=a+J*K*2
    return theta[:a].reshape(T,N,K),theta[a:b].reshape(J,K,2),theta[b:].reshape(J,2)
def logits_for(X,W,B):
    import numpy as np
    # Reference category Y (class 0) has logit 0. No forced ordinal treatment of A.
    logit=np.einsum('...k,jkc->...jc',X,W)+B
    return np.concatenate([np.zeros(logit.shape[:-1]+(1,)),logit],axis=-1)
def softmax(z):
    import numpy as np
    z=z-z.max(axis=-1,keepdims=True);q=np.exp(z);return q/q.sum(axis=-1,keepdims=True)
def objective(theta,Y):
    import numpy as np
    from scipy.special import logsumexp
    T,N,J,_=Y.shape;X,W,B=unpack(theta,T,N,J)
    z=logits_for(X,W,B);P=softmax(z);valid=Y.sum(axis=-1,keepdims=True)
    # Summed log loss with fixed MAP-style penalties. Missing vote rows are exactly zero.
    loss=float((logsumexp(z,axis=-1)*valid[...,0]-(Y*z).sum(axis=-1)).sum())
    d=P*valid-Y;d=d[...,1:]
    gx=np.einsum('tnjc,jkc->tnk',d,W);gw=np.einsum('tnjc,tnk->jkc',d,X);gb=d.sum(axis=(0,1))
    steps=X[1:]-X[:-1]
    loss+=.5*(LAMBDA_X*(X*X).sum()+LAMBDA_STEP*(steps*steps).sum()+LAMBDA_ITEM*((W*W).sum()+.25*(B*B).sum()))
    gx+=LAMBDA_X*X;gx[1:]+=LAMBDA_STEP*steps;gx[:-1]-=LAMBDA_STEP*steps
    gw+=LAMBDA_ITEM*W;gb+=.25*LAMBDA_ITEM*B
    return loss,np.r_[gx.ravel(),gw.ravel(),gb.ravel()]

def update_state(prev,W,B,Y):
    import numpy as np
    from scipy.special import logsumexp
    from scipy.optimize import minimize
    n=len(prev)
    def f(v):
        X=v.reshape(n,K);z=logits_for(X,W,B);P=softmax(z);valid=Y.sum(axis=-1,keepdims=True)
        loss=float((logsumexp(z,axis=-1)*valid[...,0]-(Y*z).sum(axis=-1)).sum())
        g=np.einsum('njc,jkc->nk',(P*valid-Y)[...,1:],W)
        diff=X-prev
        loss+=.5*(LAMBDA_X*(X*X).sum()+LAMBDA_STEP*(diff*diff).sum());g+=LAMBDA_X*X+LAMBDA_STEP*diff
        return loss,g.ravel()
    res=minimize(f,prev.ravel().copy(),method='L-BFGS-B',jac=True,options={'maxiter':160,'ftol':1e-10,'gtol':1e-5})
    if not res.success:raise RuntimeError('State optimizer: '+res.message)
    return res.x.reshape(n,K)

def compile_latent(votes):
    import numpy as np
    from scipy.optimize import minimize
    from geopolitical_forecast import metric
    codes=votes['country_codes'];blocks={y:[r for r in votes['ballots'] if int(r[0][:4])==y] for y in YEARS}
    titles=matched_titles([blocks[y] for y in YEARS if y<=TRAIN_END])
    # Cohort eligibility uses pre-holdout training years only: every seed year >=80%.
    keep=np.ones(len(codes),dtype=bool)
    for y in (2008,2009):
        mat=np.array([list(r[5]) for r in blocks[y] if normalize(r[3]) in titles])
        keep &= np.isin(mat,list(LABELS)).mean(axis=0)>=.8
    idx=np.flatnonzero(keep);cohort=[codes[i] for i in idx];arm=cohort.index('ARM')
    J=len(titles);N=len(idx);Y=[];title_refs={}
    for y in YEARS:
        counts=Counter(normalize(r[3]) for r in blocks[y])
        tab={normalize(r[3]):r for r in blocks[y] if counts[normalize(r[3])]==1}
        target=np.zeros((N,J,3));refs=[]
        for j,title in enumerate(titles):
            r=tab.get(title)
            if r is None:continue
            v=np.array(list(r[5]))[idx]
            target[:,j,:]=np.stack([v==c for c in LABELS],axis=-1)
            refs.append([j,r[2],r[1]])
        Y.append(target);title_refs[str(y)]=refs
    Y=np.array(Y);T=YEARS.index(TRAIN_END)+1;train=Y[:T]
    fitting=[]
    for seed in SEEDS:
        rng=np.random.default_rng(seed)
        start=rng.normal(0,.15,T*N*K+J*K*2+J*2)
        res=minimize(lambda a:objective(a,train),start,jac=True,method='L-BFGS-B',
                     options={'maxiter':650,'ftol':1e-9,'gtol':1e-4,'maxcor':12})
        fitting.append(res)
    best=min(fitting,key=lambda r:r.fun)
    # L-BFGS can stop at iteration cap; report status and gradient rather than claim convergence.
    X,W,B=unpack(best.x,T,N,J)
    states=list(X);current=X[-1].copy()
    predictions={k:[] for k in ('country_title_memory','dynamic_latent','graph_latent')}
    actuals=[];obs_year=[];obs_country=[];arm_records=[]
    for t in range(T,len(YEARS)):
        y=YEARS[t];actual=Y[t]
        # All history up to y-1 for country/title baseline, time-decayed 0.8.
        hist=Y[:t];decay=.8**np.arange(t-1,-1,-1)
        counts=np.einsum('t,tnjc->njc',decay,hist)
        prior=hist[-1].sum(axis=1)+.5;prior=prior/prior.sum(axis=1,keepdims=True)
        memory=counts+prior[:,None,:]*.5;memory=memory/memory.sum(axis=-1,keepdims=True)
        pred=softmax(logits_for(current,W,B))
        # Previous year's all-roll-call graph, not current ballot peers.
        raw=np.array([list(r[5]) for r in blocks[y-1]])[:,idx];k,_=pairwise(raw,20)
        adj=np.where(np.isfinite(k)&(k>0),k,0)
        denom=adj.sum(axis=1,keepdims=True)
        neighbor=np.divide(adj@current,denom,out=current.copy(),where=denom>0)
        smooth=.75*current+.25*neighbor
        gp=softmax(logits_for(smooth,W,B))
        valid=actual.sum(axis=-1)>0
        actuals.extend(actual[valid].argmax(axis=-1));obs_year.extend([y]*int(valid.sum()));obs_country.extend(np.where(valid)[0].tolist())
        for name,prob in [('country_title_memory',memory),('dynamic_latent',pred),('graph_latent',gp)]:predictions[name].extend(prob[valid])
        ids={ref[0]:ref for ref in title_refs[str(y)]}
        for j in np.flatnonzero(valid[arm]):
            arm_records.append({'year':y,'title_index':int(j),'record':ids[j][1],'symbol':ids[j][2],'actual':int(actual[arm,j].argmax()),
                                'probabilities':{k:[clean(v,6) for v in m[arm,j]] for k,m in [('country_title_memory',memory),('dynamic_latent',pred),('graph_latent',gp)]}})
        # Real y votes now become history for the next forecast; title parameters fixed.
        current=update_state(current,W,B,actual);states.append(current)
    # Fixed training-only display rotation from PCA on training state coordinates.
    # Sign chosen deterministically by largest loading; axes are arbitrary latent coordinates.
    flat=X.reshape(-1,K);center=flat.mean(0)
    _,_,V=np.linalg.svd(flat-center,full_matrices=False)
    for j in range(K):
        ii=np.abs(V[j]).argmax()
        if V[j,ii]<0:V[j]*=-1
    coords=(np.array(states)-center)@V.T
    weights=np.einsum('ak,jkc->jac',V,W)
    # State and factor uncertainty is not quantified; display scale is common after fixed rotation.
    ys=np.array(actuals);yr=np.array(obs_year);cs=np.array(obs_country)
    results={}
    for key,p in predictions.items():
        p=np.array(p)
        results[key]={'all':metric(ys,p),'armenia':metric(ys[cs==arm],p[cs==arm]),
                      'years':{str(y):metric(ys[yr==y],p[yr==y]) for y in range(2021,2026)}}
    return {'schema':SCHEMA,'source_sha256':sha(VOTE_PATH),'years':YEARS,'train_end':TRAIN_END,'countries':cohort,
            'titles':titles,'title_records':title_refs,'country_names':{c:votes['country_names'][c] for c in cohort},
            'train_cast':int(train.sum()),'test_cast':len(ys),'arm_test':int((cs==arm).sum()),'metrics':results,
            'fit_attempts':[{'seed':s,'objective':clean(r.fun,5),'iterations':int(r.nit),'converged':bool(r.success),
                             'gradient_max':clean(np.abs(r.jac).max(),5),'message':str(r.message)} for s,r in zip(SEEDS,fitting)],
            'coordinates':[[[clean(v,6) for v in row] for row in year] for year in coords],
            'title_loadings':[[[clean(v,6) for v in row] for row in j] for j in weights],
            'arm_records':arm_records,'penalties':{'state':LAMBDA_X,'step':LAMBDA_STEP,'item':LAMBDA_ITEM,'graph_mix':.25}}

def read(path=OUTPUT):
    return json.loads(gzip.decompress(Path(path).read_bytes()))
def verify(p):
    assert p['schema']==SCHEMA and p['source_sha256']==sha(VOTE_PATH)
    assert p['train_end']==2020 and p['years']==YEARS and 'ARM' in p['countries']
    assert len(p['titles'])==len(set(p['titles'])) and len(p['coordinates'])==len(p['years'])
    for row in p['coordinates']:assert len(row)==len(p['countries']) and all(len(v)==2 and all(math.isfinite(z) for z in v) for v in row)
    assert len(p['arm_records'])==p['arm_test']
    for r in p['arm_records']:
        for v in r['probabilities'].values():assert len(v)==3 and min(v)>=0 and max(v)<=1 and abs(sum(v)-1)<2e-6
    assert all(v['all']['n']==p['test_cast'] and v['armenia']['n']==p['arm_test'] for v in p['metrics'].values())
    return True
def main():
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');a=a.parse_args()
    if a.verify:verify(read());print('Latent snapshot verified');return
    p=compile_latent(read_votes(VOTE_PATH));verify(p)
    OUTPUT.write_bytes(gzip.compress(json.dumps(p,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode(),mtime=0))
    print('cohort',len(p['countries']),'titles',len(p['titles']),'train/test',p['train_cast'],p['test_cast'],'ARM',p['arm_test'])
    print(p['fit_attempts'])
    for k,m in p['metrics'].items():print(k,m['all'],m['armenia'])
if __name__=='__main__':main()
