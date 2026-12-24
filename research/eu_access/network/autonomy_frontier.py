import pandas as pd,numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix,vstack
import argparse
p=argparse.ArgumentParser();p.add_argument('trade');p.add_argument('tariffs');p.add_argument('output');a=p.parse_args()
t=pd.read_csv(a.trade,dtype={'hs2017':str}); b=pd.read_csv(a.tariffs,dtype={'ProductCode':str}); assert not t.duplicated(['year','hs2017','destination']).any()
t=t[t.hs2017.isin(b.loc[b.status.eq('treated'),'ProductCode'])];t=t[t.hs2017.isin(t.loc[t.year<=2019,'hs2017'])]; t=t[t.year>=2022]
g=t.pivot_table(index=['hs2017','destination'],columns='year',values='value_thousand_usd',aggfunc='sum',fill_value=0).reset_index(); base=g[[2022,2023]].mean(axis=1).to_numpy(); peak=g[[2022,2023]].max(axis=1).to_numpy(); r=g.destination.eq(643).to_numpy().astype(float); codes=pd.factorize(g.hs2017)[0]; n=len(g); A=csr_matrix((np.ones(n),(codes,np.arange(n))),shape=(codes.max()+1,n)); supply=A@base; total=base.sum(); rows=[]
for mult in [1,1.25,1.5,2]:
 for cap in [.45,.40,.35,.30,.25,.20,.10,0]:
  upper=np.where(r==1,base,peak*mult); res=linprog(-np.ones(n),A_ub=vstack([A,csr_matrix((r-cap)[None,:])]),b_ub=np.r_[supply,0],bounds=list(zip(np.zeros(n),upper)),method='highs'); assert res.success,res.message
  x=res.x; rows.append(dict(capacity_multiplier=mult,russia_cap=cap,retained_pct=100*x.sum()/total,loss_usd_m=(total-x.sum())/1000,russia_share=(r@x)/x.sum(),baseline_usd_m=total/1000))
pd.DataFrame(rows).to_csv(a.output,index=False); print(pd.DataFrame(rows).round(3).to_string(index=False))
