"""Prospective graph diffusion benchmark on frozen UN ballots.

Requires numpy. Run python recursive_association.py --out recursive_results.csv.
No future ballots enter the graph; contemporaneous peer votes are used only
for conditional vote imputation, not advance forecasting.
"""
import argparse
import csv
from pathlib import Path
import numpy as np
from study import read

CHOICES = "YNA"

def graph(votes):
    """Entropy-weighted agreement with pairwise observed denominators."""
    x = np.asarray(votes)
    valid = np.isin(x, list(CHOICES)).astype(float)
    counts = np.stack([(x == c).sum(axis=1) for c in CHOICES], axis=1)
    p = counts / np.maximum(counts.sum(axis=1, keepdims=True), 1)
    h = -(p * np.log(np.maximum(p, 1e-15))).sum(axis=1)
    den = valid.T @ (h[:, None] * valid)
    num = np.zeros_like(den)
    for c in CHOICES:
        a = (x == c).astype(float)
        num += a.T @ (h[:, None] * a)
    s = np.divide(num, den, out=np.zeros_like(num), where=den > 0)
    np.fill_diagonal(s, 1)
    return s

def diffuse(s, alpha, tol=1e-9):
    if not 0 <= alpha < 1:
        raise ValueError("alpha must be in [0,1)")
    p = s.copy()
    np.fill_diagonal(p, 0)
    total = p.sum(axis=1)
    isolated = np.flatnonzero(total == 0)
    p[isolated, isolated] = 1
    p /= p.sum(axis=1, keepdims=True)
    z = s.copy()
    for _ in range(2000):
        nxt = (1-alpha)*s + alpha*(p @ z @ p.T)
        if np.max(np.abs(nxt-z)) < tol:
            return nxt
        z = nxt
    raise RuntimeError("diffusion did not converge")

def probabilities(s, ballots, target):
    w = s[target].copy()
    w[target] = 0
    x = np.asarray(ballots)
    counts = np.stack([(x == c) @ w for c in CHOICES], axis=1)
    # Fixed smoothing, shared by every graph specification.
    return (counts + 0.1) / (counts.sum(axis=1, keepdims=True) + 0.3)

def run(out):
    countries, ballots = read()
    years = np.array([int(b[0][:4]) for b in ballots])
    votes = np.array([list(b[5]) for b in ballots])
    target = countries.index("ARM")
    rows = []
    for year in range(2000, int(years.max())+1):
        train = votes[(years >= year-5) & (years < year)]
        test = votes[years == year]
        test = test[np.isin(test[:, target], list(CHOICES))]
        if not len(train) or not len(test):
            continue
        s = graph(train)
        actual = np.stack([test[:, target] == c for c in CHOICES], axis=1)
        for alpha in (0., .25, .5, .75):
            z = diffuse(s, alpha)
            pred = probabilities(z, test, target)
            rows.append(dict(year=year, alpha=alpha, n=len(test),
                log_loss=float(-(actual*np.log(pred)).sum(axis=1).mean()),
                brier=float(((pred-actual)**2).sum(axis=1).mean()),
                accuracy=float((pred.argmax(axis=1)==actual.argmax(axis=1)).mean())))
    with Path(out).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="recursive_results.csv")
    run(parser.parse_args().out)
