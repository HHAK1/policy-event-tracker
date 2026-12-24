"""Run with licensed harmonized baseline supplied locally; never impute absent trade."""
import argparse,csv,gzip,collections,json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--baseline',type=Path,required=True)
p.add_argument('--trade',type=Path,default=Path(__file__).parent/'trade_panel/monthly_hs6.csv.gz')
p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
with a.baseline.open() as f: base=list(csv.DictReader(f))
assert len(base)==3857
def code(s):
    s=str(s).strip()
    assert s.isdigit() and len(s)<=6,s
    return s.zfill(6)
maps={}
for version,col in [('HS2017','ProductCode'),('HS2022','hs2022')]:
    maps[version]={code(r[col]):r for r in base}
    assert len(maps[version])==len(base)
months=[f'{y}-{m:02}' for y in range(2017,2026) for m in range(1,13)]
observed={};counts=collections.Counter()
with gzip.open(a.trade,'rt') as f:
    for r in csv.DictReader(f):
        t=r['month'];v=r['hs_version'];h=code(r['hs6'])
        assert t in months and v==('HS2017' if t<'2022-01' else 'HS2022')
        b=maps[v].get(h)
        if b is None:continue
        k=(code(b['ProductCode']),t)
        assert k not in observed,k
        observed[k]=r
        counts[t,b['status']]+=1
a.out.mkdir(parents=True,exist_ok=True)
with gzip.open(a.out/'regression_panel.csv.gz','wt',newline='') as f:
    w=csv.writer(f);w.writerow(['hs2017','hs2022','month','group','margin_pp','value_eur','observed','flagged_cells','period'])
    for b in base:
        h=code(b['ProductCode'])
        for t in months:
            r=observed.get((h,t))
            w.writerow([h,code(b['hs2022']),t,b['status'],b['margin_pp'],r['value_eur'] if r else '',int(r is not None),r['flagged_cells'] if r else '', 'baseline' if t<'2020-09' else 'anticipation' if t<'2022-01' else 'post'])
with (a.out/'coverage.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['month','group','observed','candidate','absent'])
    groups=collections.Counter(b['status'] for b in base)
    for t in months:
        for g,n in sorted(groups.items()):w.writerow([t,g,counts[t,g],n,n-counts[t,g]])
print(json.dumps({'candidate_rows':len(base)*len(months),'observed_matched':len(observed),'absent_unclassified':len(base)*len(months)-len(observed)},indent=2))
