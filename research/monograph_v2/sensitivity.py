"""Reproduce the discount threshold and country/period contrasts, no dependencies."""
import csv, math
from pathlib import Path
P=Path(__file__).resolve().parent
S=P.parent/'identification/complexity_validation/fixed_scores.csv'
rows=list(csv.DictReader(S.open()))
idx={(r['iso'],int(r['year']),float(r['discount'])):r for r in rows}
def state(iso,t):
    r=idx[iso,t,1.]
    x=float(r['gross']); o=float(r['overlap_share']); a=float(r['adjusted'])
    b=(x-(1-o)*a)/o
    return x,o,b
def adjusted(s,d):
    x,o,b=s
    return (x-d*o*b)/(1-d*o)
def change(s0,s1,d):return adjusted(s1,d)-adjusted(s0,d)
def root(s0,s1):
    if change(s0,s1,0)*change(s0,s1,1)>0: return None
    lo,hi=0.,1.
    for _ in range(60):
        m=(lo+hi)/2
        if change(s0,s1,lo)*change(s0,s1,m)<=0: hi=m
        else:lo=m
    return (lo+hi)/2
a,b=state('ARM',2021),state('ARM',2023)
for iso in sorted(set(r['iso'] for r in rows)):
    for y in range(2012,2024):
        for d in [0.,.25,.5,.75,1.]:
            assert math.isclose(adjusted(state(iso,y),d),float(idx[iso,y,d]['adjusted']),abs_tol=1e-10)
r=root(a,b)
assert abs(change(a,b,r))<1e-10
# For unequal fractions, solve A_2023(d1)=A_2021(d0)
def critical(d0):
    target=adjusted(a,d0)
    x,o,bb=b
    return (x-target)/(o*(bb-target))
with (P/'discount_sensitivity.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['discount_2021','critical_discount_2023','adjusted_2021','change_at_equal_discount'])
    for d in [0,.25,.5,.75,1]:w.writerow([d,critical(d),adjusted(a,d),change(a,b,d)])
print('equal fraction threshold',r)
print('threshold with prior gross',critical(0),'with prior fully adjusted',critical(1))
print('gross improvement',change(a,b,0),'full improvement',change(a,b,1))
