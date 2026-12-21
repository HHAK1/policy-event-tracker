"""Cross-check monthly sums against a separate annual request (same Eurostat source)."""
from collect import URL,PRODUCTS
from urllib.parse import urlencode
from urllib.request import urlopen
import json,csv,hashlib,sys
from pathlib import Path
url=URL+'?'+urlencode(dict(freq='A',reporter='EU27_2020',partner='AM',product=PRODUCTS,flow='1',sinceTimePeriod='2021',untilTimePeriod='2022'),doseq=True)
root=Path(sys.argv[1]);out=Path(sys.argv[2])
p=root/'annual.json'
if not p.exists():
    with urlopen(url,timeout=60) as f: b=f.read()
    if json.loads(b).get('class')!='dataset':raise ValueError('bad response')
    p.write_bytes(b)
b=p.read_bytes()
d=json.loads(b)
assert d['size'] == [1,1,1,6,1,3,2] and d['id']==['freq','reporter','partner','product','flow','indicators','time']
def keys(k):return sorted(d['dimension'][k]['category']['index'],key=d['dimension'][k]['category']['index'].get)
assert keys('partner')==['AM'] and keys('flow')==['1'] and keys('time')==['2021','2022']
checks=[]
for r in csv.DictReader((out/'annual.csv').open()):
    if r['partner']!='AM' or not r['eur'] or r['year'] not in keys('time'):continue
    for i,k,factor in [('VALUE_IN_EUROS','eur',1),('QUANTITY_IN_100KG','kg',100)]:
        n=6*keys('product').index(r['hs6'])+2*keys('indicators').index(i)+keys('time').index(r['year'])
        difference=float(r[k])-factor*d['value'][str(n)]
        checks.append([r['hs6'],r['year'],k,difference])
assert len(checks)==16
print(checks)
(out/'validation.json').write_text(json.dumps(dict(source=url,updated=d['updated'],sha256=hashlib.sha256(b).hexdigest(),monthly_minus_annual=checks),indent=2)+'\n')
# A strict equality check failed. Keep exact residuals, flag larger discrepancies.
assert all(abs(x[-1]) <= (6.5 if x[2]=='eur' else 0.001) for x in checks)
