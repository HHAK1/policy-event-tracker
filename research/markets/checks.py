"""Frozen regression checks plus independent recomputation of the graph distances."""
import json,sys,csv,itertools,math
from pathlib import Path
from measure import EU,parse,change
from mirror import codes
root,out=map(Path,sys.argv[1:3])
def read(k):return list(csv.DictReader((out/(k+'.csv')).open()))
assert len(read('sources'))==54 and sum(int(x['rows']) for x in read('sources'))>500
assert len(read('changes'))==18
assert len(read('tariffs'))==28
assert {x['hs6']:float(x['conventional_percent']) for x in read('tariffs')}=={'760711':7.5,'760719':7.5,'260300':0,'720270':2.7,'620342':12}
s=read('network')
for row in s:
    p,y=row['hs6'],int(row['year'])
    a=json.loads((root/f'{p}-{y}.json').read_bytes())['data']
    e=json.loads((root/f'{p}-eu27.json').read_bytes())
    am={k:sum(r['netWgt'] for r in a if r['partnerISO']==k) for k in sorted(EU)}
    eu={codes[k]:e['value'].get(str(j*9+y-2017),0)*100 for k,j in e['dimension']['reporter']['category']['index'].items() if k!='EU27_2020'}
    assert len(eu)==27
    gap={k:am[k]/sum(am.values())-eu[k]/sum(eu.values()) for k in am}
    assert math.isclose(sum(max(0,x) for x in gap.values()),float(row['allocation_tv']),abs_tol=1e-8)
    def distance(i,j):
        return (sum(abs(v) for k,v in gap.items() if k not in (i,j))+abs(gap[i]+gap[j]))/2
    pairs=[distance(i,j) for i,j in itertools.combinations(gap,2)]
    assert len(pairs)==351 and math.isclose(min(pairs),float(row['minimum_pair_tv']),abs_tol=1e-8)
    assert math.isclose(distance('BEL','DEU'),float(row['be_de_tv']),abs_tol=1e-8)
assert len([r for r in s if r['hs6']=='760711'])==9
assert len([r for r in s if r['hs6']=='720270'])==8
assert all(0<=float(x['hhi_low'])<=float(x['hhi_high'])<=1.00001 for x in read('annual'))
body=(root/'760711-2025.json').read_bytes()
d=json.loads(body);d['data'].append(d['data'][1]);d['count']+=1
try:parse(json.dumps(d),'760711',2025)
except AssertionError:pass
else:raise AssertionError('duplicate accepted')
a=parse(body,'760711',2025);assert change(a,a)['tv_high']==0
print('PASS: grid, CN8 schedules, duplicate rejection, concentration bounds, identical networks, independent TV and 351 pair checks per usable comparison')
for r in s:
    lanes=[l for l in read('lanes') if (l['hs6'],l['year'])==(r['hs6'],r['year'])]
    assert len({l['country'] for l in lanes})==len(lanes)
    for field in ('am_share','eu_share'):
        assert math.isclose(sum(float(l[field] or 0) for l in lanes),1)
    assert math.isclose(sum(float(l['tv_contribution']) for l in lanes),float(r['allocation_tv']),abs_tol=1e-8)
print('PASS: country contributions and normalized shares')
