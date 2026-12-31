"""Fixed-preperiod universe, full BACI annual scans; exploratory, not causal."""
from pathlib import Path
import pandas as pd, numpy as np, json, hashlib
from scipy.stats import t
P=Path(__file__).resolve().parent
R=P.parent
F=R/'demand_inputs'
X=R/'productive_conversion/results'
U=R/'domestic_acquisition/UN_HS2017_HS1992.xlsx'
sources=[U,X/'hs_nace_crosswalk.csv',X/'armstat_panel.csv']+[F/f'exports_{y}.csv.gz' for y in [2015,2016]]
c=pd.read_excel(U,sheet_name=0,dtype=str).rename(columns={'From HS 2017':'hs17','To HS 1992':'hs92'})
c=c[c.hs17.str.fullmatch(r'\d{6}',na=False)&c.hs92.str.fullmatch(r'\d{6}',na=False)].drop_duplicates()
assert c.hs17.is_unique
m=pd.read_csv(X/'hs_nace_crosswalk.csv',dtype=str).rename(columns={'hs':'hs17'})
def consensus(s): return s.iloc[0] if s.notna().all() and s.nunique()==1 else None
division=c.merge(m[['hs17','division']],on='hs17',how='left').groupby('hs92').division.agg(consensus).dropna()
division=division[division.isin([f'{i:02}' for i in [7,8,9,*range(10,33)]])]
# Alternative mapping uses strictly one-to-one correlation, not merely a conversion table singleton.
corr=pd.read_excel(U,sheet_name=1,header=1,dtype=str).iloc[:,:2];corr.columns=['hs17','hs92']
corr=corr[corr.hs17.str.fullmatch(r'\d{6}',na=False)&corr.hs92.str.fullmatch(r'\d{6}',na=False)].drop_duplicates()
strict=corr[corr.groupby('hs17').hs92.transform('size').eq(1)&corr.groupby('hs92').hs17.transform('size').eq(1)]
strict=strict.merge(c,on=['hs17','hs92']).merge(m[['hs17','division']],on='hs17').set_index('hs92').division.dropna()
strict=strict[strict.isin(division.unique())]
b=pd.concat([pd.read_csv(F/f'exports_{y}.csv.gz',dtype={'hs1992':str}) for y in [2015,2016]])
b=b[b.exporter==51].groupby(['hs1992','destination'],as_index=False).value_thousand_usd.sum().rename(columns={'hs1992':'hs92','value_thousand_usd':'mass'})
b.hs92=b.hs92.str.zfill(6)
p=pd.read_csv(X/'armstat_panel.csv',dtype={'nace':str}).rename(columns={'nace':'division'})
p=p[p.division.str.fullmatch(r'\d{2}')].set_index(['division','year'])

EX=[51,268,498,688,807,398,417]
b=b[~b.destination.isin(EX)&(b.mass>0)].copy()
b=b.merge(division.rename('consensus'),on='hs92',how='left',validate='many_to_one').merge(strict.rename('strict'),on='hs92',how='left',validate='many_to_one')
b.to_csv(P/'raw/baseline.csv.gz',index=False,compression={'method':'gzip','mtime':0})
p[['index','jobs']].reset_index().to_csv(P/'raw/industrial.csv',index=False)
(P/'raw/input_provenance.json').write_text(json.dumps({str(s.relative_to(R)):hashlib.sha256(s.read_bytes()).hexdigest() for s in sources},indent=2))
