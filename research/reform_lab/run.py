import argparse,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t,f
P=Path(__file__).parent
def fit(w,outcome,sample,exposure):
    # one observation per product, baseline difference; within HS2; CR1
    w=w.copy();g=w.groupby('chapter').status.transform('nunique');w=w[g==2].copy()
    if exposure=='treated':z=(w.status=='treated').astype(float)
    else:z=w.margin_pp.astype(float)
    z=(z-z.groupby(w.chapter).transform('mean')).to_numpy();den=z@z
    groups,ix=np.unique(w.chapter,return_inverse=True);G=len(groups);N=len(w);k=G+1
    assert den>0 and G>2 and N>k,(outcome,sample,exposure,N,G,den)
    adj=G/(G-1)*(N-1)/(N-k);cv=t.ppf(.975,G-1);res=[];scores=[];bs=[]
    for y in [2017,2018,2020,2021,2022,2023,2024]:
        delta=w[y]-w[2019];r=(delta-delta.groupby(w.chapter).transform('mean')).to_numpy();b=z@r/den;e=r-z*b;sc=np.bincount(ix,weights=z*e);se=np.sqrt(adj*(sc@sc))/den
        res.append(dict(sample=sample,outcome=outcome,exposure=exposure,year=y,n=N,treated=int((w.status=='treated').sum()),controls=int((w.status!='treated').sum()),clusters=G,beta=float(b),se=float(se),lo=float(b-cv*se),hi=float(b+cv*se),p=float(2*t.sf(abs(b/se),G-1)) if se else None))
        if y in (2017,2018):scores.append(sc);bs.append(b)
    S=np.array(scores);V=adj*S@S.T/den**2;b=np.array(bs);rank=np.linalg.matrix_rank(V)
    p=float(f.sf(b@np.linalg.pinv(V)@b/rank,rank,G-1)) if rank else None
    return res,dict(sample=sample,outcome=outcome,exposure=exposure,n=N,clusters=G,p=p)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=P.parent);parser.add_argument('--out',type=Path,default=P/'output');args=parser.parse_args();R=args.root;O=args.out;O.mkdir(parents=True,exist_ok=True)
    tariff=R/'tariff_inputs/gsp_harmonized_baseline.csv';m=pd.read_csv(tariff,dtype={'ProductCode':str}).rename(columns={'ProductCode':'hs'});assert m.hs.is_unique and m.mapping_verified.all() and m.harmonization_status.eq('retained').all()
    assert m[m.status=='zero_mfn_control'][['mfn','mfn_2022','margin_pp']].eq(0).all().all() and m[m.status=='treated'].margin_pp.gt(0).all()
    country=pd.read_csv(R/'entry_graph/raw/country_codes_V202601.csv');EU=set(country[country.country_iso2.isin('AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE'.split())].country_code);EU-={58,280};EA=set(country[country.country_iso2.isin(['RU','BY','KZ','KG'])].country_code);assert len(EU)==27 and len(EA)==4
    parts=[];country_path=R/'entry_graph/raw/country_codes_V202601.csv';hashes={str(tariff.relative_to(R)):hashlib.sha256(tariff.read_bytes()).hexdigest(),str(country_path.relative_to(R)):hashlib.sha256(country_path.read_bytes()).hexdigest()}
    for y in range(2017,2025):
        path=R/f'entry_graph/raw/BACI_HS17_Y{y}_V202601_ARM.csv.gz';x=pd.read_csv(path,dtype={'k':str});assert x.i.eq(51).all() and x.t.eq(y).all() and not x.duplicated(['k','j']).any();assert x.v.ge(0).all()
        hashes[str(path.relative_to(R))]=hashlib.sha256(path.read_bytes()).hexdigest()
        x=x[x.k.isin(m.hs)&~x.j.isin(EA)].rename(columns={'k':'hs','j':'dest','t':'year'})
        x['group']=np.where(x.dest.isin(EU),'EU','Other');x['badq']=(x.v>0)&(~x.q.gt(0));parts.append(x[['hs','dest','year','group','v','q','badq']])
    d=pd.concat(parts,ignore_index=True);base=d[d.year<=2019].groupby(['hs','group']).v.sum().unstack(fill_value=0);eligible=base[(base.EU>=10)&(base.Other>=10)].index; broad=base[base.sum(axis=1)>=10].index; all_m=m[m.hs.isin(broad)].copy();all_m['chapter']=all_m.hs.str[:2];all_d=d[d.hs.isin(broad)].copy()
    m=m[m.hs.isin(eligible)].copy();m['chapter']=m.hs.str[:2];d=d[d.hs.isin(eligible)]
    keys=pd.MultiIndex.from_product([m.hs,range(2017,2025),['EU','Other']],names=['hs','year','group'])
    q=d.groupby(['hs','year','group']).agg(value=('v','sum'),qty=('q','sum'),bad=('badq','sum')).reindex(keys,fill_value=0).reset_index()
    def contrast(col,fun):
        w=q.pivot(index=['hs','year'],columns='group',values=col);return (fun(w.EU)-fun(w.Other)).rename(col).reset_index()
    value=contrast('value',np.log1p)
    # survival fixed baseline destination pairs qualifying in at least one year
    links=d[(d.year<=2019)&(d.v>=10)][['hs','dest','group']].drop_duplicates()
    index=links.assign(tmp=1).merge(pd.DataFrame({'year':range(2017,2025),'tmp':1}),on='tmp').drop(columns='tmp')
    obs=index.merge(d[['hs','dest','year','v']],how='left',on=['hs','dest','year']);obs['alive']=obs.v.fillna(0).ge(10)
    r=obs.groupby(['hs','year','group']).alive.mean().unstack();ret=(100*(r.EU-r.Other)).dropna().rename('retention').reset_index()
    complete=q.groupby('hs').apply(lambda r:(r.value.gt(0)&r.qty.gt(0)&r.bad.eq(0)).all(),include_groups=False)
    pp=q[q.hs.isin(complete[complete].index)].copy()
    pp['log_value']=np.log(pp.value);pp['log_qty']=np.log(pp.qty);pp['log_unit']=pp.log_value-pp.log_qty
    dec={}
    for col in ['log_value','log_qty','log_unit']:
        w=pp.pivot(index=['hs','year'],columns='group',values=col);dec[col]=(w.EU-w.Other).rename(col).reset_index()
    metrics={'value':value,'retention':ret};results=[];pre=[];wide={}
    for name,p in metrics.items():
        w=p.pivot(index='hs',columns='year',values=name).dropna().reset_index().merge(m[['hs','status','margin_pp','chapter']],on='hs')
        wide[name]=w
        for label,s in [('all',w),('exclude_foil_commodities',w[~w.hs.isin(['760711','760719','760720'])&~w.chapter.isin(['26','27','71','74'])])]:
            for expo in ['treated','margin_pp']:
                a,b=fit(s,name,label,expo);results+=a;pre.append(b)
    # Post-primary broader coverage, zeros explicit and different estimand.
    qi=all_d.groupby(['hs','year','group']).v.sum().reindex(pd.MultiIndex.from_product([all_m.hs,range(2017,2025),['EU','Other']],names=['hs','year','group']),fill_value=0).unstack('group')
    for name,val in [('broad_value',np.log1p(qi.EU)-np.log1p(qi.Other)),('broad_eu',np.log1p(qi.EU)),('broad_other',np.log1p(qi.Other))]:
        w=val.unstack('year').reset_index().merge(all_m[['hs','status','margin_pp','chapter']],on='hs')
        wide[name]=w
        for label,s in [('all',w),('exclude_foil_commodities',w[~w.hs.isin(['760711','760719','760720'])&~w.chapter.isin(['26','27','71','74'])])]:
            for expo in ['treated','margin_pp']:
                a,b=fit(s,name,label,expo);results+=a;pre.append(b)
    # Original all-year quantity restriction failed support; explicitly post-primary pair-specific sensitivity.
    quantity_audit=[]
    ok=q.groupby(['hs','year']).apply(lambda r:(r.value.gt(0)&r.qty.gt(0)&r.bad.eq(0)).all(),include_groups=False).unstack(fill_value=False)
    for yr in [2017,2018,2020,2021,2022,2023,2024]:
        keep=ok.index[ok[2019]&ok[yr]]
        sub=q[q.hs.isin(keep)&q.year.isin([2019,yr])].copy()
        sub['log_value']=np.log(sub.value);sub['log_qty']=np.log(sub.qty);sub['log_unit']=sub.log_value-sub.log_qty
        for label in ['all','exclude_foil_commodities']:
            counts=None
            for col in ['log_value','log_qty','log_unit']:
                w=sub.pivot(index=['hs','year'],columns='group',values=col);w=(w.EU-w.Other).unstack('year').reset_index().merge(m[['hs','status','margin_pp','chapter']],on='hs')
                if label!='all':w=w[~w.hs.isin(['760711','760719','760720'])&~w.chapter.isin(['26','27','71','74'])]
                w=w[w.groupby('chapter').status.transform('nunique')==2].copy()
                N=len(w);G=w.chapter.nunique();counts=(N,G)
                if N<20 or G<5:continue
                # pairwise sample, no joint pretrend; same outcome samples for identity
                for expo in ['treated','margin_pp']:
                    z=(w.status=='treated').astype(float) if expo=='treated' else w.margin_pp
                    z=(z-z.groupby(w.chapter).transform('mean')).to_numpy();den=z@z
                    delta=w[yr]-w[2019];r=(delta-delta.groupby(w.chapter).transform('mean')).to_numpy()
                    b=z@r/den;e=r-z*b;_,ix=np.unique(w.chapter,return_inverse=True);sc=np.bincount(ix,weights=z*e)
                    se=np.sqrt(G/(G-1)*(N-1)/(N-G-1)*(sc@sc))/den;cv=t.ppf(.975,G-1)
                    results.append(dict(sample=label,outcome=col,exposure=expo,year=yr,n=N,treated=int((w.status=='treated').sum()),controls=int((w.status!='treated').sum()),clusters=G,beta=float(b),se=float(se),lo=float(b-cv*se),hi=float(b+cv*se),p=float(2*t.sf(abs(b/se),G-1)) if se else None))
            quantity_audit.append(dict(year=yr,sample=label,n=counts[0],clusters=counts[1],eligible_before_chapter=len(keep),reported=counts[0]>=20 and counts[1]>=5))
    rr=pd.DataFrame(results);ppre=pd.DataFrame(pre)
    # exact decomposition at coefficient level across identical samples
    v=rr[rr.outcome.isin(['log_value','log_qty','log_unit'])].pivot(index=['sample','exposure','year'],columns='outcome',values='beta');assert np.max(abs(v.log_value-v.log_qty-v.log_unit))<1e-10
    # aggregate descriptive levels, not effects (all eligible products, no FE)
    aggregates=d.groupby(['year','group']).v.sum().unstack().reset_index();agg=aggregates.to_dict('records')
    audit={'tariff_products':3857,'primary_eligible':len(m),'broad_eligible':len(all_m),'retention_eligible':wide['retention'].shape[0],'quantity_complete':int(complete.sum()),'quantity_all_years_mixed_chapter':int((m[m.hs.isin(complete[complete].index)].groupby('chapter').status.transform('nunique')==2).sum()),'quantity_pairwise':quantity_audit,'quantity_value_coverage_by_year':[]}
    for y,z in d.groupby('year'):audit['quantity_value_coverage_by_year'].append({'year':int(y),'positive_quantity_value_share':float(z.loc[~z.badq,'v'].sum()/z.v.sum())})
    result={'schema':1,'years':list(range(2017,2025)),'audit':audit,'estimates':results,'pretrend':pre,'aggregate_value_thousand_usd':agg,'input_sha256':hashes}
    (O/'reform-data.json').write_text(json.dumps(result,separators=(',',':'),allow_nan=False));rr.to_csv(O/'reform-estimates.csv',index=False);ppre.to_csv(O/'pretrends.csv',index=False)
    # reproduce results from compact frozen transformed outcome panel, excluding granular trade redistributions
    for name,w in wide.items():w.to_csv(O/f'wide-{name}.csv',index=False)
    print(audit)
    print(rr.query("sample=='all' and exposure=='treated' and year in [2022,2023,2024]")[['outcome','year','n','clusters','beta','lo','hi','p']].to_string(index=False))
    print(ppre.query("sample=='all' and exposure=='treated'").to_string(index=False))
if __name__=='__main__':main()
