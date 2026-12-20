"""Theory-linked measurements and counterfactual diagnostics. No causal estimates."""
from __future__ import annotations
import argparse, gzip, json, math
from pathlib import Path
from geopolitical_regimes import ROOT, YEARS, VOTE_PATH, TRADE_PATH, sha, normalize, matched_titles
from un_vote_research import read as read_votes
from trade_network import read as read_trade

OUTPUT=ROOT/'data/political_economy.json.gz'
MACRO=ROOT/'data/macro_panel.json.gz'
SCHEMA='apw-political-economy-v1'
OUTCOME='NY.GDP.PCAP.PP.KD'
PYRS=list(range(2000,2026))
FLOW={'M':'imports','X':'exports'}

def rounded(x):return round(float(x),9)
def sums(xs):return sum(xs)
def decompose(s0,s1,d0,d1):
    """Exact midpoint (two-order Shapley) decomposition of s·d."""
    mix=[(b-a)*(q+p)/2 for a,b,p,q in zip(s0,s1,d0,d1)]
    behavior=[(q-p)*(a+b)/2 for a,b,p,q in zip(s0,s1,d0,d1)]
    return mix,behavior

def compile_exposure(votes,trade):
    codes=votes['country_codes'];arm=codes.index('ARM')
    blocks=[[r for r in votes['ballots'] if int(r[0][:4])==y] for y in YEARS]
    titles=matched_titles(blocks)
    ballot=[{normalize(r[3]):r[5] for r in b if normalize(r[3]) in titles} for b in blocks]
    table=[{(r[1],r[3]):r[4] for r in trade['years'][str(y)]['rows']} for y in YEARS]
    common={}
    for i,c in enumerate(codes):
        if c=='ARM':continue
        support=[t for t in titles if all(b[t][arm] in 'YNA' and b[t][i] in 'YNA' for b in ballot)]
        if len(support)<15:continue
        common[c]={'n':len(support),'titles':[titles.index(t) for t in support],
                   'distance':[rounded(sum(b[t][arm]!=b[t][i] for t in support)/len(support)) for b in ballot]}
    out={}
    for f in FLOW:
        cohort=sorted(c for c in common if all((c,f) in d for d in table))
        shares=[[d[c,f]/d['W00',f] for c in cohort] for d in table]
        dist=[[common[c]['distance'][j] for c in cohort] for j in range(len(YEARS))]
        annual=[];changes=[]
        for j,y in enumerate(YEARS):
            d=table[j];total=d['W00',f]
            reported={c:d[c,f]/total for c in codes if c!='ARM' and (c,f) in d}
            observed=sum(reported.values());assert observed<=1+1e-8
            observed=min(observed,1)
            residual=max(0,1-observed)
            hhi=sum(w*w for w in reported.values())
            covered=sum(shares[j]);low=sum(s*p for s,p in zip(shares[j],dist[j]))
            annual.append({'year':y,'world_usd':rounded(total),'reported_share':rounded(observed),
                           'hhi_low':rounded(hhi),'hhi_high':rounded(hhi+residual**2),
                           'covered':rounded(covered),'low':rounded(low),'high':rounded(low+1-covered),
                           'conditional':rounded(low/covered),
                           'top':[[c,rounded(w),rounded(d[c,f])] for c,w in sorted(reported.items(),key=lambda kv:(-kv[1],kv[0]))[:12]],
                           'partners':[[c,rounded(reported[c]),rounded(d[c,f])] for c in sorted(reported)],
                           'unweighted_distance':rounded(sum(dist[j])/len(cohort))})
            if j:
                # Shares normalized within identical fixed partner cohort on the two dates.
                prev=[s/sum(shares[j-1]) for s in shares[j-1]];cur=[s/covered for s in shares[j]]
                mix,behavior=decompose(prev,cur,dist[j-1],dist[j])
                changes.append({'from':YEARS[j-1],'to':y,'mix':rounded(sum(mix)),'behavior':rounded(sum(behavior)),
                                'delta':rounded(sum(mix)+sum(behavior)),
                                'contributions':[[c,rounded(m),rounded(b)] for c,m,b in zip(cohort,mix,behavior)]})
        out[FLOW[f]]={'cohort':cohort,'annual':annual,'changes':changes,'shares':[[rounded(x) for x in s] for s in shares],
                      'distance':dist}
    return {'titles':titles,'pair_support':common,'country_names':votes['country_names'],'flows':out,
            'vote_source':votes['source']['record'],'trade_source':trade['source'],'trade_years':{str(y):trade['years'][str(y)]['source'] for y in YEARS}}

def synthetic_fit(Y,X):
    """Convex nonnegative donor weights summing to one; no intercept."""
    import numpy as np
    from scipy.optimize import minimize
    n=X.shape[1]; initial=np.full(n,1/n)
    def loss(w):
        err=X@w-Y
        # tiny deterministic L2 tie-break; not chosen on post-treatment outcomes
        return float(np.mean(err**2)+1e-8*np.dot(w,w))
    def grad(w):return 2*X.T@(X@w-Y)/len(Y)+2e-8*w
    fit=minimize(loss,initial,jac=grad,bounds=[(0,1)]*n,
                 constraints=[{'type':'eq','fun':lambda w:w.sum()-1,'jac':lambda w:np.ones(n)}],
                 method='SLSQP',options={'ftol':1e-12,'maxiter':2000})
    assert fit.success,(fit.message)
    w=np.maximum(fit.x,0);return w/w.sum()
def rmse(a,b):
    import numpy as np
    return rounded(np.sqrt(np.mean((a-b)**2)))
def synth_spec(Y,donors,tgt):
    import numpy as np
    tar=Y[tgt];X=np.column_stack([Y[c] for c in donors])
    # Normalize log PPP GDP per capita to 2000=0. Fit through 2014, validate 2015–17.
    ntrain=15;npre=18
    w0=synthetic_fit(tar[:ntrain],X[:ntrain]);validation=X@w0
    w=synthetic_fit(tar[:npre],X[:npre]);pred=X@w
    eq=X.mean(axis=1)
    # Validate weights without treating the validation period as post-event.
    # Final weights refit on all prespecified pre-event years, then locked.
    mask=np.array(PYRS)>=2019
    return {'weights':[[c,rounded(v)] for c,v in zip(donors,w)],'validation_weights':[[c,rounded(v)] for c,v in zip(donors,w0)],
            'training_rmse':rmse(tar[:ntrain],validation[:ntrain]),
            'validation_rmse':rmse(tar[ntrain:npre],validation[ntrain:npre]),
            'validation_equal_rmse':rmse(tar[ntrain:npre],eq[ntrain:npre]),
            'pre_rmse':rmse(tar[:npre],pred[:npre]),'post_rmse':rmse(tar[mask],pred[mask]),
            'gap':list(map(rounded,tar-pred)), 'actual':list(map(rounded,tar)), 'synthetic':list(map(rounded,pred)),
            'equal':list(map(rounded,eq)), 'validation_path':list(map(rounded,validation)),
            'gap_2025_pct':rounded(100*np.expm1(tar[-1]-pred[-1])),
            'ratio':rounded(rmse(tar[mask],pred[mask])/max(rmse(tar[:npre],pred[:npre]),1e-10))}
def compile_counterfactual(macro):
    import numpy as np
    available=[c for c in macro['countries'] if c!='WLD' and all(str(y) in macro['data'][c][OUTCOME] for y in PYRS)]
    Y={c:np.log(np.array([macro['data'][c][OUTCOME][str(y)] for y in PYRS])/macro['data'][c][OUTCOME]['2000']) for c in available}
    donors=[c for c in available if c!='ARM']
    # Sensitivity: exclude countries especially exposed to regional conflict/sanctions,
    # and direct neighbors. Not guaranteed untreated; not selected by results.
    restricted=[c for c in donors if c not in ('AZE','GEO','RUS','UKR','BLR')]
    specs={k:synth_spec(Y,ds,'ARM') for k,ds in [('all',donors),('restricted',restricted)]}
    placebos=[]
    for c in available:
        s=synth_spec(Y,[x for x in available if x!=c],c)
        placebos.append({'code':c,'ratio':s['ratio'],'pre_rmse':s['pre_rmse'],'post_rmse':s['post_rmse'],'gap_2025_pct':s['gap_2025_pct']})
    leaveout=[]
    for c in donors:
        s=synth_spec(Y,[x for x in donors if x!=c],'ARM')
        leaveout.append({'excluded':c,'pre_rmse':s['pre_rmse'],'gap_2025_pct':s['gap_2025_pct']})
    return {'years':PYRS,'outcome':OUTCOME,'base':2000,'event':2018,'pre_end':2017,'validation':[2015,2017],
            'source':'https://data.worldbank.org/indicator/'+OUTCOME,'specs':specs,'placebos':placebos,'leaveout':leaveout}

def read(path=OUTPUT):return json.loads(gzip.decompress(Path(path).read_bytes()))
def hashes():return {'votes':sha(VOTE_PATH),'trade':sha(TRADE_PATH),'macro':sha(MACRO)}
def verify(report):
    assert report['schema']==SCHEMA and report['source_hashes']==hashes()
    e=report['exposure']
    for mode,f in e['flows'].items():
        assert [x['year'] for x in f['annual']]==YEARS and len(f['changes'])==len(YEARS)-1
        for j,x in enumerate(f['annual']):
            assert 0<=x['low']<=x['high']<=1 and 0<=x['hhi_low']<=x['hhi_high']<=1
            assert 0<x['covered']<=x['reported_share']+1e-8<=1+1e-8
            assert abs(sum(f['shares'][j])-x['covered'])<1e-7
            assert abs(x['low']/x['covered']-x['conditional'])<1e-7
            assert abs(x['high']-(x['low']+1-x['covered']))<1e-7
        for j,x in enumerate(f['changes']):
            assert abs(x['mix']+x['behavior']-x['delta'])<1e-7
            assert abs(f['annual'][j+1]['conditional']-f['annual'][j]['conditional']-x['delta'])<1e-7
            assert abs(sum(r[1] for r in x['contributions'])-x['mix'])<1e-7
            assert abs(sum(r[2] for r in x['contributions'])-x['behavior'])<1e-7
        assert all(e['pair_support'][c]['n']>=15 for c in f['cohort'])
    s=report['counterfactual']
    assert s['years']==PYRS and s['event']==2018
    for v in s['specs'].values():
        assert abs(sum(w for c,w in v['weights'])-1)<1e-7 and all(w>=0 and c!='ARM' for c,w in v['weights'])
        assert len(v['gap'])==len(PYRS) and all(abs(a-b-g)<1e-7 for a,b,g in zip(v['actual'],v['synthetic'],v['gap']))
    return True
def compile_report():
    macro=json.loads(gzip.decompress(MACRO.read_bytes()))
    report={'schema':SCHEMA,'source_hashes':hashes(),'exposure':compile_exposure(read_votes(VOTE_PATH),read_trade(TRADE_PATH)),
            'counterfactual':compile_counterfactual(macro)}
    verify(report);return report
def main():
    a=argparse.ArgumentParser();a.add_argument('--verify',action='store_true');args=a.parse_args()
    if args.verify:verify(read());print('Political economy snapshot verified');return
    p=compile_report();OUTPUT.write_bytes(gzip.compress(json.dumps(p,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode(),mtime=0))
    for mode,f in p['exposure']['flows'].items():
        print(mode,len(f['cohort']))
        for x in f['annual']:
            if x['year']>=2020:print(x['year'], {k:x[k] for k in ('hhi_low','hhi_high','covered','low','high','conditional')},x['top'][0])
        print('2024/25 changes',[(x['to'],x['mix'],x['behavior']) for x in f['changes'][-2:]])
    for k,v in p['counterfactual']['specs'].items():print(k,{x:v[x] for x in ['weights','training_rmse','validation_rmse','validation_equal_rmse','pre_rmse','gap_2025_pct','ratio']})
    print('placebos',p['counterfactual']['placebos'])
    print('leaveout range',min(x['gap_2025_pct'] for x in p['counterfactual']['leaveout']),max(x['gap_2025_pct'] for x in p['counterfactual']['leaveout']))
if __name__=='__main__':main()
