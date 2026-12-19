"""Compile a frozen, source-linked public outcomes snapshot from collector outputs.
Run with the extracted artifacts (requires openpyxl); raw attack records are not published.
"""
import json,gzip,sys,statistics
from pathlib import Path
import openpyxl
ROOT=Path(__file__).parent
P=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/apw-public-outcomes')
C=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/tmp/apw-conflict')
def read(p): return json.loads(p.read_text())
def nums(v): return isinstance(v,(int,float))
def geo(f):
    g=f['geometry']; polygons=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    result=[]
    for poly in polygons:
        ring=poly[0]
        if max(x[0] for x in ring)<42 or min(x[0] for x in ring)>51 or max(x[1] for x in ring)<37 or min(x[1] for x in ring)>43: continue
        result.append([[round(x[0],3),round(x[1],3)] for x in ring])
    return result
peers=['AZE','BLR','EST','GEO','KAZ','KGZ','LVA','LTU','MDA','RUS','TJK','TKM','UKR','UZB']
wgi={}
for sheet in openpyxl.load_workbook(P/'wgi.xlsx',read_only=True,data_only=True):
    if sheet.title not in ['va','pv','ge','rq','rl','cc']: continue
    for r in sheet.iter_rows(min_row=2,max_col=16,values_only=True):
        if r[2] not in ['ARM']+peers or not nums(r[5]) or not 1999<=r[5]<=2025 or not nums(r[12]): continue
        wgi.setdefault(sheet.title,{}).setdefault(int(r[5]),{})[r[2]]=[round(r[12],3),round(r[14],3) if nums(r[14]) else None,round(r[15],3) if nums(r[15]) else None,r[7]]
governance={}
for k,series in wgi.items():
    governance[k]={}
    for y,c in series.items():
        p=[v[0] for k2,v in c.items() if k2 in peers]
        if 'ARM' in c: governance[k][y]={'score':c['ARM'][0],'lo':c['ARM'][1],'hi':c['ARM'][2],'sources':c['ARM'][3],'peer':round(statistics.median(p),3) if len(p)>=8 else None,'peerN':len(p)}
spend={}
wb=openpyxl.load_workbook(P/'sipri.xlsx',read_only=True,data_only=True)
for nm,key,mult in [('Current US$','nominalUSDm',1),('Constant (2024) US$','realUSDm',1),('Share of GDP','gdpPct',100),('Local currency calendar years','nominalAMDbn',1e-9)]:
    inds={}
    for r in wb[nm].iter_rows(values_only=True):
        if 2025 in r: inds={v:i for i,v in enumerate(r) if isinstance(v,int) and 1999<=v<=2025}
        if r[0] in ('Armenia','Azerbaijan','Georgia'):
            for y,i in inds.items():
                if nums(r[i]) and (key!='nominalAMDbn' or r[0]=='Armenia'): spend.setdefault(r[0],{}).setdefault(y,{})[key]=round(r[i]*mult,4)
# Annual state-based conflict classification; no event-level details.
intensity={y:0 for y in range(1999,2026)}
for r in read(C/'conflict.json')['rows']:
    y=int(r['year'])
    if y in intensity and (r['location'] in ['Armenia','Azerbaijan'] or 'Karabakh' in r['territory_name']): intensity[y]=max(intensity[y],int(r['intensity_level']))
annual={}
for r in read(C/'country.json')['rows']:
    if r['country'] not in ['Armenia','Azerbaijan'] or not 1999<=int(r['year'])<=2025: continue
    # Annual country-level organized violence figures; place of death, NOT nationality.
    annual.setdefault(r['country'],{})[r['year']]={k:int(r[v]) for k,v in [('parties','cumulative_total_deaths_parties_in_orgvio'),('civilian','cumulative_total_deaths_civilians_in_orgvio'),('unknown','cumulative_total_deaths_unknown_in_orgvio'),('total','cumulative_total_deaths_in_orgvio_best'),('low','cumulative_total_deaths_in_orgvio_low'),('high','cumulative_total_deaths_in_orgvio_high')] if r[v].isdigit()}
regions=['Yerevan','Aragatsotn','Ararat','Armavir','Gegharkunik','Lori','Kotayk','Shirak','Syunik','Vayots Dzor','Tavush']
pop=[[1092.8,1088.6,1106.3,1141.1,1147.7],[124.6,129.2,131.8,135.5,136.1],[256.6,249.6,255.5,267.6,270.6],[264.4,254.1,259.7,267.9,270.4],[227.8,210.1,213.2,215.7,217.3],[211.7,222.8,226.3,229.2,229.5],[251.1,270.7,278.1,293.3,297.2],[230.4,235.6,238.9,242.4,242.3],[134.7,114.4,116.4,116.7,118.3],[47.6,47.4,48.5,49.1,49.5],[119.7,115.0,116.5,117.7,118.0]]
gdp=[[59.9,57.4,62.1,65.8],[2.4,2.5,2.3,2.1],[6.8,6.2,5.4,4.8],[5.6,5.6,5.1,4.7],[3.2,3.3,2.8,2.5],[3.4,4,2.8,2.8],[6.6,6.7,6.2,6],[3.4,3.7,4.1,3.6],[5.7,7.6,6.6,5.2],[1.1,1.1,1,0.9],[1.9,1.9,1.6,1.6]]
pc=[ [3403889,3675161,4815834,5691751],[1210876,1402770,1532047,1525956],[1633810,1693421,1769782,1806892],[1302185,1474645,1618389,1718804],[880435,1019298,1052854,1116951],[999869,1314940,1145989,1175502],[1632263,1872803,2083710,2068426],[900449,1134078,1526445,1449038],[2582176,3899396,4168725,4318995],[1362290,1582075,1844235,1818322],[954362,1103604,1141444,1309503]]
poverty=[[[16.9,13.2,20.7],[14.6,11.2,18.0]],[[7.6,4,11.3],[6.5,3,10]],[[15.7,10.7,20.8],[18.2,10.6,25.8]],[[27,20,34.1],[12,7.5,16.6]],[[27.6,20.3,35],[12.4,6.8,18]],[[20.4,14,26.7],[17.6,9.3,25.8]],[[24.8,13.9,35.8],[15.8,10.2,21.3]],[[43,34.6,51.5],[42.4,32.6,52.2]],[[6.2,3.4,9],[9.7,4.6,14.8]],[[30.3,21.1,39.5],[13.1,7.3,18.8]],[[39.9,29.8,50.1],[40.7,30.7,50.7]]]
regional={n:{'population':dict(zip(range(2021,2026),pop[i])),'gdpShare':dict(zip(range(2020,2024),gdp[i])),'gdpPerPerson':dict(zip(range(2020,2024),pc[i])),'poverty':dict(zip(range(2024,2026),poverty[i]))} for i,n in enumerate(regions)}
election=read(ROOT/'data/regional_election_2021.json')
names=['Fair Armenia','Armenian National Congress','Civil Contract','Zartonk','Liberty','With Honor','United Homeland','Pan-Armenian National Statehood','Bright Armenia','Our Home Is Armenia','Republic','Hayots Hayreniq','Free Motherland','Prosperous Armenia','Democratic Party of Armenia','5165','Citizen’s Decision','Shirinyan–Babajanyan Democrats','National Agenda','Verelq','Liberal','European Party of Armenia','Armenia Alliance','National Democratic Axis','Sovereign Armenia']
assert all(len(v['votes'])==len(names) for v in election.values())
assert all(sum(election[r]['votes'][i] for r in regions+['E-vote'])==v for i,v in enumerate(election['Total']['votes']))
source={
'wgi':'https://www.worldbank.org/en/publication/worldwide-governance-indicators',
'sipri':'https://www.sipri.org/databases/milex',
'ucdp':'https://ucdp.uu.se/downloads/',
'population':'https://www.armstat.am/file/article/f_sec_2_2026_1.pdf#page=3',
'gdp':'https://www.armstat.am/file/article/marzer_2025_5.pdf#page=1',
'poverty':'https://armstat.am/file/article/poverty_2026_en_2.pdf#page=17',
'election':'https://res.elections.am/images/doc/reg20.06.21v_en.pdf',
'countries':read(P/'countries.json')['source'],'marzes':read(P/'marzes.json')['source']}
snapshot={'schema':1,'retrieved':'2026-12-19','sources':source,'governance':governance,'spending':spend,'conflictIntensity':intensity,'annualViolence':annual,'regions':regional,'populationTotal':dict(zip(range(2021,2026),[2961.4,2937.5,2991.2,3076.2,3096.9])),'election2021':{'names':names,'regions':election},'map':{'countries':{f['id']:geo(f) for f in read(P/'countries.json')['features']},'marzes':{f['name']:geo(f) for f in read(P/'marzes.json')['features']}}}
with gzip.GzipFile(ROOT/'data/public_outcomes.json.gz','wb',mtime=0) as f:f.write(json.dumps(snapshot,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode())
print('WGI',sum(len(v) for v in governance.values()),'spending',sum(len(v) for v in spend.values()),'conflict years',len(intensity),'annual country records',sum(len(v) for v in annual.values()),'marzes',len(regional),'vote cells',len(names)*len(regions))
