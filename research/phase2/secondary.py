"""Descriptive, predictive and conditional modeling exercises; no causal claims."""
import gzip,json,argparse,hashlib,collections
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linprog
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
BASKETS={'industry':['84','85','87'],'essentials':['1001','2711','31','3004']}
def load(data,name):return json.load(gzip.open(data/(name+'.json.gz'),'rt'))
def lanes(d,p,y):
    o=d['detail'][p]['years'][str(y)]['M']
    return {r[0]:r[2] for r in o['rows'] if r[2]>0}
def peaks(d,p,y):
    h={}
    for t in d['detail_years']:
        if t>y:continue
        for c,v in lanes(d,p,t).items():h[c]=max(h.get(c,0),v)
    return h
def quantile_weighted(x,w,q):
    ix=np.argsort(x);x=np.array(x)[ix];w=np.array(w)[ix]
    return float(x[np.searchsorted(np.cumsum(w),q*sum(w))])
def forecast(d):
    rows=[];ratios=[]
    for p in d['detail']:
        for y in range(2021,2025):
            a=lanes(d,p,y);b=lanes(d,p,y+1);h=peaks(d,p,y)
            if not a or not b:continue
            A=sum(a.values()); B=sum(b.values()); aa=max(a.values())/A; bb=max(b.values())/B
            rows.append(dict(product=p,year=y,target=bb,persistence=aa,hhi=sum((v/A)**2 for v in a.values()),
                logsize=np.log(A),mean_past=np.mean([max(lanes(d,p,t).values())/sum(lanes(d,p,t).values()) for t in range(2021,y+1)])))
            for partner,v in b.items():
                ratios.append(dict(product=p,year=y,partner=partner,amount=v,ratio=v/h[partner] if partner in h else np.inf))
    r=pd.DataFrame(rows); rr=pd.DataFrame(ratios); result=[]
    for y in [2023,2024]:
        train=r[r.year<y];test=r[r.year==y].copy()
        X=train[['persistence','hhi','logsize']].to_numpy(); mu=X.mean(0);sd=X.std(0);sd[sd==0]=1
        Z=(X-mu)/sd; z=(test[['persistence','hhi','logsize']].to_numpy()-mu)/sd
        yy=train.target.to_numpy(); # fixed ridge penalty, no tuning on held-out data
        beta=np.linalg.solve(Z.T@Z+np.eye(Z.shape[1])*10,Z.T@(yy-yy.mean()))
        test['ridge']=np.clip(yy.mean()+z@beta,0,1)
        for k in ['persistence','mean_past','ridge']:
            err=test[k]-test.target
            result.append(dict(train_end=y-1,test_year=y+1,method=k,n=len(test),mae=float(abs(err).mean()),rmse=float(np.sqrt((err**2).mean()))))
        r.loc[test.index,'ridge']=test.ridge
    env=[]
    for y in [2023,2024]:
        past=rr[(rr.year<y)&np.isfinite(rr.ratio)&rr['product'].str.len().eq(2)]
        multiplier=quantile_weighted(past.ratio,past.amount,.90)
        test=rr[(rr.year==y)&rr['product'].str.len().eq(2)];tot=test.amount.sum()
        for m in [1,3,multiplier]:
            # Share of realized value on lanes whose historic USD peak * m met realized values
            # 'covered amount' lower bound: min(actual, prior capacity); never-seen lanes zero.
            fraction=float(np.sum(test.amount*np.minimum(1,m/test.ratio))/tot)
            env.append(dict(test_year=y+1,multiplier=float(m),method='calibrated prior 90% weighted' if m==multiplier else f'{m}x',value_coverage=fraction,
                            unseen_value_share=float(test.loc[~np.isfinite(test.ratio),'amount'].sum()/tot),n_lanes=len(test)))
    return result,env,r
def solve(d,basket,B=.1,m=3,relax_product=None,relax=.0):
    rows=[]
    for p in BASKETS[basket]:
        a=lanes(d,p,2024);T=sum(a.values())
        for partner,v in sorted(peaks(d,p,2024).items()):
            base=a.get(partner,0)/T; cap=min(1,m*v/T)
            if p==relax_product and partner!='RUS':cap=min(1,cap+relax)
            rows.append((p,partner,base,cap,T))
    n=len(rows);obj=np.zeros(2*n+1);obj[n]=1
    eq=[];rhs=[];aub=[]
    for p in BASKETS[basket]:
        a=np.zeros(2*n+1);a[:n]=[r[0]==p for r in rows];eq.append(a)
    for i,r in enumerate(rows):
        a=np.zeros(2*n+1);a[i]=1;a[n]=-1;aub.append(a);rhs.append(0)
        a=np.zeros(2*n+1);a[i]=1;a[n+1+i]=-1;aub.append(a);rhs.append(r[2])
    T=sum({r[0]:r[4] for r in rows}.values());a=np.zeros(2*n+1);a[n+1:]=[r[4]/T for r in rows];aub.append(a);rhs.append(B)
    fit=linprog(obj,A_ub=aub,b_ub=rhs,A_eq=eq,b_eq=np.ones(len(eq)),bounds=[(0,r[3]) for r in rows]+[(0,1)]+[(0,1)]*n,method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    assert fit.success
    return {'cap':float(fit.fun),'gap':float(max(0,1.25*fit.fun-.25)),'budget_dual_cap':float(fit.ineqlin.marginals[-1]),
            'active_caps':int(np.sum(np.abs(fit.upper.residual[:n])<1e-8))}
def optimization(d):
    out=[]
    for b in BASKETS:
        s=solve(d,b)
        for label,x in [('baseline',s),('budget +1 pp',solve(d,b,.11))]+[(p+' alternatives +1 pp per historical lane',solve(d,b,relax_product=p,relax=.01)) for p in BASKETS[b]]:
            out.append(dict(basket=b,scenario=label,**x,improvement_pp=100*(s['gap']-x['gap'])))
    return out
def voting(v,pe):
    ids={c:i for i,c in enumerate(v['country_codes'])}; countries=['ARM','AZE','BLR','EST','GEO','KAZ','KGZ','LVA','LTU','MDA','TJK','TKM','UKR','UZB','ALB','SRB','MNE']
    titles=set(pe['exposure']['titles']); rec=[]
    import re
    def norm(s):return re.sub(r'\s+',' ',s.strip().lower())
    for c in countries:
        for period,(a,b) in [('pre',(2008,2017)),('post',(2022,2025))]:
            for cohort in ['all','same recurring agenda','exclude ES-11']:
                triples=[]
                for date,symbol,_,title,__,votes,___ in v['ballots']:
                    if not a<=int(date[:4])<=b:continue
                    if cohort=='same recurring agenda' and norm(title) not in titles:continue
                    if cohort=='exclude ES-11' and symbol.startswith('A/RES/ES-11/'):continue
                    triples.append([votes[ids[x]] for x in [c,'RUS','FRA']])
                valid=[(x,r,f) for x,r,f in triples if all(t in 'YNA' for t in (x,r,f))]
                if valid:rec.append(dict(country=c,period=period,cohort=cohort,eligible=len(triples),matched=len(valid),
                    gap=float(np.mean([int(x==r)-int(x==f) for x,r,f in valid])),
                    abstain=float(np.mean([x=='A' for x,r,f in valid])),absence_or_missing=float(np.mean([x not in 'YNA' for x,r,f in triples]))))
    return rec
def events(data):
    src=json.load(open(data/'research_events.json')); out=[]
    map_stage={'statement':'political_statement','government_position':'government_decision_or_position','adoption':'legislative_adoption',
        'entry_into_force':'entry_into_force','signature':'international_agreement_signature','publication':'legal_publication',
        'operational_launch':'administrative_implementation','precursor_decision':'government_decision_or_position',
        'decision':'government_decision_or_position','second_decision':'government_decision_or_position',
        'political_launch':'policy_proposal_or_commitment','political_declaration':'political_statement',
        'agenda_adoption':'policy_agreement','action_plan':'policy_proposal_or_commitment'}
    for r in src:
        out.append(dict(event_id=r['event_id'],case_id=r.get('case_id'),event_date=r['event_date'],source_publication_date=r.get('source_publication_date'),
                        source=r['source'],publisher=r.get('publisher'),source_evidence=r.get('evidence_type'),
                        ontology=map_stage.get(r['stage'],'requires_manual_review'),original_stage=r['stage'],title=r['title'],
                        legal_authority=None,affected_institution=None,partner=None,policy_domain=None,
                        verification='imported documentary pilot; independent review pending',uncertainty='stage mapping, not independent legal validation'))
    return out
def wdi_analysis(path):
    d=pd.read_csv(path); fields=d.columns[2:]
    coverage=[dict(code=k,observed=int(d[k].notna().sum()),possible=len(d),countries=int(d.loc[d[k].notna(),'country'].nunique())) for k in fields]
    sel=['NY.GDP.MKTP.KD.ZG','FP.CPI.TOTL.ZG','NE.TRD.GNFS.ZS','BX.TRF.PWKR.DT.GD.ZS','DT.DOD.DECT.GN.ZS','FD.AST.PRVT.GD.ZS','FB.BNK.CAPA.ZS','FB.AST.NPER.ZS']
    # Pairwise country-year association, not inference. Keep coverage matrix.
    x=d[sel];corr=x.corr();count=x.notna().astype(int).T@x.notna().astype(int)
    arm=d[(d.country=='ARM')&d.year.isin([2008,2009,2019,2020,2021,2022,2023,2024,2025])][['year',*sel]]
    return coverage,corr,count,arm
def write_csv(out,name,rows):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False)
def main(data,out,wdi):
    out.mkdir(exist_ok=True,parents=True);d=load(data,'sector_trade');v=load(data,'un_votes');pe=load(data,'political_economy')
    f,e,raw=forecast(d);s=optimization(d);votes=voting(v,pe);ev=events(data);cov,corr,count,arm=wdi_analysis(wdi)
    for n,r in [('forecast_errors',f),('envelope_holdout',e),('shadow_scenarios',s),('voting_comparison',votes),('event_ontology_pilot',ev),('wdi_coverage',cov)]:write_csv(out,n,r)
    raw.to_csv(out/'forecast_cells.csv',index=False);corr.to_csv(out/'wdi_correlation.csv');count.to_csv(out/'wdi_correlation_pair_n.csv');arm.to_csv(out/'arm_finance.csv',index=False)
    print('Forecast',f,'\nEnvelope',e,'\nShadow',s)
    print('ARM votes',[r for r in votes if r['country']=='ARM']);print('Event mapping',collections.Counter(r['ontology'] for r in ev))
    print('WDI observed',sum(r['observed'] for r in cov),'of',sum(r['possible'] for r in cov))
    plt.rcParams.update({'font.family':'serif','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(figsize=(7,3.8));t=pd.DataFrame(f)
    for lab,g in t.groupby('method'):ax.plot(g.test_year,g.mae*100,'-o',label=lab)
    ax.set(xticks=[2024,2025],xlabel='Held-out year',ylabel='Mean absolute error (percentage points)',title='One-year forecast of largest named supplier share');ax.legend(frameon=False);ax.grid(alpha=.2);fig.tight_layout();fig.savefig(out/'forecast.pdf');plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4.2));t=pd.DataFrame(votes);p=t[t.cohort=='same recurring agenda'].pivot(index='country',columns='period',values='gap').dropna().sort_values('post')
    for i,(c,r) in enumerate(p.iterrows()):ax.plot([100*r.pre,100*r.post],[i,i],color='#999999',lw=.8);ax.scatter(100*r.pre,i,color='#b86b32',s=18);ax.scatter(100*r.post,i,color='#154360',s=20)
    ax.set(yticks=range(len(p)),yticklabels=p.index,xlabel='Agreement with Russia minus France (percentage points)',title='Matched recurring UN ballot titles, 2008–17 to 2022–25');ax.axvline(0,color='grey',lw=.5);ax.scatter([],[],color='#b86b32',label='2008–17');ax.scatter([],[],color='#154360',label='2022–25');ax.legend(frameon=False);fig.tight_layout();fig.savefig(out/'voting.pdf');plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4));c=pd.DataFrame(cov).sort_values('observed');ax.barh(c.code,c.observed/c.possible,color='#154360');ax.set(xlim=(0,1),xlabel='Fraction of 442 country-years observed',title='Availability: new World Bank comparative panel');ax.tick_params(axis='y',labelsize=6);fig.tight_layout();fig.savefig(out/'wdi_coverage.pdf');plt.close(fig)
    summary={'forecast':f,'envelope':e,'optimization':s,'arm_votes':[r for r in votes if r['country']=='ARM'],
        'event_ontology_counts':dict(collections.Counter(r['ontology'] for r in ev)),'coverage':cov,
        'data_sha256':{n:hashlib.sha256((data/n).read_bytes()).hexdigest() for n in ['sector_trade.json.gz','un_votes.json.gz','political_economy.json.gz','research_events.json']}}
    (out/'secondary_results.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('data'));p.add_argument('--out',type=Path,required=True);p.add_argument('--wdi',type=Path,required=True);a=p.parse_args();main(a.data,a.out,a.wdi)
