"""Frozen-vintage regression and numerical checks. Run after all five scripts."""
from pathlib import Path
import csv,sys,json
import numpy as np
from benchmark import simplex,fit
out=Path(sys.argv[1])
def read(name):return list(csv.DictReader((out/(name+'.csv')).open()))
m=read('monthly')
assert len(m)==len(set((x['partner'],x['hs6'],x['month']) for x in m))==2592
assert sum(float(x['eur'] or 0)>0 and float(x['kg'] or 0)>0 for x in m)==1222
a=read('annual')
assert len(a)==216
assert all(bool(x['eur'])==(x['paired_positive_months']=='12') for x in a)
base={(x['month'],x['eur'],x['kg']) for x in m if x['partner']=='AM' and x['hs6']=='760711'}
assert len(base)==108 and base=={(x['month'],x['eur'],x['kg']) for x in read('foil_monthly') if x['partner']=='AM'}
checks=json.loads((out/'validation.json').read_text())['monthly_minus_annual']
assert len(checks)==16 and max(abs(r[3]) for r in checks)==2
assert np.allclose(simplex(np.array([2.,-1.,0.])),[1,0,0])
assert np.allclose(fit(np.eye(2),np.array([.3,.7]),0),[.3,.7])
r=read('holdout')
assert len(r)==36 and sum(x['target']=='AM' for x in r)==3
assert all(float(x['weighted_rmse'])>float(x['mean_rmse']) for x in r if x['target']=='AM')
for name in ['annual.csv','sources.json','foil_coverage.csv','foil_source.json','validation.json']:
    assert (out/name).read_bytes()==(Path(__file__).parent/'results'/name).read_bytes(),name
for p,expected in {'760711':[59.35,22.83,29.74],'720270':[27.13,-11.55,43.72],'220421':[-17.70,-15.92,-2.12],'620342':[14.66,-3.95,19.38]}.items():
    x,y=[i for i in a if i['partner']=='AM' and i['hs6']==p and i['year'] in ('2021','2022')]
    assert [round(100*(float(y[k])/float(x[k])-1),2) for k in ('eur','kg','eur_per_kg')]==expected
print('PASS: grid, coverage, overlapping samples, annual residuals, simplex, holdout, source hashes and published changes')
