"""Bounded public UN Comtrade preview calls, one product/year, with caching."""
import json,time,hashlib,sys
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
PRODUCTS='760711 760719 260300 720270 220421 620342'.split()
def url(p,y):
    return f'https://comtradeapi.un.org/public/v1/preview/C/A/HS?period={y}&reporterCode=51&cmdCode={p}&flowCode=X&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true'
def collect(root):
    root.mkdir(exist_ok=True,parents=True)
    for y in (2021,2022,2025,2019,2017,2018,2020,2023,2024):
        for p in PRODUCTS:
            path=root/f'{p}-{y}.json'
            if path.exists():continue
            for i in range(2):
                try:
                    with urlopen(Request(url(p,y),headers={'User-Agent':'Armenia Policy Watch research'}),timeout=35) as f:
                        b=f.read()
                    d=json.loads(b)
                    if d.get('error') or not isinstance(d.get('data'),list) or d.get('count')!=len(d['data']) or len(d['data'])>=500:raise ValueError(str(d)[:180])
                    path.write_bytes(b);print(y,p,len(d['data']),flush=True);break
                except (URLError,TimeoutError) as e:
                    if isinstance(e,HTTPError) and e.code in (403,429):raise
                    print(y,p,str(e)[:100],flush=True);time.sleep(3)
            time.sleep(1.1)
if __name__=='__main__':collect(Path(sys.argv[1]))
