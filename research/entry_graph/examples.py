"""Reproducible retrospective examples, chosen by score not by subsequent trade value."""
from pathlib import Path
import pandas as pd,json,hashlib
P=Path(__file__).resolve().parent;r=P/'raw';d=json.loads((P/'dashboard.json').read_text())
products=pd.read_csv(r/'product_codes_HS17_V202601.csv',dtype={'code':str}).set_index('code').description
countries=pd.read_csv(r/'country_codes_V202601.csv').set_index('country_code').country_name
examples=[]
for y in [2023,2024]:
 prior=pd.concat([pd.read_csv(r/f'BACI_HS17_Y{a}_V202601_ARM.csv.gz',dtype={'k':str}) for a in [y-2,y-1]])
 prior.k=prior.k.str.zfill(6);edges=set(prior.loc[prior.v>=10,['k','j']].itertuples(index=False,name=None))
 byp={};byd={}
 for p,j in edges:byp.setdefault(p,set()).add(j);byd.setdefault(j,set()).add(p)
 for outcome in [True,False]:
  for q in [a for a in d['top_examples'] if a['year']==y and a['entered']==outcome]:
   p,j=q['hs'],q['destination'];paths=sorted([(j1,p2) for j1 in byp.get(p,set()) for p2 in byd.get(j1,set()) if p2!=p and j in byp.get(p2,set())])
   if not paths:continue
   j1,p2=paths[0];examples.append(dict(**q,product=products.get(p,p),country=countries.get(j,str(j)),intermediate_destination=int(j1),intermediate_country=countries.get(j1,str(j1)),intermediate_hs=p2,intermediate_product=products.get(p2,p2),path_count=len(paths)))
   break
d['graph_examples']=examples;d['top_graph_calibration']=[dict(year=y,mean_predicted=sum(r['predicted'] for r in d['top_examples'] if r['year']==y)/100,observed_rate=sum(r['entered'] for r in d['top_examples'] if r['year']==y)/100) for y in [2023,2024]]
d['source_sha256'].update({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in r.iterdir() if f.is_file()})
(P/'dashboard.json').write_text(json.dumps(d,indent=2,allow_nan=False));print(json.dumps(examples,indent=2));print(d['top_graph_calibration'])
