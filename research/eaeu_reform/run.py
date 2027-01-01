import argparse, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
P=Path(__file__).parent
YEARS=list(range(2010,2020))
OUTCOMES=['output','jobs','output_per_worker']
def fit(w,y,measure,fe=False):
    w=w.copy()
    if fe:w=w[w.groupby('division').nace.transform('size')>1]
    z=w.dose.to_numpy();r=w[measure].to_numpy()
    if fe:
        z=z-w.groupby('division').dose.transform('mean').to_numpy()
        r=r-w.groupby('division')[measure].transform('mean').to_numpy()
    else:z=z-z.mean();r=r-r.mean()
    N=len(w);groups,ix=np.unique(w.division,return_inverse=True);G=len(groups);k=G+1 if fe else 2
    den=z@z
    if den<=0 or G<=2 or N<=k:raise ValueError((N,G,k))
    b=z@r/den;e=r-z*b;sc=np.bincount(ix,weights=z*e)
    se=np.sqrt(G/(G-1)*(N-1)/(N-k)*(sc@sc))/den;cv=t.ppf(.975,G-1)
    return dict(year=y,outcome=measure,n=N,clusters=G,beta=float(b),lo=float(b-cv*se),hi=float(b+cv*se),se=float(se))
def main():
    a=argparse.ArgumentParser();a.add_argument('--input',type=Path,default=P/'input.csv');a.add_argument('--out',type=Path,default=P/'output');args=a.parse_args();O=args.out;O.mkdir(parents=True,exist_ok=True)
    data=pd.read_csv(args.input,dtype={'nace':str});assert not data.duplicated(['nace','year']).any()
    data=data[data.nace.str.fullmatch(r'\d\d\.\d\d')&pd.to_numeric(data.nace.str[:2],errors='coerce').between(10,32)&data.year.isin(YEARS)].copy()
    baseline=data[data.year<=2012];eligible=baseline.groupby('nace').filter(lambda w:len(w)==3 and w.cis.ge(0).all() and w.output.gt(0).all())
    base=eligible.groupby('nace').agg(cis=('cis','sum'),nominal=('output','sum'));base['ratio']=base.cis/base.nominal
    rows=[]
    for code,w in data[data.nace.isin(base.index)].groupby('nace'):
        w=w.set_index('year').reindex(YEARS)
        if not (w.jobs.gt(0).all() and w.loc[2011:,'index'].gt(0).all()):continue
        output=np.log(w['index']/100).fillna(0).cumsum();output=100*(output-output.loc[2012])
        jobs=100*np.log(w.jobs/w.jobs.loc[2012])
        for y in YEARS:rows.append(dict(nace=code,division=code[:2],year=y,ratio=float(base.loc[code,'ratio']),dose=float(base.loc[code,'ratio']*10),output=float(output.loc[y]),jobs=float(jobs.loc[y]),output_per_worker=float(output.loc[y]-jobs.loc[y]),employees=int(w.jobs.loc[y])))
    p=pd.DataFrame(rows);est=[];loo=[]
    for y in YEARS:
        if y==2012:continue
        w=p[p.year==y]
        for m in OUTCOMES:
            for label,sub,fe in [('pooled',w,False),('division_fe',w,True),('ratio_le_one',w[w.ratio<=1],False),('exclude_beverages',w[w.division!='11'],False)]:
                est.append(dict(model=label,**fit(sub,y,m,fe)))
            if y==2019:
                for division in sorted(w.division.unique()):loo.append(dict(excluded=division,**fit(w[w.division!=division],y,m)))
    profiles=p[p.year==2019].sort_values('ratio',ascending=False).to_dict('records')
    audit=dict(all_classes=int(data.nace.nunique()),baseline_eligible=len(base),balanced=int(p.nace.nunique()),divisions=int(p.division.nunique()),ratio_above_one=int(p[p.year==2012].ratio.gt(1).sum()),input_sha256=hashlib.sha256(args.input.read_bytes()).hexdigest())
    pd.DataFrame(est).to_csv(O/'eaeu-estimates.csv',index=False)
    p.to_csv(O/'eaeu-panel.csv',index=False)
    (O/'eaeu-data.json').write_text(json.dumps(dict(audit=audit,estimates=est,profiles=profiles,leave_one_division_out=loo),allow_nan=False,indent=2))
    print(audit)
    print(pd.DataFrame(est).query('year==2019').to_string(index=False))
    print('2019 leave-one-out ranges:',pd.DataFrame(loo).groupby('outcome').beta.agg(['min','max']).to_string())
if __name__=='__main__':main()
