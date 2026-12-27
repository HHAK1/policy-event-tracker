"""Aggregate existing tracked BACI files; optional directory override for local staging."""
from pathlib import Path
import pandas as pd,sys,hashlib
P=Path(__file__).resolve().parent
R=P.parent; folder=Path(sys.argv[1]) if len(sys.argv)>1 else R/'long_baci'
mapping=Path(sys.argv[2]) if len(sys.argv)>2 else R/'concordance_applied/I3_mapping.csv'
m=pd.read_csv(mapping,dtype=str);m['industry']=m.category.str[:2]
a=pd.read_csv(R/'statutory_industrial/exposure.csv',dtype={'industry':str})
rows=[];audit=[]
for y in [2019,2021,2023]:
    f=folder/f'exports_{y}.csv.gz';d=pd.read_csv(f,dtype={'hs1992':str})
    d=d[d.exporter.isin(a.exporter)].copy();d['hs1992']=d.hs1992.str.zfill(6)
    q=d.merge(m[['hs','industry']],left_on='hs1992',right_on='hs',validate='many_to_one')
    audit.append(dict(year=y,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),trade_total=d.value_thousand_usd.sum(),mapped=q.value_thousand_usd.sum(),exporters=q.exporter.nunique()))
    q['russia']=q.value_thousand_usd.where(q.destination==643,0)
    g=q.groupby(['exporter','industry'])[['russia','value_thousand_usd']].sum().reset_index().rename(columns={'value_thousand_usd':'total'})
    g['other']=g.total-g.russia;g['year']=y;rows.append(g)
pd.concat(rows).sort_values(['exporter','industry','year']).to_csv(P/'trade_input.csv',index=False)
pd.DataFrame(audit).to_csv(P/'trade_input_audit.csv',index=False)
