# Source: https://www.armstat.am/file/article/marzer_2025_8.pdf (pp. 68–69).
# PDF SHA256: 757151bc7c88a1917a5c71d3c3ea33a3b32b3c2ea95c504d064bae42688a4d87
# Run pdftotext -layout construction.pdf construction.txt in the same folder first.
from pathlib import Path
import re,csv,json
p=Path(__file__).parent
pages=(p/'construction.txt').read_text().split('\f')
names=['Yerevan','Aragatsotn','Ararat','Armavir','Gegharkunik','Lori','Kotayk','Shirak','Syunik','Vayots Dzor','Tavush']
entries={}
def rows(page,pattern,width):
    result={}
    for name in names:
        tail='YEREVAN CITY' if name=='Yerevan' else name.upper()
        line=next(l for l in page.splitlines() if l.rstrip().endswith(tail) and len(re.findall(pattern,l))==width)
        cells=re.findall(pattern,line)
        result[name]=[0 if v.strip()=='-' else float(v.replace(' ','')) for v in cells]
    return result
# Restrict to absolute table, before percent section.
# Decimal spacing is grouped thousands, not column separator.
a=rows(pages[0].split('%')[0],r'\d{1,3}(?: \d{3})*\.\d',15)
b=rows(pages[1].split('%')[0],r'(?<!\S)(?:\d{1,3}(?: \d{3})*|-)(?!\S)',10)
nat={'capital':[201409.3,309846.6,404370.9,310994.5,589665.8],
'construction':[433517.5,510937.4,597101.6,678502.2,810582.8],
'assembly':[382921.5,432800.9,526598.1,616635.1,742689.8],
'housing':[304201,494554,501345,855604,1457262],
 'school':[2373,5548,1245,2700,4462]}
for name in names:
    entries[name]={k:arr[i*5:(i+1)*5] for arr,ks in [(a[name],['capital','construction','assembly']),(b[name],['housing','school'])] for i,k in enumerate(ks)}
for k,vs in nat.items():
    for i,v in enumerate(vs):
        diff=sum(entries[n][k][i] for n in names)-v
        assert abs(diff)<(.6 if k in ['capital','construction','assembly'] else .01),(k,i,diff)
with (p/'investment.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['region','year','capital_assets_put_into_operation_million_amd','construction_million_amd','of_which_assembly_million_amd','housing_completed_m2','school_places_put_into_operation'])
    for n in names+['Armenia']:
        for i,y in enumerate(range(2020,2025)):
            d=nat if n=='Armenia' else entries[n];w.writerow([n,y]+[d[k][i] for k in nat])
(p/'investment.json').write_text(json.dumps({'regions':entries,'national':nat,'years':list(range(2020,2025))},separators=(',',':')))
print('Verified all national totals across five indicators, five years, eleven regions.')
for k in nat:
    print(k,nat[k][-1],round(100*entries['Yerevan'][k][-1]/nat[k][-1],2),round(100*(nat[k][-1]/nat[k][0]-1),2))
