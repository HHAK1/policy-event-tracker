"""Rolling out-of-sample trade portfolio risk benchmark.

Input CSV: date,partner,value; regular monthly observations, one row per
date/partner, complete balanced panel. Values must be positive and comparable.
Growth in bilateral trade is an outcome proxy, not an exogenous supply shock.
Run: python portfolio_risk.py panel.csv results.csv
Requires numpy. No synthetic data or missing observations silently inserted.
"""
import csv
import sys
import numpy as np

def load(path):
    data = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            key = (r["date"][:7], r["partner"])
            value = float(r["value"])
            if key in data or not np.isfinite(value) or value <= 0:
                raise ValueError("Duplicate or invalid observation: " + str(key))
            data[key] = value
    dates = sorted({d for d,p in data})
    partners = sorted({p for d,p in data})
    months = [int(d[:4])*12+int(d[5:7]) for d in dates]
    if any(b-a != 1 for a,b in zip(months, months[1:])):
        raise ValueError("Missing month")
    if len(data) != len(dates)*len(partners):
        raise ValueError("Unbalanced panel; resolve missing versus zero explicitly")
    return dates, partners, np.array([[data[d,p] for p in partners] for d in dates])

def risk(returns, w, shrink=.25, q=.95):
    if not 0 <= shrink <= 1 or not 0 < q < 1:
        raise ValueError("Invalid parameters")
    cov = np.atleast_2d(np.cov(returns, rowvar=False, ddof=1))
    cov = (1-shrink)*cov + shrink*np.diag(np.diag(cov))
    variance = float(w @ cov @ w)
    sigma = np.sqrt(max(0., variance))
    contributions = w*(cov @ w)/sigma if sigma else np.zeros_like(w)
    losses = -(returns @ w)
    var = float(np.quantile(losses,q))
    # Empirical ES integrates the step quantile function, including fractional tail mass.
    ordered = np.sort(losses)[::-1]
    mass = len(losses)*(1-q)
    whole = int(mass)
    es = (ordered[:whole].sum() + (mass-whole)*ordered[whole])/mass
    return sigma, var, float(es), contributions

def run(source, destination, window=60):
    dates, partners, values = load(source)
    returns = values[1:]/values[:-1]-1
    if len(returns) <= window:
        raise ValueError("Insufficient monthly history")
    rows = []
    for t in range(window,len(returns)):
        w = values[t]/values[t].sum()
        hist = returns[t-window:t]
        actual = float(-(returns[t] @ w))
        for shrink in (0., .25, .5, 1.):
            sigma,var,es,rc = risk(hist,w,shrink)
            rows.append(dict(date=dates[t+1], shrink=shrink, hhi=float(w@w),
                volatility=sigma, var95=var, es95=es, actual_loss=actual,
                breach=int(actual>var), risk_contribution_sum=float(rc.sum())))
    with open(destination,"w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    run(*sys.argv[1:])
