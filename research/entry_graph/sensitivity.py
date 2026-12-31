"""Exploratory post-primary robustness: nonlinear classifier and graph-only heuristics."""
from pathlib import Path
import pandas as pd,numpy as np,json
from sklearn.ensemble import HistGradientBoostingClassifier
P=Path(__file__).resolve().parent
# Load definitions without rerunning the primary study.
ns={'__file__':str(P/'analyze.py')}
exec((P/'analyze.py').read_text().split('audit=[];results=[];boots=[];top=[];main_events=None')[0],ns)
build,BASE,GRAPH,metrics=ns['build'],ns['BASE'],ns['GRAPH'],ns['metrics']
f,_,_=build(10,'all');train=f[f.year<=2021];out=[]
for mode,cols in [('nonlinear_baseline',BASE),('nonlinear_graph',BASE+GRAPH)]:
 clf=HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,min_samples_leaf=100,l2_regularization=1,learning_rate=.1,early_stopping=False,random_state=0)
 clf.fit(np.log1p(train[cols].to_numpy(float)),train.entry)
 for year in [2022,2023,2024]:
  q=f[f.year==year];p=clf.predict_proba(np.log1p(q[cols].to_numpy(float)))[:,1];out.append(dict(year=year,model=mode,**metrics(q.entry.to_numpy(),p),mean_probability=float(p.mean())))
for year in [2022,2023,2024]:
 q=f[f.year==year];a=q.entry.to_numpy()
 for name,s in [('raw_three_hop',q.paths),('resource_three_hop',q.resource),('cosine_three_hop',q.cosine),('degree_product',q.p_degree*q.d_degree)]:
  from sklearn.metrics import average_precision_score,roc_auc_score
  o=np.argsort(-s.to_numpy(),kind='stable')
  out.append(dict(year=year,model=name,n=len(q),events=int(a.sum()),ap=float(average_precision_score(a,s)),auc=float(roc_auc_score(a,s)),top100_hits=int(a[o[:100]].sum())))
j=json.loads((P/'dashboard.json').read_text());j['nonlinear_sensitivity']=out;(P/'dashboard.json').write_text(json.dumps(j,indent=2,allow_nan=False));pd.DataFrame(out).to_csv(P/'nonlinear_sensitivity.csv',index=False);print(pd.DataFrame(out)[['year','model','ap','auc','top100_hits']].to_string(index=False))
