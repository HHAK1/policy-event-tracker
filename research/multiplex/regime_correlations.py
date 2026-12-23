"""Descriptive regime analysis; no causal interpretation."""
import csv, json, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
PARTNERS = {"Russia":643,"China":156,"Germany":276,"France":251,"USA":842,"Iran":364,"Georgia":268}
REGIMES = {"2011-2019":("2011-01","2019-12"),"2020-2021":("2020-01","2021-12"),"2022-2025":("2022-01","2025-07")}

def main():
    data = {}
    with (ROOT/"monthly/trade.csv").open() as f:
        for row in csv.DictReader(f):
            key = (row["flow"],int(row["partner"]),row["date"])
            if key in data:
                raise ValueError(f"Duplicate observation: {key}")
            data[key] = float(row["value"])
    result = {"partners":list(PARTNERS),"measure":"year-on-year log nominal USD trade growth","flows":{}}
    rng = np.random.default_rng(42)
    for flow in ("M","X"):
        dates = sorted({d for f,p,d in data if f==flow})
        result["flows"][flow] = {}
        for label,(start,end) in REGIMES.items():
            rows = []
            for d in dates:
                if not start<=d<=end: continue
                prev = str(int(d[:4])-1)+d[4:]
                a = [data.get((flow,p,d),0) for p in PARTNERS.values()]
                b = [data.get((flow,p,prev),0) for p in PARTNERS.values()]
                if min(a+b)>0:
                    rows.append(np.log(np.array(a)/np.array(b)))
            x = np.array(rows)
            n = len(x)
            corr = np.corrcoef(x,rowvar=False)
            # Circular block bootstrap, preserving cross-sectional dependence.
            # Short regimes yield weak uncertainty estimates; report sensitivity.
            intervals = {}
            for block in (6,12):
                sims = []
                for _ in range(2000):
                    starts = rng.integers(0,n,size=math.ceil(n/block))
                    idx = ((starts[:,None]+np.arange(block))%n).ravel()[:n]
                    sims.append(np.corrcoef(x[idx],rowvar=False))
                intervals[str(block)] = np.nanquantile(sims,[.025,.975],axis=0).tolist()
            result["flows"][flow][label] = {"n":n,"correlation":corr.tolist(),"covariance":np.cov(x,rowvar=False).tolist(),"bootstrap_intervals":intervals}
    target = ROOT/"results/regime_correlations.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":
    main()
