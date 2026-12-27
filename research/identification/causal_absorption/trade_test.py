from test import P,panel,fit
import numpy as np,pandas as pd
d=pd.read_csv(P/'trade_input.csv',dtype={'industry':str})
q=panel('employment');keys=['exporter','industry']
results=[]
for market in ['russia','total','other']:
    w=d.pivot(index=keys,columns='year',values=market).reset_index()
    a=q.merge(w.rename(columns={y:f'x{y}' for y in [2019,2021,2023]}),on=keys,how='left')
    # Require observed positive sector total coverage in each year; Russia flow zero valid within observed sector.
    a=a.dropna(subset=['x2019','x2021','x2023']).reset_index(drop=True)
    for start,end in [(2019,2021),(2021,2023)]:
        g=np.log1p(a[f'x{end}'])-np.log1p(a[f'x{start}'])
        res,_=fit(a,g,wild=True)
        results.append(dict(market=market,start=start,end=end,**res))
    # same regression specification in two transformations: primary log1p thousand USD; positive flows log robustness
    b=a[(a.x2019>0)&(a.x2021>0)&(a.x2023>0)].reset_index(drop=True)
    g=np.log(b.x2023/b.x2021);res,_=fit(b,g,wild=True)
    results.append(dict(market=market+'_positive_log',start=2021,end=2023,**res))
r=pd.DataFrame(results);r.to_csv(P/'trade_response.csv',index=False,float_format='%.10g')
print(r[['market','start','end','n','beta','p','wild_p','lo','hi']].to_string(index=False))
