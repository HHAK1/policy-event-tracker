"""Independent linear-program checks of fixed-mass envelopes (requires scipy)."""
import robustness as r
import numpy as np
from scipy.optimize import linprog
n=0
for c in sorted(r.iso):
    for t in (2021,2023):
        s=r.state(c,t,r.fixed)
        o=np.array([v[2] for v in s]);q=np.array([v[3] for v in s])
        X=sum(v[1] for v in s);N=sum(v[1]*v[3] for v in s)
        for d in (.1,.25,.5,.75,.9,1):
            # Express removal as a fraction of covered exports for numeric conditioning.
            cap=o/X;mass=d*cap.sum()
            z0=linprog(-q,A_eq=np.ones((1,len(q))),b_eq=[mass],bounds=list(zip(np.zeros(len(q)),cap)),method='highs')
            z1=linprog(q,A_eq=np.ones((1,len(q))),b_eq=[mass],bounds=list(zip(np.zeros(len(q)),cap)),method='highs')
            assert z0.success and z1.success
            lo,hi,_,_=r.envelope(s,d)
            assert abs(lo-(N/X+z0.fun)/(1-mass))<1e-7
            assert abs(hi-(N/X-z1.fun)/(1-mass))<1e-7
            n+=2
print(f'Independent HiGHS linear-program extrema verified: {n}')
