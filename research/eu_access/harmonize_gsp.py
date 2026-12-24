import csv,gzip,json,collections,openpyxl,sys
from pathlib import Path
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
w=openpyxl.load_workbook(root/'HS2022toHS2017ConversionAndCorrelationTables.xlsx',read_only=True,data_only=True)
old=collections.defaultdict(set);new=collections.defaultdict(set);one=set()
for a,b,r in list(w.worksheets[1].values)[2:]:
    old[b].add(a);new[a].add(b)
    if r=='1:1':one.add((b,a))
x=json.load(gzip.open(root/'2022_000_aveestimated.json.gz'));s=x['structure'];dims=s['dimensions']['series'];attrs=s['attributes']['observation'];di=next(i for i,d in enumerate(dims) if d['id']=='PRODUCTCODE');rates={}
# This WITS response serializes product at key index 2, not dimension index 3.
for key,series in x['dataSets'][0]['series'].items():
    p=dims[di]['values'][int(key.split(':')[2])]['id'];o=series['observations']['0'];a={d['id']:d['values'][o[i+1]]['id'] if o[i+1] is not None else None for i,d in enumerate(attrs)}
    n=int(a['TOTALNOOFLINES'] or -1);na=int(a['NBR_NA_LINES'] or -1);m=int(a['NBR_MFN_LINES'] or -1)
    if p in rates: raise ValueError('Duplicate product '+p)
    rates[p]=(o[0],n>0 and na==0 and m==n and o[0]==0 and a['MIN_RATE']=='0' and a['MAX_RATE']=='0')
assert len(rates)==5613
rows=[]
for r in csv.DictReader(open(root/'gsp_2019_comparison_panel.csv')):
    p=r['ProductCode'];g=r['status'];targets=old[p];q=next(iter(targets)) if len(targets)==1 else '';valid=bool(q and len(new[q])==1 and (p,q) in one);v=rates.get(q);status='unclassified' if g=='unclassified' else 'ambiguous_or_missing_mapping' if not valid else 'control_fails_2022' if g=='zero_mfn_control' and not (v and v[1]) else 'retained'
    rows.append(dict(**r,hs2022=q if valid else '',mapping_verified=valid,mfn_2022=v[0] if v else '',harmonization_status=status))
for name,rr in [('gsp_harmonization_audit.csv',rows),('gsp_harmonized_baseline.csv',[r for r in rows if r['harmonization_status']=='retained'])]:
    with open(root/name,'w') as f:
        z=csv.DictWriter(f,fieldnames=rows[0]);z.writeheader();z.writerows(rr)
print(collections.Counter((r['status'],r['harmonization_status']) for r in rows))
# Verified local run: 2841 treated, 1016 controls retained; 27 changed codes.
