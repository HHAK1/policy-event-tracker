"""Chronological, source-linked UN ballot & edge forecasting. No causal claim.

All predictors dated before target calendar year (except the target resolution
title and identification fields, which are assumed known). Frozen revised
data, not a contemporaneous real-time vintage. Models fitted through 2020;
annual past observations update inputs but supervised parameters remain fixed.
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, math
from collections import Counter
from pathlib import Path
from geopolitical_regimes import ROOT, VOTE_PATH, TRADE_PATH, YEARS, normalize, pairwise, clean, sha, read as read_regimes
from un_vote_research import read as read_votes
from trade_network import read as read_trade

HEADLINES=ROOT/'data/geopolitical_headlines.json.gz'
REGIMES=ROOT/'data/geopolitical_regimes.json.gz'
OUTPUT=ROOT/'data/geopolitical_forecast.json.gz'
SCHEMA='apw-geopolitical-forecast-v1'
LABELS='YNA'
TEST=2021
VALID=2018
ORIGIN=list(range(2010,2026))
NULL_SEEDS=32

def pack_headlines(source):
    """Freeze only the English title, date and primary URL of retained records."""
    from corpus_audit import url_family
    data=json.loads(Path(source).read_text(encoding="utf-8"))
    seen={}
    for r in data:
        if r['language']!='en' or not '2008'<=r['publication_date'][:4]<='2025':continue
        if not r['headline'].strip() or r['office'] not in ('pm','president'):continue
        k=url_family(r['source'])
        seen.setdefault(k,[r['publication_date'],r['office'],r['headline'],r['source']])
    rows=sorted(seen.values(),key=lambda r:(r[0],r[3]))
    return {'schema':'apw-geopolitical-headlines-v1','source_sha256':sha(Path(source)),'rows':rows,
            'method':'Available English PM/president official listing headlines; URL-family dedup; no full articles; retained historical snapshot, not contemporaneous archive coverage.'}

def write_gzip(p,path):
    path.write_bytes(gzip.compress(json.dumps(p,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),mtime=0))
def read_gzip(path):
    return json.loads(gzip.decompress(Path(path).read_bytes()))

def normalized_rows(w):
    import numpy as np
    sums=w.sum(axis=1,keepdims=True)
    return np.divide(w,sums,out=np.zeros_like(w,dtype=float),where=sums>0)
def distribution(counts,prior,strength=.5):
    import numpy as np
    c=np.asarray(counts,dtype=float)+strength*prior
    return c/c.sum(axis=-1,keepdims=True)
def weightvec(w):
    import numpy as np
    w=np.asarray(w,dtype=float);s=w.sum()
    return w/s if s>0 else np.full(len(w),1/len(w))
def cat_array(vs):
    import numpy as np
    return np.stack([vs==c for c in LABELS],axis=-1).astype(float)
def prior_dist(h):
    return distribution(h.sum(axis=0),1/3,1.5)
def sim_matrices(history,targets,headlines):
    """Fit word+character TF-IDF only on historical text, not target-year titles."""
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    past=history+headlines
    sims=[]
    for kwargs in ({'analyzer':'word','ngram_range':(1,2),'token_pattern':r'(?u)\b\w+\b'},
                   {'analyzer':'char_wb','ngram_range':(3,5)}):
        vec=TfidfVectorizer(**kwargs,sublinear_tf=True,min_df=1,dtype=np.float64)
        h=vec.fit_transform(past);q=vec.transform(targets)
        sims.append((q@h.T).toarray())
    s=(sims[0]+sims[1])/2
    return np.clip(s[:,:len(history)],0,1),np.clip(s[:,len(history):],0,1)

def graph_weights(votes,arm):
    """Construct two-hop lagged voting graph; exclude ARM from intermediate nodes."""
    import numpy as np
    k,n=pairwise(votes,20)
    eligible=np.isin(votes,list(LABELS)).mean(axis=0)>=.8
    eligible[arm]=False
    ids=np.flatnonzero(eligible)
    sub=k[np.ix_(ids,ids)]
    pos=np.where(np.isfinite(sub)&(sub>0),sub,0)
    neg=np.where(np.isfinite(sub)&(sub<0),-sub,0)
    root=k[arm,ids]
    p=np.where(np.isfinite(root)&(root>0),root,0)
    m=np.where(np.isfinite(root)&(root<0),-root,0)
    hop=weightvec(weightvec(p)@normalized_rows(pos))
    return ids,np.stack([weightvec(p),hop,weightvec(m)]),root,pos,neg,n

def trade_weights(trade,year,codes):
    import numpy as np
    rows=trade['years'][str(year)]['rows']
    tab={(r[1],r[3]):r[4] for r in rows}
    world=tab['W00','M']+tab['W00','X']
    vals=np.array([tab[c,'M']+tab[c,'X'] if (c,'M') in tab and (c,'X') in tab else 0 for c in codes])
    missing=sum(not ((c,'M') in tab and (c,'X') in tab) for c in codes)
    return weightvec(vals),vals.sum()/world,missing

def make_features(votes,trade,headlines):
    import numpy as np
    codes=votes['country_codes'];arm=codes.index('ARM')
    by={y:[r for r in votes['ballots'] if int(r[0][:4])==y] for y in YEARS}
    arrays={y:np.array([list(r[5]) for r in by[y]]) for y in YEARS}
    hs={y:[r for r in headlines['rows'] if int(r[0][:4])==y] for y in YEARS}
    blocks=[]
    for year in ORIGIN:
        history=[r for y in range(max(2008,year-4),year) for r in by[y]]
        histvotes=cat_array(np.array([list(r[5]) for r in history]))
        prev=arrays[year-1];prior=prior_dist(cat_array(prev))
        htext=[r[3] for r in history];target=by[year];qtext=[r[3] for r in target]
        # Prior years' headline vocabulary only; retrieval features use t-1 English headlines.
        allh=[r for y in range(max(2008,year-4),year) for r in hs[y]]
        sims,h_sims=sim_matrices(htext,qtext,[r[2] for r in allh])
        recent=np.array([int(r[0][:4])==year-1 for r in allh],dtype=bool)
        hist_norm=np.array([normalize(t) for t in htext])
        age=np.array([year-int(r[0][:4]) for r in history])
        recency=.8**(age-1)
        ids,weights,root,pos,neg,_=graph_weights(prev,arm)
        tw,cov,missing=trade_weights(trade,year-2,[codes[i] for i in ids])
        past_title_set={normalize(z[3]) for k in range(2008,year) for z in by[k]}
        yearrows=[];peer_probs=[]
        for i,r in enumerate(target):
            actual=r[5][arm]
            if actual not in LABELS:continue
            sim=sims[i];exact=hist_norm==normalize(r[3])
            # Deterministic top 12 by similarity then record ordering. No current-year ballots.
            top=np.argsort(-sim,kind='stable')[:12]
            w=(sim[top]**2)*recency[top]
            knn=distribution(np.einsum('m,mck->ck',w,histvotes[top]),prior)
            ex=distribution(np.einsum('m,mck->ck',recency*exact,histvotes),prior)
            # If exact title exists use its own historical vote distribution, with semantic
            # retrieval as fallback for peers who did not cast any exact-title ballots.
            has_exact=np.einsum('m,mc->c',exact.astype(float),histvotes.sum(axis=-1))>0
            ballot_dist=np.where(has_exact[:,None],ex,knn)
            own=ballot_dist[arm]
            peer=ballot_dist[ids]
            msgs=weights@peer;economic=tw@peer
            nearest=int(top[0]);hn=np.flatnonzero(recent)
            hscores=h_sims[i,hn]
            # Sparse/uneven coverage flagged; similarities are retrieval signals, not stance.
            if len(hscores):
                order=np.argsort(-hscores,kind='stable')[:5];best_head=allh[hn[order[0]]]
                headline=[float(hscores[order[0]]),float(hscores[order].mean()),math.log1p(len(hscores))]
                headline_ref=[best_head[0],best_head[2],best_head[3],clean(hscores[order[0]],5)]
            else:headline=[0.,0.,0.];headline_ref=None
            # Target title metadata tag is deterministic lexical extraction (known title/agenda
            # metadata), but use only title-derived tags below, not vote outcomes.
            from un_vote_research import tag
            tt=tag(r[3],'','',r[1])
            topics=[float(k in tt) for k in ('ukraine-es11','ukraine','mideast','security','rights','development','decolonization')]
            base=np.r_[prior[arm],own,knn[arm],exact.sum()>0,float(sim[nearest]),math.log1p(int(exact.sum())),topics]
            # Graph features remain three distributions; signed neighbors are separate, no inverted vote.
            graph=np.r_[msgs.flatten(),float(len(ids))/200,float(np.isfinite(root).mean())]
            text=np.r_[headline]
            tradefeat=np.r_[economic,cov,missing/max(1,len(ids))]
            nearest_ref=[history[nearest][0],history[nearest][2],history[nearest][3],clean(sim[nearest],5)]
            # "novel" means no normalized exact title in retained history 2008..t-1, not just 4yr window.
            ever=normalize(r[3]) in past_title_set
            yearrows.append({'year':year,'date':r[0],'symbol':r[1],'id':r[2],'title':r[3],'actual':LABELS.index(actual),
                             'prior':prior[arm],'exact':ex[arm] if exact.any() and has_exact[arm] else prior[arm],
                             'retrieval':own,'base':base,'graph':graph,'trade':tradefeat,'headline':text,
                             'novel':not ever,'title_in_window':bool(exact.any()),
                             'nearest':nearest_ref,'headline_ref':headline_ref})
            peer_probs.append(peer)
        blocks.append({'year':year,'rows':yearrows,'peers':np.stack(peer_probs),'weights':weights,
                       'codes':[codes[i] for i in ids],'trade_coverage':clean(cov),'trade_missing':missing,
                       'headline_count':int(recent.sum()),'prior_ballots':len(prev),
                       'positive_edges':int(np.count_nonzero(pos)//2),
                       'negative_edges':int(np.count_nonzero(neg)//2),
                       'root_top':[[codes[ids[i]],clean(root[i]),clean(weights[0,i]),clean(weights[1,i]),clean(tw[i])] for i in np.argsort(-weights[0],kind='stable')[:12]]})
    return blocks

def metric(y,p):
    import numpy as np
    from sklearn.metrics import f1_score
    p=np.clip(p,1e-12,1);y=np.asarray(y,dtype=int);n=len(y)
    if n==0:return {'n':0,'accuracy':None,'macro_f1':None,'log_loss':None,'brier':None}
    pred=p.argmax(axis=1);one=np.eye(3)[y]
    # fixed three-category macro F1; annual sparse cells explicitly shown.
    return {'n':n,'accuracy':clean((pred==y).mean()),'macro_f1':clean(f1_score(y,pred,labels=[0,1,2],average='macro',zero_division=0)),
            'log_loss':clean(-np.log(p[np.arange(n),y]).mean()),'brier':clean(((p-one)**2).sum(axis=1).mean()),
            'actual_counts':np.bincount(y,minlength=3).tolist(),
            'confusion':[[int(((y==i)&(pred==j)).sum()) for j in range(3)] for i in range(3)]}

def train_predict(X,y,train,eval_idx,kind='logistic'):
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    if kind=='logistic':model=make_pipeline(StandardScaler(),LogisticRegression(C=.25,max_iter=1500,solver='lbfgs'))
    else:model=HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=7,learning_rate=.06,l2_regularization=2.,min_samples_leaf=20,early_stopping=False,random_state=2026)
    model.fit(X[train],y[train]);return model.predict_proba(X[eval_idx])

def run_ballot_forecast(blocks):
    import numpy as np
    rows=[r for b in blocks for r in b['rows']]
    years=np.array([r['year'] for r in rows]);y=np.array([r['actual'] for r in rows])
    features={k:np.stack([r[k] for r in rows]) for k in ('base','graph','trade','headline')}
    cat=lambda *k:np.column_stack([features[z] for z in k])
    uniform=np.vstack([np.c_[np.tile(b['peers'].mean(axis=1),(1,3)),np.stack([r['graph'][-2:] for r in b['rows']])] for b in blocks])
    matrices={'text_ml':(cat('base'),'logistic'),'graph_ml':(cat('base','graph'),'logistic'),
              'trade_ml':(cat('base','graph','trade'),'logistic'),'full_ml':(cat('base','graph','trade','headline'),'logistic'),
              'boosted_text':(cat('base'),'boost'),'boosted_uniform':(np.c_[features['base'],uniform],'boost'),'boosted_graph':(cat('base','graph'),'boost'),
              'boosted_trade':(cat('base','graph','trade'),'boost'),'boosted_full':(cat('base','graph','trade','headline'),'boost')}
    fixed={k:np.stack([r[k] for r in rows]) for k in ('prior','exact','retrieval')}
    result={}
    for cutoff,stop,label in [(VALID,TEST,'validation'),(TEST,2026,'test')]:
        train=years<cutoff;eval_idx=(years>=cutoff)&(years<stop)
        preds={k:p[eval_idx] for k,p in fixed.items()}
        for name,(X,kind) in matrices.items():preds[name]=train_predict(X,y,train,eval_idx,kind)
        ys=y[eval_idx];evyears=years[eval_idx];evalrows=[r for r,t in zip(rows,eval_idx) if t]
        novel=np.array([r['novel'] for r in evalrows],dtype=bool)
        summary={k:{'overall':metric(ys,p),'novel':metric(ys[novel],p[novel]),'seen':metric(ys[~novel],p[~novel]),
                    'years':{str(int(t)):metric(ys[evyears==t],p[evyears==t]) for t in sorted(set(evyears))}} for k,p in preds.items()}
        result[label]={'train_n':int(train.sum()),'test_n':len(ys),'models':summary}
        if label=='test':
            # Real topology vs label-permuted weights (train and test same specification),
            # preserves all three weight spectra and the temporal block, no exchangeability claim.
            null=[];null_boost=[]
            for seed in range(NULL_SEEDS):
                rng=np.random.default_rng(20261220+seed)
                parts=[]
                for b in blocks:
                    perm=rng.permutation(len(b['codes']))
                    mm=np.einsum('gk,bkc->bgc',b['weights'][:,perm],b['peers']).reshape(len(b['rows']),9)
                    # Preserve graph coverage features in null.
                    parts.append(np.c_[mm,np.stack([r['graph'][-2:] for r in b['rows']])])
                X=np.c_[features['base'],np.vstack(parts)]
                prob=train_predict(X,y,train,eval_idx)
                null.append(metric(ys,prob)['log_loss'])
                prob_boost=train_predict(X,y,train,eval_idx,'boost')
                null_boost.append(metric(ys,prob_boost)['log_loss'])
            result[label]['graph_null']={'seeds':NULL_SEEDS,'losses':null,'real':summary['graph_ml']['overall']['log_loss'],
                                         'text_only':summary['text_ml']['overall']['log_loss'],
                                         'median':clean(np.median(null)),'wins_vs_null':sum(summary['graph_ml']['overall']['log_loss']<z for z in null)}
            result[label]['boost_graph_null']={'seeds':NULL_SEEDS,'losses':null_boost,'real':summary['boosted_graph']['overall']['log_loss'],
                'text_only':summary['boosted_text']['overall']['log_loss'],'uniform':summary['boosted_uniform']['overall']['log_loss'],
                'median':clean(np.median(null_boost)),'wins_vs_null':sum(summary['boosted_graph']['overall']['log_loss']<z for z in null_boost)}
            # Per-ballot predictions and evidence, no numerical approximations masquerading as source votes.
            record=[]
            for i,r in enumerate(evalrows):
                model_probs={k:[clean(v,6) for v in p[i]] for k,p in preds.items()}
                record.append({k:r[k] for k in ('year','date','symbol','id','title','actual','novel','title_in_window','nearest','headline_ref')}|
                              {'probabilities':model_probs,'messages':[[clean(v,6) for v in r['graph'][a:a+3]] for a in (0,3,6)],
                               'trade_message':[clean(v,6) for v in r['trade'][:3]]})
            result['ballots']=record
            # Paired performance by calendar-year block for graph minus own-history model.
            result[label]['calibration']={}
            for name,p in preds.items():
                confidence=p.max(axis=1);correct=p.argmax(axis=1)==ys;bins=[]
                for lo,hi in zip(np.linspace(0,1,6)[:-1],np.linspace(0,1,6)[1:]):
                    take=(confidence>=lo)&((confidence<hi) if hi<1 else (confidence<=hi))
                    bins.append({'lo':clean(lo),'hi':clean(hi),'n':int(take.sum()),'confidence':clean(confidence[take].mean()) if take.any() else None,'accuracy':clean(correct[take].mean()) if take.any() else None})
                result[label]['calibration'][name]=bins
    result['coverage']=[{k:b[k] for k in ('year','trade_coverage','trade_missing','headline_count','prior_ballots','positive_edges','negative_edges','root_top')}|
                        {'graph_peers':len(b['codes']),'cast_targets':len(b['rows'])} for b in blocks]
    return result

def edge_forecast(votes):
    """Next-year Armenia--partner kappa forecast from prior graph excluding ARM."""
    import numpy as np
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import Ridge
    from sklearn.ensemble import HistGradientBoostingRegressor
    codes=votes['country_codes'];arm=codes.index('ARM')
    by={y:np.array([list(r[5]) for r in votes['ballots'] if int(r[0][:4])==y]) for y in YEARS}
    kn={y:pairwise(m,20) for y,m in by.items()}
    obs=[]
    for t in ORIGIN:
        # Construct on nodes observable before origin; holdout target missingness
        # only controls evaluation eligibility.
        k=kn[t-1][0];past=kn[t-2][0];target=kn[t][0]
        ids=np.flatnonzero((np.isin(by[t-1],list(LABELS)).mean(axis=0)>=.8)&np.isfinite(k[arm])&np.isfinite(past[arm]))
        ids=ids[ids!=arm];a=k[arm,ids];prev=past[arm,ids]
        w=k[np.ix_(ids,ids)];pos=np.where(np.isfinite(w)&(w>0),w,0);neg=np.where(np.isfinite(w)&(w<0),-w,0)
        P=normalized_rows(pos);N=normalized_rows(neg)
        h1=P@a;h2=P@h1;hn=N@a
        no=pos.sum(axis=1)==0;h1=np.where(no,a,h1);h2=np.where(no,a,h2);hn=np.where(neg.sum(axis=1)==0,a,hn)
        for i,c in enumerate(ids):
            if not np.isfinite(target[arm,c]):continue
            hist=[kn[y][0][arm,c] for y in range(2008,t) if np.isfinite(kn[y][0][arm,c])]
            own=[a[i],prev[i],float(np.mean(hist)),len(hist)/18]
            graph=[h1[i],h2[i],hn[i],pos[i].sum()/max(1,len(ids)-1),neg[i].sum()/max(1,len(ids)-1),
                   float(np.count_nonzero(pos[i]))/max(1,len(ids)-1)]
            obs.append({'year':t,'code':codes[c],'actual':target[arm,c],'own':own,'graph':graph,'n':int(kn[t][1][arm,c])})
    y=np.array([x['actual'] for x in obs]);years=np.array([x['year'] for x in obs]);own=np.array([x['own'] for x in obs]);g=np.array([x['graph'] for x in obs])
    train=years<TEST;test=~train;ytest=y[test];yt=years[test]
    pred={'persistence':own[test,0]}
    for name,X in [('own_ridge',own),('graph_ridge',np.c_[own,g]),('graph_boost',np.c_[own,g])]:
        model=HistGradientBoostingRegressor(max_iter=120,max_leaf_nodes=9,learning_rate=.06,l2_regularization=2,early_stopping=False,random_state=2026) if name=='graph_boost' else make_pipeline(StandardScaler(),Ridge(alpha=10))
        model.fit(X[train],y[train]);pred[name]=np.clip(model.predict(X[test]),-1,1)
    def score(y,p):
        return {'n':len(y),'mae':clean(np.abs(y-p).mean()),'rmse':clean(np.sqrt(((y-p)**2).mean()))}
    results={name:{'overall':score(ytest,p),'years':{str(t):score(ytest[yt==t],p[yt==t]) for t in sorted(set(yt))}} for name,p in pred.items()}
    # Display all observed test-country targets with models, for error analysis.
    held=[]
    for i,r in enumerate([r for r,k in zip(obs,test) if k]):
        held.append({'year':r['year'],'code':r['code'],'actual':clean(r['actual']),'n':r['n'],
                     'prior':clean(r['own'][0]),'neighbor':clean(r['graph'][0]),'pred':{k:clean(v[i]) for k,v in pred.items()}})
    return {'train_n':int(train.sum()),'test_n':int(test.sum()),'models':results,'rows':held}

def fe_fit(y,x,own,country,year,lead=None):
    """OLS with country/year fixed effects, two-way cluster sandwich.
    Negative CGM diagonal variance is reported unavailable, not clipped.
    """
    import numpy as np
    from scipy.stats import t as student
    c=np.asarray(country);t=np.asarray(year)
    C=np.unique(c);T=np.unique(t);n=len(y)
    # First coefficient is the lagged exposure; own lag then optional lead.
    cols=[np.asarray(x),np.asarray(own)]
    if lead is not None:cols.append(np.asarray(lead))
    cols+=[np.ones(n)]+[(c==v).astype(float) for v in C[1:]]+[(t==v).astype(float) for v in T[1:]]
    X=np.column_stack(cols);y=np.asarray(y)
    beta,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    if rank<X.shape[1]:return None
    e=y-X@beta;bread=np.linalg.inv(X.T@X);scores=X*e[:,None]
    def meat(groups):
        G=len(set(groups));g=np.array(groups)
        if G<2:return np.zeros((X.shape[1],X.shape[1]))
        vs=np.stack([scores[g==z].sum(axis=0) for z in sorted(set(groups))])
        return (G/(G-1))*((n-1)/(n-rank))*(vs.T@vs)
    V=bread@(meat(c)+meat(t)-meat([str(a)+'|'+str(b) for a,b in zip(c,t)]))@bread
    df=min(len(C),len(T))-1
    def coeff(i):
        se=math.sqrt(V[i,i]) if V[i,i]>0 else None
        crit=student.ppf(.975,df)
        return {'beta':clean(beta[i]),'se':clean(se) if se else None,'low':clean(beta[i]-crit*se) if se else None,
                'high':clean(beta[i]+crit*se) if se else None,'p':clean(2*student.sf(abs(beta[i]/se),df)) if se else None}
    return {'n':n,'countries':len(C),'years':len(T),'df':df,'effect':coeff(0),'own_lag':coeff(1),
            'lead':coeff(2) if lead is not None else None}

def panel_screen(regimes):
    import numpy as np
    trades=regimes['series']['trade']; codes=[c for c in trades['codes'] if c!='REST']
    X=np.array(trades['values'])[:,[trades['codes'].index(c) for c in codes]]*10 # units of 10 percentage points
    rows={}
    for mode in ('broad','matched'):
        data=regimes['series'][mode];Y=np.array(data['values'])[:,[data['codes'].index(c) for c in codes]]*10 # units of .1 kappa
        for direction in ('trade_to_vote','vote_to_trade'):
            a,b=(X,Y) if direction=='trade_to_vote' else (Y,X)
            dx=np.diff(a,axis=0);dy=np.diff(b,axis=0)
            obs=[]
            for i,t in enumerate(YEARS[2:],start=1):
                for j,c in enumerate(codes):
                    obs.append([c,t,dy[i,j],dx[i-1,j],dy[i-1,j],dx[i+1,j] if i+1<len(dx) else None])
            def fit(rs,lead=False):
                return fe_fit([r[2] for r in rs],[r[3] for r in rs],[r[4] for r in rs],[r[0] for r in rs],[r[1] for r in rs],[r[5] for r in rs] if lead else None)
            main=fit(obs)
            # same sample lag-only vs lead-inclusive, for falsification, not a valid IV.
            leadrows=[r for r in obs if r[-1] is not None]
            sensitivity={'before_2022':fit([r for r in obs if r[1]<2022]),
                          'omit_RUS':fit([r for r in obs if r[0]!='RUS']),
                          'omit_ARE':fit([r for r in obs if r[0]!='ARE']),
                          'omit_2025':fit([r for r in obs if r[1]<2025]),
                          'lead_common_sample':fit(leadrows),'lead_check':fit(leadrows,True)}
            loo=[]
            for c in codes:
                z=fit([r for r in obs if r[0]!=c])
                loo.append([c,z['effect']['beta'] if z else None])
            rows[mode+'_'+direction]={'mode':mode,'direction':direction,'main':main,'sensitivity':sensitivity,'leave_one_out':loo}
    # Holm correction across all four prespecified main p values, unavailable p treated as 1.
    order=sorted(rows,key=lambda k:rows[k]['main']['effect']['p'] if rows[k]['main']['effect']['p'] is not None else 1)
    last=0
    for i,k in enumerate(order):
        p=rows[k]['main']['effect']['p']
        last=max(last,min(1,(len(order)-i)*(p if p is not None else 1)))
        rows[k]['main']['holm_p']=clean(last) if p is not None else None
    return {'codes':codes,'specifications':rows,'units':{'trade_to_vote':'0.1 kappa units per 10 percentage point lagged share change','vote_to_trade':'10 percentage point share units per 0.1 lagged kappa change'}}

def verify(p):
    assert p['schema']==SCHEMA
    assert p['source_hashes']=={'votes':sha(VOTE_PATH),'trade':sha(TRADE_PATH),'headlines':sha(HEADLINES),'regimes':sha(REGIMES)},'Regenerate forecast research on input change'
    assert p['holdout']==[2021,2025]
    b=p['ballot'];r=b['ballots'];assert len(r)==b['test']['test_n']>0
    assert all(2021<=x['year']<=2025 and x['date'][:4]==str(x['year']) and x['actual'] in range(3) for x in r)
    assert len(set(x['id'] for x in r))==len(r)
    for x in r:
        assert int(x['nearest'][0][:4])<x['year']
        assert x['headline_ref'] is None or int(x['headline_ref'][0][:4])==x['year']-1
        for v in x['probabilities'].values():assert len(v)==3 and min(v)>=0 and max(v)<=1 and abs(sum(v)-1)<2e-6
    assert len(b['test']['graph_null']['losses'])==len(b['test']['boost_graph_null']['losses'])==NULL_SEEDS
    for k,m in b['test']['models'].items():assert m['overall']['n']==len(r) and m['seen']['n']+m['novel']['n']==len(r)
    e=p['edge'];assert len(e['rows'])==e['test_n'] and all(2021<=x['year']<=2025 and -1<=x['actual']<=1 for x in e['rows'])
    assert len(p['panel']['specifications'])==4
    return True

def compile_report():
    import numpy as np
    votes=read_votes(VOTE_PATH);trade=read_trade(TRADE_PATH);headlines=read_gzip(HEADLINES)
    blocks=make_features(votes,trade,headlines)
    print('Feature construction complete',sum(len(b['rows']) for b in blocks),flush=True)
    b=run_ballot_forecast(blocks)
    print('Ballot models and null complete',flush=True)
    e=edge_forecast(votes);ps=panel_screen(read_regimes())
    p={'schema':SCHEMA,'source_hashes':{'votes':sha(VOTE_PATH),'trade':sha(TRADE_PATH),'headlines':sha(HEADLINES),'regimes':sha(REGIMES)},
       'holdout':[2021,2025],'labels':list(LABELS),'source':votes['source']['record'],'country_names':votes['country_names'],
       'ballot':b,'edge':e,'panel':ps}
    verify(p);return p

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--pack-headlines');parser.add_argument('--verify',action='store_true');parser.add_argument('--recompute',action='store_true');a=parser.parse_args()
    if a.pack_headlines:
        p=pack_headlines(a.pack_headlines);write_gzip(p,HEADLINES);print('Frozen English title rows',len(p['rows']));return
    if a.verify:
        verify(read_gzip(OUTPUT));print('Forecast snapshot verified against source lineage');return
    p=compile_report()
    if a.recompute:
        # Different compatible BLAS / sklearn patch versions may produce tiny numeric
        # changes; verify major metrics and all heldout IDs, not byte identical probabilities.
        old=read_gzip(OUTPUT);verify(old)
        assert [x['id'] for x in old['ballot']['ballots']]==[x['id'] for x in p['ballot']['ballots']]
        for k,r in p['ballot']['test']['models'].items():
            assert abs(r['overall']['log_loss']-old['ballot']['test']['models'][k]['overall']['log_loss'])<.002,k
        for k,r in p['edge']['models'].items():
            assert abs(r['overall']['rmse']-old['edge']['models'][k]['overall']['rmse'])<.002,k
        print('Recomputed holdout scores match within 0.002');return
    write_gzip(p,OUTPUT)
    for k,x in p['ballot']['test']['models'].items():print(k,x['overall'],flush=True)
    print('NULL',p['ballot']['test']['graph_null'],flush=True)
    print('BOOST NULL',p['ballot']['test']['boost_graph_null'],flush=True)
    for k,x in p['edge']['models'].items():print('edge',k,x['overall'],flush=True)
    for k,x in p['panel']['specifications'].items():print('panel',k,x['main'],flush=True)
if __name__=='__main__':main()
