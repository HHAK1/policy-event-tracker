"""Reproducible descriptive regime research: fixed voting cohort + trade composition.

The generated snapshot is frozen with source hashes. NumPy is needed only for
generation; build_site verifies source lineage before publishing the frozen copy.
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, math, unicodedata
from collections import Counter
from pathlib import Path
from un_vote_research import read as read_votes
from trade_network import read as read_trade

ROOT = Path(__file__).resolve().parent
YEARS = list(range(2008, 2026))
FOCAL = sorted("RUS CHN ARE GEO IRN USA FRA DEU GBR AZE TUR BLR KAZ IND UKR GRC ISR NLD ITA CHE BEL BGR VNM".split())
VOTE_PATH = ROOT / "data/un_votes.json.gz"
TRADE_PATH = ROOT / "data/trade_network.json.gz"
OUTPUT = ROOT / "data/geopolitical_regimes.json.gz"
SCHEMA = "apw-geopolitical-regimes-v1"

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def normalize(title):
    return " ".join(unicodedata.normalize("NFKC", title).casefold().split())

def matched_titles(blocks):
    return sorted(set.intersection(*(set(k for k,v in Counter(normalize(r[3]) for r in rows).items() if v==1) for rows in blocks)))

def voting_matrix(rows):
    import numpy as np
    return np.array([list(r[5]) for r in rows])

def pairwise(matrix, min_n):
    """Pairwise complete cases, nominal Y/N/A, with margins on shared ballots."""
    import numpy as np
    masks = [(matrix==v).astype(np.int32) for v in "YNA"]
    cast = sum(masks)
    n = cast.T @ cast
    same = sum(m.T @ m for m in masks)
    marg = [m.T @ cast for m in masks]
    chance = sum(m * m.T for m in marg)
    # algebraically equivalent to (Po-Pe)/(1-Pe), avoids zero divisions.
    den = n*n-chance
    with np.errstate(divide='ignore',invalid='ignore'):
        k = np.where((n>=min_n)&(den>0),(same*n-chance)/den,np.nan)
    np.fill_diagonal(k,np.nan)
    return k,n

def partition(weights):
    """Greedy weighted modularity agglomeration; deterministic lexicographic ties."""
    import numpy as np
    w = weights.copy()
    total = w.sum()
    size = len(w)
    labels = np.arange(size)
    groups = {i:[i] for i in range(size)}
    if total<=0:return labels, None
    # B_ij is the weighted modularity matrix divided by 2m. Merging i,j gains 2B_ij.
    degree = w.sum(axis=1)
    b = w/total - np.outer(degree,degree)/total**2
    q0 = float(np.trace(b))
    gain = b.copy()
    gain[np.tril_indices(size)] = -np.inf
    q = q0
    while True:
        maximum = float(gain.max())
        if maximum<=1e-12:break
        # Roundoff-insensitive deterministic tie selection; upper triangle.
        i,j = np.argwhere(gain >= maximum-1e-13)[0]
        q += 2*b[i,j]
        groups[i].extend(groups.pop(j))
        b[i,:] += b[j,:]
        b[:,i] += b[:,j]
        b[j,:] = 0;b[:,j] = 0
        gain[i,:] = -np.inf;gain[:,i] = -np.inf
        gain[j,:] = -np.inf;gain[:,j] = -np.inf
        for k in groups:
            if k!=i:gain[min(i,k),max(i,k)]=b[i,k]
    ordered=sorted(groups.values(),key=lambda g:(-len(g),min(g)))
    for k,g in enumerate(ordered):labels[g]=k
    # Independently recompute from original adjacency to catch merge errors.
    direct=float(((w/total-np.outer(degree,degree)/total**2)*(labels[:,None]==labels[None,:])).sum())
    assert abs(q-direct)<1e-9
    return labels,direct

def adjusted_rand(a,b):
    # Hubert-Arabie adjusted Rand, independent of arbitrary community IDs.
    n=len(a)
    if n<2:return None
    comb=lambda c:c*(c-1)/2
    joint=sum(comb(c) for c in Counter(zip(a,b)).values())
    aa=sum(comb(c) for c in Counter(a).values());bb=sum(comb(c) for c in Counter(b).values())
    expected=aa*bb/comb(n);den=(aa+bb)/2-expected
    return (joint-expected)/den if den else 1.0

def clean(v,digits=8):
    return round(float(v),digits) if math.isfinite(float(v)) else None

def jaccard(a,b):
    return len(a&b)/len(a|b) if a|b else 1.0

def community(k,n,codes,threshold):
    import numpy as np
    weights=np.where(np.isfinite(k)&(k>threshold),k,0)
    labels,q=partition(weights)
    arm=codes.index("ARM")
    peers=[codes[i] for i in range(len(codes)) if labels[i]==labels[arm] and i!=arm]
    degree=weights.sum(axis=1)
    # Store every Armenia-to-country observed edge, not just within-community edges.
    return {"labels":labels.tolist(),"modularity":clean(q) if q is not None else None,
            "groups":int(len(set(labels))),"edges":int(np.count_nonzero(weights)//2),
            "valid_pairs":int(np.count_nonzero(np.isfinite(k))//2),
            "isolates":int(np.count_nonzero(degree==0)),
            "arm_peers":peers,"arm_strength":clean(degree[arm]),
            "arm_kappa":[clean(x) for x in k[arm]],
            "arm_n":[int(x) for x in n[arm]]}

def sse(x):
    return float(((x-x.mean(axis=0))**2).sum())

def scan(x,years,min_segment=4):
    total=sse(x)
    rows=[]
    for i in range(min_segment,len(years)-min_segment+1):
        err=sse(x[:i])+sse(x[i:])
        rows.append({"year":years[i],"reduction":clean(max(0,1-err/total)) if total>1e-15 else None})
    eligible=[r for r in rows if r["reduction"] is not None]
    best=max(eligible,key=lambda r:(r["reduction"],-r["year"])) if eligible else None
    return {"best":best,"candidates":rows}

def change_series(x,years,codes,kind):
    import numpy as np
    changes=[]
    for i in range(1,len(years)):
        d=x[i]-x[i-1]
        magnitude=float(np.abs(d).sum()/2) if kind=="trade" else float(np.sqrt(np.mean(d*d)))
        changes.append({"year":years[i],"magnitude":clean(magnitude),"delta":[clean(z) for z in d]})
    scans={str(m):scan(x,years,m) for m in (3,4,5)}
    scans["omit_2025"]=scan(x[:-1],years[:-1],4)
    start=years.index(2014)
    scans["since_2014"]=scan(x[start:],years[start:],3)
    best=scans["4"]["best"]
    if best:
        i=years.index(best["year"])
        before=x[:i].mean(0);after=x[i:].mean(0)
        regime={"before":[clean(z) for z in before],"after":[clean(z) for z in after]}
    else:regime=None
    return {"codes":codes,"values":[[clean(z) for z in r] for r in x],
            "changes":changes,"scans":scans,"regime":regime}

def trade_panel(trade):
    import numpy as np
    annual=[]
    for y in YEARS:
        rows=trade["years"][str(y)]["rows"]
        table={(r[1],r[3]):r[4] for r in rows}
        world=table[("W00","X")]+table[("W00","M")]
        annual.append({c:(table[c,"X"]+table[c,"M"])/world for c in FOCAL if (c,"X") in table and (c,"M") in table})
    codes=sorted(set.intersection(*(set(a) for a in annual)))
    x=np.array([[a[c] for c in codes] for a in annual])
    assert np.all(x.sum(axis=1)<=1+1e-9)
    return codes+["REST"],np.column_stack((x,1-x.sum(axis=1)))

def compile_report(votes,trade):
    import numpy as np
    codes=votes["country_codes"]
    blocks=[[r for r in votes["ballots"] if int(r[0][:4])==y] for y in YEARS]
    titles=matched_titles(blocks)
    matched=[[r for r in rows if normalize(r[3]) in titles] for rows in blocks]
    broad=[voting_matrix(b) for b in blocks]
    fixed=[voting_matrix(b) for b in matched]
    # Same stable country set in every year and both designs. Fixed membership
    # reduces changing graph composition; excludes weakly observed countries.
    keep=np.ones(len(codes),dtype=bool)
    for m in broad+fixed:keep &= np.isin(m,list("YNA")).mean(axis=0)>=.8
    cohort=[c for c,ok in zip(codes,keep) if ok]
    assert "ARM" in cohort and len(cohort)>80
    arm=codes.index("ARM")
    ks=[];ms=[];networks=[]
    for y,b,f in zip(YEARS,broad,fixed):
        k,n=pairwise(b,20);m,t=pairwise(f,15)
        ks.append(k[arm]);ms.append(m[arm])
        sub=np.ix_(keep,keep)
        modes={"broad":community(k[sub],n[sub],cohort,0),"strict":community(k[sub],n[sub],cohort,.15),"matched":community(m[sub],t[sub],cohort,0)}
        for name,obj in modes.items():
            obj["previous_ari"]=clean(adjusted_rand(networks[-1]["modes"][name]["labels"],obj["labels"])) if networks else None
            obj["previous_arm_overlap"]=clean(jaccard(set(networks[-1]["modes"][name]["arm_peers"]),set(obj["arm_peers"]))) if networks else None
        networks.append({"year":y,"ballots":len(b),"matched_ballots":len(f),"modes":modes,
                         "threshold_ari":clean(adjusted_rand(modes["broad"]["labels"],modes["strict"]["labels"])),
                         "agenda_ari":clean(adjusted_rand(modes["broad"]["labels"],modes["matched"]["labels"])),
                         "threshold_arm_overlap":clean(jaccard(set(modes["broad"]["arm_peers"]),set(modes["strict"]["arm_peers"]))),
                         "agenda_arm_overlap":clean(jaccard(set(modes["broad"]["arm_peers"]),set(modes["matched"]["arm_peers"])))})
    ks=np.array(ks);ms=np.array(ms)
    # Same focal pairs in every year and both voting designs; no imputed gaps.
    indices=[codes.index(c) for c in FOCAL if np.isfinite(ks[:,codes.index(c)]).all() and np.isfinite(ms[:,codes.index(c)]).all()]
    v_codes=[codes[i] for i in indices]
    t_codes,tx=trade_panel(trade)
    return {"schema":SCHEMA,"years":YEARS,"source_hashes":{"un_votes":sha(VOTE_PATH),"trade":sha(TRADE_PATH)},
            "countries":{c:votes["country_names"][c] for c in sorted(set(cohort+FOCAL)) if c in votes["country_names"]},
            "cohort":cohort,"titles":titles,
            "title_records":{str(y):[[titles.index(normalize(r[3])),r[2],r[1],r[5][arm]] for r in rows] for y,rows in zip(YEARS,matched)},
            "networks":networks,
            "series":{"trade":change_series(tx,YEARS,t_codes,"trade"),
                      "broad":change_series(ks[:,indices],YEARS,v_codes,"vote"),
                      "matched":change_series(ms[:,indices],YEARS,v_codes,"vote")}}

def verify(p):
    assert p["schema"]==SCHEMA and p["years"]==YEARS
    assert p["source_hashes"]=={"un_votes":sha(VOTE_PATH),"trade":sha(TRADE_PATH)}, "Regenerate regimes on source change"
    assert p["cohort"]==sorted(set(p["cohort"])) and "ARM" in p["cohort"]
    assert len(p["titles"])==len(set(p["titles"]))>=15
    assert [r["year"] for r in p["networks"]]==YEARS
    arm=p["cohort"].index("ARM")
    for r in p["networks"]:
        assert r["matched_ballots"]==len(p["titles"])
        refs=p["title_records"][str(r["year"])]
        assert sorted(x[0] for x in refs)==list(range(len(p["titles"])))
        assert all(x[1].isdigit() and x[2].startswith("A/") and x[3] in "YNAX" for x in refs)
        for k,m in r["modes"].items():
            labels=m["labels"]
            assert len(labels)==len(p["cohort"])==len(m["arm_kappa"])==len(m["arm_n"])
            assert m["groups"]==len(set(labels))
            assert m["arm_peers"]==[c for i,c in enumerate(p["cohort"]) if i!=arm and labels[i]==labels[arm]]
            assert all(v is None or -1<=v<=1 for v in m["arm_kappa"])
            assert m["edges"]<=m["valid_pairs"]<=len(labels)*(len(labels)-1)//2
    assert p["series"]["broad"]["codes"]==p["series"]["matched"]["codes"]
    for k,s in p["series"].items():
        assert len(s["values"])==len(YEARS) and all(len(r)==len(s["codes"]) for r in s["values"])
        assert all(math.isfinite(v) for row in s["values"] for v in row)
        if k=="trade":assert all(abs(sum(row)-1)<1e-6 and min(row)>=0 for row in s["values"])
    return True

def read(path=OUTPUT):
    return json.loads(gzip.decompress(Path(path).read_bytes()))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--verify",action="store_true")
    args=parser.parse_args()
    p=compile_report(read_votes(VOTE_PATH),read_trade(TRADE_PATH));verify(p)
    if args.verify:
        assert read()==p,"Frozen regime output differs from deterministic recomputation"
    else:OUTPUT.write_bytes(gzip.compress(json.dumps(p,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode(),mtime=0))
    print("Fixed cohort",len(p["cohort"]),"; matched titles",len(p["titles"]))
    for k,s in p["series"].items():print(k,len(s["codes"]),s["scans"]["4"]["best"],"largest adjacent",max(s["changes"],key=lambda r:r["magnitude"])["year"])
if __name__=="__main__":main()
