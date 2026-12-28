"""Exploratory analysis on an authorized LOCAL device; no confidential input here.

Install pandas and numpy locally. Example:
  python wbes_local_analysis.py /private/Armenia.dta --output /private/review.csv
Verify each variable's public metadata and licensed documentation before use.
The resulting file is NOT automatically approved for sharing. No row outputs.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

MIN_CELL = 15  # conservative project threshold, not a license guarantee
WEIGHTS = ("wmedian", "wweak", "wstrong")

def numeric(s, hi=None, low=0):
    x = pd.to_numeric(s, errors="coerce")
    return x.where(np.isfinite(x) & (x >= low) & ((x <= hi) if hi is not None else True))

def summary(d):
    d = d.copy()
    d.columns = d.columns.str.lower()
    required = {"d3c", "d12a", "l1", "l2", "wmedian"}
    if not required.issubset(d.columns):
        raise ValueError("Missing variables: " + ", ".join(sorted(required-set(d.columns))))
    direct = numeric(d.d3c, 100)
    group = pd.Series(np.where(direct > 0, "direct exporter", "no direct exports"), index=d.index).where(direct.notna())
    # l1/l2: levels at the two reference dates. Confirm actual dates in documentation.
    jobs_now, jobs_prior = numeric(d.l1), numeric(d.l2)
    outcomes = {
        "domestic_material_inputs_pct": numeric(d.d12a, 100),
        "log_employment_change_x100": 100*(np.log(jobs_now.where(jobs_now>0))-np.log(jobs_prior.where(jobs_prior>0))),
    }
    # No sector-level or intersecting cells: only two mutually exclusive broad groups.
    result = []
    for metric, x in outcomes.items():
        for wt in WEIGHTS:
            if wt not in d:
                continue
            w = numeric(d[wt]).where(lambda s:s>0)
            valid = x.notna() & w.notna() & group.notna()
            a = valid & group.eq("direct exporter")
            b = valid & group.eq("no direct exports")
            # Complementary suppression: publish neither if either group is too small.
            # Guard against dominant observations as an additional rough screen.
            if min(a.sum(), b.sum()) < MIN_CELL:
                continue
            if max(float(w[a].max()/w[a].sum()), float(w[b].max()/w[b].sum())) > .2:
                continue
            vals = []
            for sel in (a,b):
                vals.append(float(np.average(x[sel], weights=w[sel])))
            result.append({"outcome":metric,"weight":wt,
                           "direct_exporter_weighted_mean":round(vals[0],1),
                           "no_direct_exports_weighted_mean":round(vals[1],1),
                           "difference":round(vals[0]-vals[1],1),
                           "status":"descriptive; disclosure review required"})
    return pd.DataFrame(result,columns=["outcome","weight","direct_exporter_weighted_mean","no_direct_exports_weighted_mean","difference","status"])

def self_test():
    n=48
    data=pd.DataFrame({"d3c":[0]*24+[30]*24,"d12a":[60]*24+[80]*24,
                       "l1":[10]*24+[20]*24,"l2":[10]*48,"wmedian":[1]*48,
                       "wweak":[1]*48, "wstrong":[1]*48})
    out=summary(data)
    assert len(out)==6 and out.iloc[0]["difference"]==20
    assert summary(data.iloc[:30]).empty
    data.loc[0,"wmedian"]=1000
    assert "wmedian" not in set(summary(data).weight)
    data.loc[24:,"d3c"]=-9
    assert summary(data).empty
    print("Synthetic-only smoke tests passed.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path,nargs="?")
    p.add_argument("--output",type=Path)
    p.add_argument("--self-test",action="store_true")
    args=p.parse_args()
    if args.self_test:
        self_test()
    else:
        if not args.input or not args.output:
            p.error("Input and private output path required; use --self-test for synthetic data.")
        if args.input.resolve()==args.output.resolve() or args.output.exists():
            p.error("Output must be a new file, distinct from input.")
        if args.input.suffix.lower() not in (".dta",".csv"):
            p.error("Use a local Stata or CSV input.")
        data=pd.read_stata(args.input,convert_categoricals=False) if args.input.suffix.lower()==".dta" else pd.read_csv(args.input)
        summary(data).to_csv(args.output,index=False)
        print("Private draft written. Verify population, variable definitions, disclosure limits and permitted sharing before release.")
