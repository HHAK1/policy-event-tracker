"""Fixed PCI reference, historical windows, and heterogeneous screen sensitivity.
No new origin data. All scenarios condition on the archived overlap screen.
"""
import csv,gzip,math
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent
SRC=P.parent/'complexity_validation'
def write(name,rows):
    with (P/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def check(a,b):
    assert math.isclose(a,b,abs_tol=1e-9,rel_tol=1e-8),(a,b)
data=defaultdict(dict); annual=defaultdict(dict); fixed={}
with gzip.open(SRC/'attribution.csv.gz','rt') as f:
    for r in csv.DictReader(f):
        if float(r['discount'])!=0:continue
        c,t,h=int(r['country']),int(r['year']),r['hs2']
        x,o,q,pci=map(float,(r['gross_value'],r['overlap'],r['reference_pci'],r['annual_pci']))
        assert h not in data[c,t] and 0<=o<=x+1e-8
        data[c,t][h]=(x,o)
        if h in annual[t]:check(annual[t][h],pci)
        if h in fixed:check(fixed[h],q)
        annual[t][h]=pci;fixed[h]=q
assert len(data)==84 and all(len(v)==96 for v in data.values())
for h,q in fixed.items():check(q,sum(annual[t][h] for t in (2017,2018,2019))/3)
with (SRC/'fixed_scores.csv').open() as f:
    original={(int(r['country']),int(r['year']),float(r['discount'])):r for r in csv.DictReader(f)}
iso={c:original[c,2021,0]['iso'] for c,t in data}
def state(c,t,ref,exclude=()):
    return [(h,x,o,ref[h]) for h,(x,o) in data[c,t].items() if h not in exclude]
def scores(s,d):
    x=sum(x for h,x,o,q in s); o=sum(o for h,x,o,q in s)
    g=sum(x*q for h,x,o,q in s)/x
    a=sum((x-d*o)*q for h,x,o,q in s)/(x-d*o)
    return g,a,g-a
for (c,t),r in data.items():
    for d in (0,.25,.5,.75,1):
        g,a,gap=scores(state(c,t,fixed),d)
        for k,v in zip(('gross','adjusted','gap'),(g,a,gap)):check(v,float(original[c,t,d][k]))
# Alternative fixed references: each year available before treatment, plus pre-period averages.
refs={str(t):annual[t] for t in range(2012,2022)}
refs['2017-19']=fixed
for label,years in [('2012-16',range(2012,2017)),('2012-19',range(2012,2020)),('2019-21',range(2019,2022))]:
    refs[label]={h:sum(annual[t][h] for t in years)/len(years) for h in fixed}
refrows=[];hist=[]
for label,ref in refs.items():
    for c in sorted(iso):
        for d in (.25,.5,.75,1):
            values={t:scores(state(c,t,ref),d) for t in range(2012,2024)}
            prior=[values[t][2]-values[t-2][2] for t in range(2014,2022)]
            g0,a0,gap0=values[2021];g1,a1,gap1=values[2023]
            refrows.append(dict(reference=label,iso=iso[c],discount=d,gross_change=g1-g0,adjusted_change=a1-a0,gap_change=gap1-gap0,largest_prior_two_year=max(prior),exceeds_prior_max=gap1-gap0>max(prior)))
            if label=='2017-19':
                for t in range(2014,2024):
                    hist.append(dict(iso=iso[c],discount=d,start=t-2,end=t,gap_change=values[t][2]-values[t-2][2]))
write('reference_robustness.csv',refrows);write('historical_windows.csv',hist)
# Leave-one and jointly exclude top screened complexity chapters: recompute both denominators.
excl=[(h,) for h in fixed]+[(),('85','84','87'),('71',),('85','84','87','71')]
# deduplicate (one HS71 already present).
excluded=[]
for e in dict.fromkeys(excl):
    for d in (.25,.5,.75,1):
        g0,a0,gap0=scores(state(51,2021,fixed,e),d);g1,a1,gap1=scores(state(51,2023,fixed,e),d)
        excluded.append(dict(excluded='+'.join(e) or 'none',discount=d,gross_change=g1-g0,adjusted_change=a1-a0,gap_change=gap1-gap0))
write('sector_exclusion.csv',excluded)
# Exact extrema conditional on total discounted mass d*O and independent year-specific sector allocations.
# With fixed removal mass denominator fixed; remove highest q for min adjusted score, lowest for max.
def allocation(s,mass,highest):
    remaining=mass; removed=0; choices={}
    for h,x,o,q in sorted(s,key=lambda r:r[3],reverse=highest):
        n=min(o,max(0,remaining));choices[h]=n;removed+=n*q;remaining-=n
    check(remaining,0)
    return removed,choices
def envelope(s,d):
    X=sum(x for h,x,o,q in s);O=sum(o for h,x,o,q in s);N=sum(x*q for h,x,o,q in s)
    low=(N-allocation(s,d*O,True)[0])/(X-d*O)
    high=(N-allocation(s,d*O,False)[0])/(X-d*O)
    g,a,gap=scores(s,d)
    assert low<=a+1e-9 and high>=a-1e-9
    return low,high,g,a
bounds=[]
for label in ['2017-19']:
    for c in sorted(iso):
        for i in range(101):
            d=i/100
            l0,h0,g0,a0=envelope(state(c,2021,refs[label]),d)
            l1,h1,g1,a1=envelope(state(c,2023,refs[label]),d)
            gross=g1-g0
            bounds.append(dict(iso=iso[c],discount=d,adjusted_change_min=l1-h0,adjusted_change_max=h1-l0,adjusted_change_uniform=a1-a0,gap_change_min=gross-(h1-l0),gap_change_max=gross-(l1-h0),gap_change_uniform=gross-(a1-a0)))
write('heterogeneous_envelope.csv',bounds)
# Minimal mass that can bring 2023 adjusted score down to target; and minimum mass at which
# every feasible removal allocation yields <= target (if attainable). Fixed total budget.
# Find first crossing of the piecewise-linear removed weighted deviation from target.
def threshold(s,target,highest):
    req=sum(x*(q-target) for h,x,o,q in s)
    if req<=0:return 0,{}
    removed=0; choices={}
    for h,x,o,q in sorted(s,key=lambda r:r[3],reverse=highest):
        v=q-target
        if v>0 and req<=o*v:
            used=req/v;removed+=used;choices[h]=used
            return removed,choices
        req-=o*v;removed+=o;choices[h]=o
    return None,{}
trows=[];alloc=[]
s=state(51,2023,fixed);O=sum(o for h,x,o,q in s)
for d0 in (0,.25,.5,.75,1):
    target=scores(state(51,2021,fixed),d0)[1]
    mn,ch=threshold(s,target,True);mx,_=threshold(s,target,False)
    for h,x,o,q in s:
        if ch.get(h,0)>0:alloc.append(dict(discount_2021=d0,hs2=h,screened_mass=o,removed_mass=ch[h],removed_fraction=ch[h]/o,pci=q))
    if mn is not None:
        N=sum((x-ch.get(h,0))*q for h,x,o,q in s);X=sum(x-ch.get(h,0) for h,x,o,q in s);check(N/X,target)
    trows.append(dict(discount_2021=d0,target=target,minimum_2023_fraction=mn/O if mn is not None else '',guaranteed_2023_fraction=mx/O if mx is not None else ''))
write('target_thresholds.csv',trows);write('minimum_threshold_allocations.csv',alloc)
print('Verified',len(original),'scores;',len(refrows),'reference/discount/country comparisons;',len(bounds),'sharp scenario envelopes.',flush=True)
