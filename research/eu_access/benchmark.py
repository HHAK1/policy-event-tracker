"""Exploratory pre-period diagnostic. No observations after 2019 used."""
import csv,sys
from pathlib import Path
import numpy as np
from analyze import write

def simplex(v):
    u=np.sort(v)[::-1]
    theta=(u.cumsum()-1)/np.arange(1,len(v)+1)
    return np.maximum(v-theta[u>theta][-1],0)

def fit(x,y,lam):
    w=np.ones(x.shape[1])/x.shape[1]
    a=x.T@x/len(y)+lam*np.eye(len(w))
    b=x.T@y/len(y)
    step=1/np.linalg.norm(a,2)
    for _ in range(50000):
        new=simplex(w-step*(a@w-b))
        if np.max(abs(new-w))<1e-10:return new
        w=new
    raise RuntimeError('optimizer did not converge')

def run(out):
    rows=list(csv.DictReader((out/'foil_monthly.csv').open()))
    series={}
    for r in rows:
        if r['month']<'2020-01' and float(r['kg'] or 0)>0 and float(r['eur'] or 0)>0:
            series.setdefault(r['partner'],{})[r['month']]=float(r['kg'])
    keys=sorted(k for k in series if len(series[k])==36)
    mass=np.array([[series[k][t] for t in sorted(series[k])] for k in keys]).T
    z=mass/mass[:24].mean(axis=0)
    def score(y,p):return float(np.sqrt(np.mean((y-p)**2)))
    metrics=[];weights=[]
    for j,k in enumerate(keys):
        donors=[i for i in range(len(keys)) if i!=j]
        x=z[:,donors];y=z[:,j]
        for lam in (.001,.01,.1):
            w=fit(x[:24],y[:24],lam)
            assert abs(sum(w)-1)<1e-8 and min(w)>=0
            metrics.append([k,lam,score(y[:24],x[:24]@w),score(y[24:],x[24:]@w),score(y[24:],y[12:24]),score(y[24:],x[24:].mean(axis=1)),score(y[24:],1)])
            if k=='AM':weights.extend([[lam,keys[i],v] for i,v in zip(donors,w)])
    write(out/'holdout.csv','target lambda fit_rmse weighted_rmse seasonal_rmse equal_rmse mean_rmse',metrics)
    write(out/'weights.csv','lambda donor weight',weights)
    print(keys,metrics[:3])
if __name__=='__main__':run(Path(sys.argv[1]))
