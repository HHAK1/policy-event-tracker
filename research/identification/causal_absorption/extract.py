"""Extract the sufficient input from the archived UNIDO workflow artifact."""
import sys, hashlib
from pathlib import Path
import pandas as pd
p=Path(__file__).resolve().parent
src=Path(sys.argv[1])
d=pd.read_csv(src,dtype={'industry':str,'variable':str})
d=d[(d.dataset=='INDSTAT/3') & d.combined.isna() & d.industry.str.fullmatch(r'\d{2}') & d.year.between(2017,2023) & d.variable.isin(['01','04','14','20','21'])].copy()
d['exporter']=d.country.map({'ARM':51,'GEO':268,'MDA':498,'KAZ':398,'KGZ':417,'SRB':688,'MKD':807})
d=d[d.exporter.notna()].copy();d.exporter=d.exporter.astype(int)
d['outcome']=d.variable.map({'01':'establishments','04':'employment','14':'output_usd','20':'value_added_usd','21':'capital_formation_usd'})
d['v']=d.value.where(d.variable.isin(['01','04']),d.usd)
d=d[d.v.gt(0)]
keys=['exporter','industry','year','outcome']
conflict=d.groupby(keys).v.transform('nunique')>1
d.loc[conflict,keys+['v']].sort_values(keys).to_csv(p/'conflicts.csv',index=False)
d=d[~conflict].drop_duplicates(keys)
assert not d.duplicated(keys).any()
d[keys+['v']].sort_values(keys).to_csv(p/'industrial_input.csv',index=False)
print('source sha256',hashlib.sha256(src.read_bytes()).hexdigest(),'rows',len(d),'conflicting rows',conflict.sum())
