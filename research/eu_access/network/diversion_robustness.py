import pandas as pd
from pathlib import Path
import argparse
q=argparse.ArgumentParser()
q.add_argument('trade'); q.add_argument('tariff_network'); q.add_argument('output')
args=q.parse_args()
a=pd.read_csv(args.trade,dtype={'hs2017':str}); b=pd.read_csv(args.tariff_network,dtype={'ProductCode':str})
assert not a.duplicated(['year','hs2017','destination']).any()
a=a.merge(b[['ProductCode','status']],left_on='hs2017',right_on='ProductCode',validate='many_to_one'); a=a[a.hs2017.isin(a.loc[a.year<=2019,'hs2017'])].copy()
a['hs2']=a.hs2017.str[:2]; a['russia']=a.destination.eq(643)*a.value_thousand_usd
a['period']=a.year.map(lambda y:'pre' if y<=2019 else 'post' if y>=2022 else 'anticipation')
old=a.loc[a.year<=2019,['hs2017','destination']].drop_duplicates().assign(existing=True); a=a.merge(old,how='left',on=['hs2017','destination']); a['existing']=a.existing.eq(True)
rows=[]
for name,d in [('all',a),('exclude_HS71',a[a.hs2!='71']),('exclude_HS71_26_74',a[~a.hs2.isin(['71','26','74'])]),('existing_links',a[a.existing]),('exclude_HS71_existing',a[(a.hs2!='71')&a.existing])]:
 for status,g in d.groupby('status'):
  s=g.groupby('period')[['value_thousand_usd','russia']].sum(); pre=s.loc['pre']; post=s.loc['post']; rows.append(dict(sample=name,status=status,pre_russia_share=pre.russia/pre.value_thousand_usd,post_russia_share=post.russia/post.value_thousand_usd,share_change=post.russia/post.value_thousand_usd-pre.russia/pre.value_thousand_usd,annual_export_growth=post.value_thousand_usd/2/(pre.value_thousand_usd/3)-1))
r=pd.DataFrame(rows); r.to_csv(args.output,index=False); print(r.to_string(index=False)); print('DID',r.pivot(index='sample',columns='status',values='share_change').eval('treated-zero_mfn_control'))
