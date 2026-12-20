"""Reproduce the accounting results from the frozen Policy Watch data.
Institutional wedge experiments are hypothetical; no estimated costs."""
from pathlib import Path
import gzip,json,csv,hashlib
import numpy as np
from scipy.optimize import linprog
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sys
ROOT=Path(sys.argv[2]) if len(sys.argv)>2 else Path('phase2-output/phase1')
(ROOT/'figures').mkdir(parents=True,exist_ok=True)
DATA=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'audit'/'data'
def load(s): return json.load(gzip.open(DATA/(s+'.json.gz')))
d=load('sector_trade'); v=load('un_votes')
baskets={'industry':['84','85','87'],'essentials':['1001','2711','31','3004']}
def network(year,basket,m=3,history=True):
    rows=[]
    for p in baskets[basket]:
        o=d['detail'][p]['years'][str(year)]['M']
        base={r[0]:r[2] for r in o['rows'] if r[2]>0}; total=sum(base.values()); peak=base.copy()
        if history:
            for t in d['detail_years']:
                if t>=year: continue
                for c,_,val,*_ in d['detail'][p]['years'][str(t)]['M']['rows']:
                    if val>0: peak[c]=max(peak.get(c,0),val)
        for c,h in sorted(peak.items()):
            rows.append((p,c,base.get(c,0)/total,min(1,m*h/total),total,o['world']))
    return rows
def solve(rows,B,target='ALL',wedge=0):
    # x, z, t = increase, weighted cost of increases; with fixed totals,
    # unweighted increases equal decreases. Wedge applies to prior-only edges.
    if B==0: return max(r[2] for r in rows if target=='ALL' or r[1]==target)
    n=len(rows); total=sum({r[0]:r[4] for r in rows}.values())
    obj=np.zeros(2*n+1); obj[n]=1
    eq=[]; rhs=[]; aub=[]
    for p in sorted({r[0] for r in rows}):
        a=np.zeros(2*n+1); a[:n]=[r[0]==p for r in rows];eq.append(a)
    for i,(p,c,b,u,T,W) in enumerate(rows):
        if target=='ALL' or c==target:
            a=np.zeros(2*n+1); a[i]=1; a[n]=-1; rhs.append(0)
            # add constraint below
            aub.append(a)
        a=np.zeros(2*n+1); a[i]=1;a[n+1+i]=-1; 
        aub.append(a);rhs.append(b)
    a=np.zeros(2*n+1);a[n+1:]=[r[4]/total*(1+wedge*(r[2]==0)) for r in rows];aub.append(a);rhs.append(B)
    fit=linprog(obj,A_ub=aub,b_ub=rhs,A_eq=eq,b_eq=np.ones(len(eq)),bounds=[(0,r[3]) for r in rows]+[(0,1)]+[(0,1)]*n,method='highs')
    assert fit.success,(B,target,wedge,fit.message)
    return float(fit.fun)
def shortage(s,q=1,k=.25):return max(0,q*s-k*(1-s))
records=[]
for b in baskets:
    rows=network(2024,b)
    for B in [0,.01,.025,.05,.1,.2,.5,1]:
        for m in [1,3,5]:
            for hist in [False,True]:
                z=solve(network(2024,b,m,hist),B)
                records.append(dict(basket=b,budget=B,multiplier=m,history=hist,ceiling=z,worst_gap=shortage(z)))
    print(b,'baseline',shortage(solve(rows,0)),'neutral',shortage(solve(rows,.1)),'RUS-only max RUS share',solve(rows,.1,'RUS'))
    for wedge in [0,1,4,9]:
        print(b,'prior-only wedge',wedge,'neutral gap',shortage(solve(rows,.1,wedge=wedge)))
# Recompute gross ratios from values and decomposition, not rounded published shares
out=[]
for flow,obs in d['aggregate'].items():
    for r in obs:
        out.append(dict(flow=flow,year=r['year'],gross=r['russia']/r['world'],ex71=(r['russia']-r['group_russia'])/(r['world']-r['group_world'])))
    a,b=[next(r for r in obs if r['year']==y) for y in (2023,2024)]
    w0,w1=[r['group_world']/r['world'] for r in (a,b)]
    g0,g1=[r['group_russia']/r['group_world'] for r in (a,b)]
    r0,r1=[(r['russia']-r['group_russia'])/(r['world']-r['group_world']) for r in (a,b)]
    mix=(w1-w0)*((g0+g1)-(r0+r1))/2; within=(w0+w1)/2*(g1-g0)+(1-(w0+w1)/2)*(r1-r0)
    delta=b['russia']/b['world']-a['russia']/a['world'];assert abs(mix+within-delta)<1e-10
    print(flow,'2023-24 delta/mix/within',delta,mix,within)
codes=v['country_codes']; inds=[codes.index(c) for c in ('ARM','RUS','FRA')]
votes=[]
for start,end in [(2008,2017),(2018,2021),(2022,2025)]:
    triples=[tuple(r[5][i] for i in inds) for r in v['ballots'] if start<=int(r[0][:4])<=end]
    triples=[r for r in triples if all(x in 'YNA' for x in r)]
    R=np.mean([a==b for a,b,c in triples]);F=np.mean([a==c for a,b,c in triples])
    votes.append(dict(start=start,end=end,n=len(triples),russia=R,france=F,gap=R-F))
print('votes',votes)
plt.rcParams.update({'font.family':'serif','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(1,2,figsize=(8,3.3),sharey=True)
for ax,f,title in zip(axs,['M','X'],['Imports','Exports']):
    r=[x for x in out if x['flow']==f]; years=[x['year'] for x in r]
    ax.plot(years,[100*x['gross'] for x in r],'-o',color='#154360',label='All merchandise')
    ax.plot(years,[100*x['ex71'] for x in r],'--s',color='#b36b25',label='Excluding HS71')
    ax.set(title=title,xlabel='Year',ylim=(0,70));ax.grid(alpha=.2)
axs[0].set_ylabel('Russian share (%)');axs[0].legend(frameon=False,fontsize=8)
fig.tight_layout();fig.savefig(ROOT/'figures/trade.pdf');plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(8,3.3),sharey=True)
for ax,b in zip(axs,baskets):
    for m,c in [(1,'#85929e'),(3,'#154360'),(5,'#b36b25')]:
        rr=[r for r in records if r['basket']==b and r['history'] and r['multiplier']==m]
        ax.plot([100*r['budget'] for r in rr],[100*r['worst_gap'] for r in rr],'-o',ms=3,label=f'{m}x envelope',color=c)
    ax.set(title=b.capitalize(),xlabel='Maximum switched share (%)',ylim=(0,105));ax.grid(alpha=.2)
axs[0].set_ylabel('Worst conditional gap (%)');axs[0].legend(frameon=False,fontsize=8)
fig.tight_layout();fig.savefig(ROOT/'figures/frontier.pdf');plt.close(fig)
for name,rows in [('frontiers',records),('trade_shares',out),('votes',votes)]:
    with open(ROOT/(name+'.csv'),'w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('Frontier evaluations:',len(records),'(84 LPs, 12 analytic zero-budget checks); extra LPs for targeted and wedge scenarios.')
