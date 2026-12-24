"""Supply the locally validated tariff baseline; do not impute missing network exposure."""
import argparse,csv,collections,math
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('baseline',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
def read(path,key):
    with path.open() as f:
        rows=list(csv.DictReader(f))
    d={r[key].zfill(6):r for r in rows}
    assert len(d)==len(rows),path
    return d
b=read(a.baseline,'ProductCode')
n=read(Path(__file__).parent/'baseline_network.csv','hs2017')
assert len(b)==3857
fields=['baseline_value_thousand_usd','destinations','hhi','effective_destinations','eu_share','russia_share','non_eu_hhi']
counts=collections.Counter()
with a.output.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['hs2017','group','margin_pp','network_observed']+fields)
    w.writeheader()
    for k,r in sorted(b.items()):
        s=n.get(k)
        counts[r['status'],bool(s)]+=1
        if s:
            assert 0<=float(s['hhi'])<=1 and 0<=float(s['eu_share'])<=1
        w.writerow(dict(hs2017=k,group=r['status'],margin_pp=r['margin_pp'],network_observed=int(s is not None),**{c:s[c] if s else '' for c in fields}))
for k,v in sorted(counts.items()):print(k,v)
# Missing baseline network is not zero concentration. Use pre-existing exporters
# for network heterogeneity; report attrition separately by treatment group.
# Annual BACI outcomes remain HS2017 throughout; no post-2022 remapping needed.
