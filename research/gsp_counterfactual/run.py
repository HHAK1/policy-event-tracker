from pathlib import Path
import pandas as pd,numpy as np,json,hashlib
from scipy.stats import t,f
P=Path(__file__).parent;R=P.parent;Y=[2017,2018,2019,2020,2021,2023];EU=set([40,56,100,191,196,203,208,233,246,250,276,300,348,372,380,428,440,442,470,528,616,620,642,703,705,724,752])
EX={51,268,398,417,498,688,807,643,112}
def prepare():
    tariff=pd.read_csv(R/'tariff_inputs/gsp_harmonized_baseline.csv',dtype={'ProductCode':str})
    corr=pd.read_excel(R/'domestic_acquisition/UN_HS2017_HS1992.xlsx',sheet_name=1,header=1,dtype=str).iloc[:,:2];corr.columns=['hs17','hs92']
    corr=corr[corr.hs17.str.fullmatch(r'\d{6}',na=False)&corr.hs92.str.fullmatch(r'\d{6}',na=False)].drop_duplicates()
    strict=corr[corr.groupby('hs17').hs92.transform('size').eq(1)&corr.groupby('hs92').hs17.transform('size').eq(1)]
    m=tariff.merge(strict,left_on='ProductCode',right_on='hs17',validate='one_to_one')
    assert m.mapping_verified.all() and m.harmonization_status.eq('retained').all()
    m['treated']=m.status.eq('treated').astype(int);m['chapter']=m.hs17.str[:2];m['excluded']=m.chapter.isin(['26','27','71','74'])|m.hs17.isin(['760711','760719','760720'])
    assert m.hs92.is_unique
    files=[R/'tariff_inputs/gsp_harmonized_baseline.csv',R/'domestic_acquisition/UN_HS2017_HS1992.xlsx']
    data=[]
    for y in Y:
        path=R/f'demand_inputs/exports_{y}.csv.gz';files.append(path);q=pd.read_csv(path,dtype={'hs1992':str})
        assert q.year.eq(y).all() and not q.duplicated(['exporter','hs1992','destination']).any()
        q=q[q.exporter.isin([51,417,398,268])&q.hs1992.isin(m.hs92)&~q.destination.isin(EX)].copy();q['group']=np.where(q.destination.isin(EU),'EU','Other')
        v=q.groupby(['exporter','hs1992','group']).value_thousand_usd.sum()
        i=pd.MultiIndex.from_product([[51,417,398,268],m.hs92,['EU','Other']],names=v.index.names)
        data.append(v.reindex(i,fill_value=0).rename('v').reset_index().assign(year=y))
    raw=pd.concat(data).merge(m[['hs92','hs17','treated','margin_pp','chapter','excluded']],left_on='hs1992',right_on='hs92',validate='many_to_one').drop(columns='hs1992')
    m[['hs92','hs17','treated','margin_pp','chapter','excluded']].to_csv(P/'mapping.csv',index=False)
    raw.loc[raw.v>0,['exporter','hs92','group','year','v']].to_csv(P/'input.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    (P/'source_hashes.json').write_text(json.dumps({str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))
    print('strict matched',len(m))
def fit(w,outcome,sample,peer,exposure,scope):
    w=w[w.groupby('chapter').treated.transform('nunique')==2].copy()
    N=len(w);G=w.chapter.nunique()
    if N<20 or G<5:return [],dict(peer=peer,sample=sample,scope=scope,exposure=exposure,outcome=outcome,n=N,clusters=G,reported=False)
    z=w[exposure].astype(float);z=(z-z.groupby(w.chapter).transform('mean')).to_numpy();den=z@z
    groups,ix=np.unique(w.chapter,return_inverse=True);k=G+1;adj=G/(G-1)*(N-1)/(N-k);cv=t.ppf(.975,G-1);res=[];scores=[];bs=[]
    for y in [2017,2018,2020,2021,2023]:
        delta=w[y]-w[2019];r=(delta-delta.groupby(w.chapter).transform('mean')).to_numpy();b=z@r/den;e=r-z*b;sc=np.bincount(ix,weights=z*e);se=np.sqrt(adj*(sc@sc))/den
        res.append(dict(peer=peer,sample=sample,scope=scope,exposure=exposure,outcome=outcome,year=y,n=N,clusters=G,treated=int(w.treated.sum()),beta=float(b),lo=float(b-cv*se),hi=float(b+cv*se),p=float(2*t.sf(abs(b/se),G-1)) if se else None))
        if y in [2017,2018]:scores.append(sc);bs.append(b)
    S=np.array(scores);V=adj*S@S.T/den**2;b=np.array(bs);rank=np.linalg.matrix_rank(V)
    return res,dict(peer=peer,sample=sample,scope=scope,exposure=exposure,outcome=outcome,n=N,clusters=G,reported=True,pre_p=float(f.sf(b@np.linalg.pinv(V)@b/rank,rank,G-1)) if rank else None)
def main():
    if not (P/'input.csv.gz').exists():prepare()
    m=pd.read_csv(P/'mapping.csv',dtype={'hs92':str,'hs17':str,'chapter':str}).set_index('hs92')
    raw=pd.read_csv(P/'input.csv.gz',dtype={'hs92':str});keys=['hs92','exporter','group','year'];assert not raw.duplicated(keys).any()
    idx=pd.MultiIndex.from_product([m.index,[51,417,398,268],['EU','Other'],Y],names=keys)
    d=raw.set_index(keys).v.reindex(idx,fill_value=0).rename('v').reset_index()
    base=d[d.year<=2019].groupby(['hs92','exporter','group']).v.sum().unstack(['exporter','group'])
    log=d.pivot(index=['hs92','exporter','year'],columns='group',values='v');log['contrast']=np.log1p(log.EU)-np.log1p(log.Other)
    c=log.contrast.unstack(['exporter','year']);est=[];audits=[];coverage=[]
    for peer in [417,398,268]:
        for sample in ['narrow','broad']:
            good=((base[51]>=10).all(axis=1)&(base[peer]>=10).all(axis=1)) if sample=='narrow' else ((base[51].sum(axis=1)>=10)&(base[peer].sum(axis=1)>=10))
            for scope in ['all','exclude_commodities']:
                ok=good & (~m.excluded if scope!='all' else True)
                coverage.append(dict(peer=peer,sample=sample,scope=scope,eligible=int(ok.sum())))
                for outcome in ['peer_adjusted','armenia_only']:
                    r=(c[51]-c[peer]) if outcome=='peer_adjusted' else c[51]
                    w=m.join(r).loc[ok]
                    for exposure in ['treated','margin_pp']:
                        e,a=fit(w,outcome,sample,peer,exposure,scope);est+=e;audits.append(a)
    out=dict(coverage=coverage,audits=audits,estimates=est,strict_products=len(m),input_sha256=hashlib.sha256((P/'input.csv.gz').read_bytes()).hexdigest(),mapping_sha256=hashlib.sha256((P/'mapping.csv').read_bytes()).hexdigest())
    (P/'gsp-peer-data.json').write_text(json.dumps(out,allow_nan=False,indent=2));pd.DataFrame(est).to_csv(P/'gsp-peer-estimates.csv',index=False)
    print(pd.DataFrame(coverage).to_string(index=False));print(pd.DataFrame(est).query("year==2023 and exposure=='treated' and outcome=='peer_adjusted'").to_string(index=False));print(pd.DataFrame(audits).query("exposure=='treated' and outcome=='peer_adjusted'").to_string(index=False))
if __name__=='__main__':main()
