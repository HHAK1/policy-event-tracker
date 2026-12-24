import pandas as pd,numpy as np
from pathlib import Path
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('trade',type=Path)
parser.add_argument('tariff_network',type=Path)
parser.add_argument('output',type=Path)
args=parser.parse_args()
p=args.output
p.mkdir(parents=True,exist_ok=True)
a=pd.read_csv(args.trade,dtype={'hs2017':str}); b=pd.read_csv(args.tariff_network,dtype={'ProductCode':str})
assert not a.duplicated(['year','hs2017','destination']).any()
a=a.merge(b[['ProductCode','status','margin_pp']],left_on='hs2017',right_on='ProductCode',validate='many_to_one'); a=a[a.hs2017.isin(a.loc[a.year<=2019,'hs2017'])].copy()
a['region']=np.select([a.eu27.eq(1),a.destination.eq(643),a.destination.isin([112,398,417])],['EU','Russia','Other EAEU'],'Other')
a['period']=np.select([a.year<=2019,a.year<=2021],['baseline','anticipation'],'post'); a['annualized']=a.value_thousand_usd/a.period.map({'baseline':3,'anticipation':2,'post':2})/1000
s=a.groupby(['status','period','region']).annualized.sum().unstack(fill_value=0); s['total']=s.sum(axis=1); s['russia_share']=s.Russia/s.total; s['eu_share']=s.EU/s.total; s.to_csv(p/'gsp_diversion_summary.csv'); print(s.to_string())
c=a.groupby(['status','year','destination']).value_thousand_usd.sum(); w=c/c.groupby(level=[0,1]).transform('sum'); h=w.pow(2).groupby(level=[0,1]).sum(); print(h); h.rename('hhi').to_csv(p/'gsp_diversion_hhi.csv')
