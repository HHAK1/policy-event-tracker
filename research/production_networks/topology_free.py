"""2025 margins-only network robustness. No historical edges required for bounds."""
from pathlib import Path
from itertools import product
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parent
I=P/'inputs'; O=P/'results'; O.mkdir(exist_ok=True)
s=pd.read_csv(I/'sector_margins.csv'); sn=s.sector.tolist(); x=s.output_bn.to_numpy(); t=s.intermediate_bn.to_numpy()/x
v=s.gva_bn.to_numpy()/x; j=s.employment_people.to_numpy()/x; n=len(x)
assert np.allclose(v,1-t) and max(t)<1
b=pd.read_csv(I/'observed_partner_baskets.csv').set_index('partnerCode'); B=b.to_numpy(); codes=b.index.to_numpy()
D=np.eye(n)[:,[sn.index(g) for g in ['Agriculture','Mining','Manufacturing','Manufacturing','Manufacturing','Manufacturing','Utilities']]]
trade=np.eye(n)[:,sn.index('Trade')]
ql=np.array([.35,.8,.5,.3,.02,.02,.5]); qh=np.array([.9,1,1,.9,.3,.4,1]); qm=np.array([.65,.95,.8,.6,.1,.15,.8]); conv=.2*386.82/1000
weights={'output_bn':np.ones(n),'gva_bn':v,'job_equivalents':j}
def demand(q,margin): return (D*q+trade[:,None]*(1-q)*margin)@B.T*conv
def mult_bounds(w,r):
 c=r*t; return w+c*min(w/(1-c)),w+c*max(w/(1-c))
def net_multipliers(A,w): return np.linalg.solve((np.eye(n)-A).T,w)
Aold=pd.read_csv(I/'A_60_0.csv',index_col=0).loc[sn,sn].to_numpy()
assert np.max(np.abs(Aold.sum(0)-.6*t))<1e-8
central=demand(qm,.03); rows=[]; pr=[]
for metric,w in weights.items():
 old=net_multipliers(Aold,w)
 for r in [0,.3,.6,.9,1]:
  lo,hi=mult_bounds(w,r); uniform=np.outer(x/x.sum(),r*t); mid=net_multipliers(uniform,w)
  for k,code in enumerate(codes):
   d=central[:,k]; rows.append(dict(partner_code=code,metric=metric,retention=r,minimum_relaxed=lo@d,maximum_relaxed=hi@d,proportional_supply_candidate=mid@d,historical_central=old@d,direct=d@w))
  for direction,hub in [('min',np.argmin(w/(1-r*t))),('max',np.argmax(w/(1-r*t)))]:
   A=np.zeros((n,n)); A[hub,:]=r*t
   target=lo if direction=='min' else hi
   assert np.allclose(net_multipliers(A,w),target)
   pr.append(dict(metric=metric,retention=r,direction=direction,hub=sn[hub],required_output_bn=(A@x)[hub],available_output_bn=x[hub],row_capacity_feasible=bool(np.all(A@x<=x+1e-8))))
pd.DataFrame(rows).to_csv(O/'central_bounds.csv',index=False); pd.DataFrame(pr).to_csv(O/'extremizer_capacity.csv',index=False)
# Full joint uncertainty: q shared across partners, margin shared, all sector retention 0..1, common A.
# For fixed r, multiplier box bounds hold even with heterogeneous retention <= r (lower bound w).
# For known exact r, use sharper relaxed min; for unknown r in [0,1] use w and maximum at 1.
# With q and margin corners, d and pairwise differences are multiaffine; box extrema conservative.
full=[]; pair=[]
for metric,w in weights.items():
 lo=w; hi=mult_bounds(w,1)[1]
 ds=np.array([demand(np.where(bits,qh,ql),m) for bits in product([False,True],repeat=7) for m in [0,.10]])
 lower=(lo@ds).min(0); upper=(hi@ds).max(0)
 for k,code in enumerate(codes):full.append(dict(partner_code=code,metric=metric,minimum=lower[k],maximum=upper[k]))
 for a in range(len(codes)):
  for k in range(a+1,len(codes)):
   delta=ds[:,:,a]-ds[:,:,k]; pos=np.maximum(delta,0); neg=np.minimum(delta,0)
   mn=(pos@lo+neg@hi).min(); mx=(pos@hi+neg@lo).max()
   pair.append(dict(metric=metric,partner_a=codes[a],partner_b=codes[k],difference_lower=mn,difference_upper=mx,verdict='A > B' if mn>1e-8 else 'B > A' if mx< -1e-8 else 'not certified'))
pd.DataFrame(full).to_csv(O/'full_uncertainty_bounds.csv',index=False);pd.DataFrame(pair).to_csv(O/'common_network_rank_bounds.csv',index=False)
# Feasible candidate tests, no assumed historical edges. Random row totals and RAS with positive seed.
rng=np.random.default_rng(20261228); sample=[]; checks=0
for r in [.3,.6,.9,1]:
 c=r*t*x; total=c.sum(); lohi={metric:mult_bounds(w,r) for metric,w in weights.items()}
 for k in range(250):
  scores=x*rng.lognormal(0,1.2,n); lower=0.; upper=max(x/scores)*1.01
  for _ in range(60):
   mid=(lower+upper)/2
   if np.minimum(x,mid*scores).sum()<total:lower=mid
   else:upper=mid
  row=np.minimum(x,upper*scores); row*=total/row.sum()
  M=rng.lognormal(0,1.8,(n,n))
  for _ in range(2000):
   M*=c/M.sum(0); M*= (row/M.sum(1))[:,None]
   if np.max(abs(M.sum(0)-c))<1e-7:break
  A=M/x[None,:]; assert np.max(abs(M.sum(0)-c))<1e-6 and np.all(M.sum(1)<=x+1e-6)
  for metric,w in weights.items():
   mult=net_multipliers(A,w); lo,hi=lohi[metric]; assert np.all(mult>=lo-1e-7) and np.all(mult<=hi+1e-7); checks+=1
   val=mult@central
   for code,y in zip(codes,val):sample.append((r,k,metric,code,y))
a=pd.DataFrame(sample,columns=['retention','candidate','metric','partner_code','value']); a.to_csv(O/'candidate_results.csv',index=False)
a.groupby(['retention','metric','partner_code']).value.agg(['min','median','max']).reset_index().to_csv(O/'candidate_ranges.csv',index=False)
print('Passed',checks,'multiplier vector tests; 1000 feasible networks, not a probability sample.')
print(pd.DataFrame(rows).query('metric=="gva_bn" and retention==0.6 and partner_code in [643,156,784]').to_string(index=False))
print(pd.DataFrame(full).query('metric=="gva_bn" and partner_code in [643,156,784]').to_string(index=False))
print(pd.DataFrame(pair).query('metric=="gva_bn" and partner_a in [643,156,784] and partner_b in [643,156,784]').to_string(index=False))
