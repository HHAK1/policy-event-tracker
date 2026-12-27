"""Reproduce the domestic scale and follow-up diagnostics using archived trade and industrial data."""
import csv,gzip,json,math,hashlib
from pathlib import Path
from collections import defaultdict
P=Path(__file__).resolve().parent
I=P.parent
R=P.parents[2]
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def write(name,rows):
    with (P/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def num(x):return float(x) if x not in ('',None) else None
def pct(x,y):return (x/y-1)*100 if x is not None and y is not None and y>0 else None
p=R/'data/sector_trade.json.gz'
if not p.exists():p=P/'sector_trade.json.gz'
raw=p.read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='d109c5cb51aa74303090606dbb056e90764aba24'
j=json.loads(gzip.decompress(raw))
trade={}
for y in j['years']:
    r=j['raw'][str(y)]['AG2'];assert r['status']=='retained'
    for row in r['rows']:
        h,partner,iso,name,flow,value,classification,*_=row
        if h in ['84','85','87','90'] and partner in [0,643] and flow=='X':
            assert (y,h,partner) not in trade
            trade[y,h,partner]=(value,classification)
assert all((y,h,p) in trade for y in range(2019,2026) for h in ['84','85','87','90'] for p in (0,643))
tradecsv=[dict(year=y,hs2=h,partner=p,exports_usd=x,classification=c) for (y,h,p),(x,c) in sorted(trade.items())]
write('comtrade_subset.csv',tradecsv)
idx={}
for r in read(I/'armstat_recovery/priority_industry_indices.csv'):
    lab=r['types of economic activity according to the five-digit classification_label']
    if lab[:2] in ['26','27','28','29','30','32'] and lab[2:3]==' ':
        k=(int(r['years_label']),lab[:2]);assert k not in idx;idx[k]=num(r['numeric'])
book={(int(r['year']),r['division']):r for r in read(P/'armstat_yearbook.csv')}
early={r['division']:r for r in read(P/'armstat_2025_early_release.csv')}
fx={int(r['year']):float(r['amd_per_usd']) for r in read(P/'fx.csv')}
u={(r['industry'],r['variable']):r for r in read(I/'unido_panel/armenia_growth.csv')}
def scale(a,b,h):
    vals=[idx.get((y,h)) for y in range(a+1,b+1)]
    return math.prod(v/100 for v in vals) if all(v is not None for v in vals) else None
audit=[];division=[]
for h in ['26','27','28','29']:
    for y in range(2020,2025):
        row=book[y,h];v=num(row['volume_index']);q=idx[y,h]
        if v is not None and q is not None:
            audit.append(dict(division=h,year=y,check='volume index yearbook vs Statbank',yearbook=v,archive=q,delta=q-v,pass_check=abs(q-v)<=3 if h=='29' and y==2023 else abs(q-v)<.00001))
        if y in (2021,2022,2023):
            off=num(row['output_amd_m']);uo=num(u[h,'14'][str(y)])/1e6
            audit.append(dict(division=h,year=y,check='nominal output yearbook vs UNIDO (AMD million)',yearbook=off,archive=uo,delta=uo-off,pass_check=abs(uo-off)<.6))
            emp=num(row['employment_thousand'])*1000;ue=num(u[h,'04'][str(y)])
            audit.append(dict(division=h,year=y,check='employment yearbook rounded vs UNIDO (persons)',yearbook=emp,archive=ue,delta=ue-emp,pass_check=abs(ue-emp)<=50))
    emp0=num(u[h,'04']['2021']);emp1=num(u[h,'04']['2023']);real=scale(2021,2023,h)
    output0=num(book[2021,h]['output_amd_m']);output1=num(book[2023,h]['output_amd_m'])
    va0=num(u[h,'20']['2021']);va1=num(u[h,'20']['2023'])
    for y in (2021,2022,2023):
        vv=num(u[h,'20'][str(y)]);oo=num(u[h,'14'][str(y)])
        audit.append(dict(division=h,year=y,check='UNIDO nominal VA <= nominal gross output (flag only)',yearbook=oo,archive=vv,delta=vv-oo,pass_check=vv<=oo))
    division.append(dict(division=h,real_output_change_2021_23_pct=pct(real,1),real_output_change_2021_24_pct=pct(scale(2021,2024,h),1),real_output_change_2021_25_pct=pct(scale(2021,2025,h),1),real_output_change_2020_25_pct=pct(scale(2020,2025,h),1),employment_2021=emp0,employment_2023=emp1,employment_change_pct=pct(emp1,emp0),employment_2024_rounded_1000=book[2024,h]['employment_thousand'],gross_output_per_employee_real_proxy_change_pct=pct(real,emp1/emp0),capital_stock_2021_amd_m=book[2021,h]['capital_stock_amd_m'],capital_stock_2024_amd_m=book[2024,h]['capital_stock_amd_m'],capital_stock_change_nominal_pct=pct(num(book[2024,h]['capital_stock_amd_m']),num(book[2021,h]['capital_stock_amd_m']))))
write('source_validation.csv',audit);write('division_outcomes.csv',division)
vint=[]
for h in ['26','27','28','29']:
    v=num(early[h]['volume_index'])
    vint.append(dict(division=h,early_2025_volume_index=v,statbank_2025_volume_index=idx[2025,h],index_difference=idx[2025,h]-v,early_chain_2021_25_pct=pct(scale(2021,2024,h)*v/100,1),statbank_chain_2021_25_pct=pct(scale(2021,2025,h),1)))
write('index_vintage_sensitivity.csv',vint)
assert abs(num(early['29.20']['output_amd_m'])+num(early['29.32']['output_amd_m'])-num(early['29']['output_amd_m']))<1e-8
# Disjoint trade baskets, deliberately approximate product-activity correspondences.
baskets={'electronics_electrical':(['85','90'],['26','27']), 'machinery':(['84'],['28']), 'vehicles':(['87'],['29']), 'combined':(['84','85','87','90'],['26','27','28','29']), 'combined_wide':(['84','85','87','90'],['25','26','27','28','29','32','33'])}
brows=[];follow=[]
for name,(hs,divs) in baskets.items():
    for y in range(2019,2026):
        x=sum(trade[y,h,0][0] for h in hs);rus=sum(trade[y,h,643][0] for h in hs)
        production=None;ratio=None;nominal_fx=None
        if 2020<=y<=2025:
            vals=[num((early[h] if y==2025 else book[y,h])['output_amd_m']) for h in divs]
            if all(z is not None for z in vals):
                production=sum(vals);nominal_fx=x*fx[y]/1e6;ratio=nominal_fx/production
        brows.append(dict(basket=name,year=y,hs2='+'.join(hs),division_proxy='+'.join(divs),exports_usd=x,russia_exports_usd=rus,russia_share=rus/x,annual_fx_amd_per_usd=fx.get(y),production_amd_m=production,production_vintage=('early_2025_release' if y==2025 else 'yearbook_2025' if production is not None else ''),exports_amd_m=nominal_fx,export_to_production_ratio=ratio))
    rr={r['year']:r for r in brows if r['basket']==name}
    for y in (2023,2024,2025):
        follow.append(dict(basket=name,year=y,exports_change_2021_pct=pct(rr[y]['exports_usd'],rr[2021]['exports_usd']),exports_change_2020_pct=pct(rr[y]['exports_usd'],rr[2020]['exports_usd']),exports_change_2023_pct=pct(rr[y]['exports_usd'],rr[2023]['exports_usd']),russia_share=rr[y]['russia_share'],retained_2023_export_value=rr[y]['exports_usd']/rr[2023]['exports_usd']))
write('basket_levels.csv',brows);write('trade_persistence.csv',follow)
# Compare nominal USD with same-source annual volume index, no claim of product-activity identity.
print('Trade source SHA256',hashlib.sha256(raw).hexdigest())
print('Audits:',len(audit),'checks, failed',sum(not r['pass_check'] for r in audit))
print('Seven-year disjoint proxy series and 2025 domestic volume follow-up written.')
