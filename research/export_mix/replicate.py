"""Reproduce the 2024–25 export share sensitivity note. Python 3, stdlib."""
import csv, gzip, hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/sector_trade.json.gz'
OUT = ROOT / 'site/export-sensitivity.csv'

def panel(data, year):
    block = data['raw'][str(year)]['AG2']
    assert block['status'] == 'retained'
    rows = [r for r in block['rows'] if r[4]=='X' and r[1] in (0,643)]
    assert {r[6] for r in rows} == {'H6'}
    vals = {(r[0],r[1]): r[5] for r in rows}
    assert len(vals)==len(rows)
    total = next(t for t in data['aggregate']['X'] if t['year']==year)
    w,r = total['world'], total['russia']
    result = {'all':100*r/w}
    for c,p in vals:
        if p!=0 or (c,643) not in vals: continue
        a,b = vals[c,0],vals[c,643]
        assert 0<=b<=a<w and 0<=r-b<=w-a
        result['HS'+c] = 100*(r-b)/(w-a)
    assert abs(result['HS71']-100*total['rest_russia_share'])<1e-8
    return result

def run():
    buf=DATA.read_bytes()
    assert hashlib.sha256(buf).hexdigest()=='0f92751a598f3366bc626d23daa8bfd31f685b13ac79f5413b28c5145077e6b7'
    data=json.loads(gzip.decompress(buf))
    a,b=[panel(data,y) for y in (2024,2025)]
    rows=[(k,a[k],b[k],b[k]-a[k]) for k in sorted(a.keys() & b.keys())]
    assert len(rows)>1
    with OUT.open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['excluded_chapter','share_2024_pct','share_2025_pct','change_pp'])
        writer.writerows([[k,*[f'{v:.8f}' for v in x]] for k,*x in rows])
    print(len(rows)-1,'eligible chapters')
    print([x for x in rows if x[-1]<=0 or x[0]=='all'])
    print('other omissions',min(x[-1] for x in rows if x[0] not in ('all','HS71')),max(x[-1] for x in rows if x[0] not in ('all','HS71')))
if __name__=='__main__': run()
