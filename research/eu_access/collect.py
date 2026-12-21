"""Small bounded Eurostat Comext extract. One request per product, sequential."""
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import urlencode
from urllib.error import HTTPError
import sys,time,json,hashlib
PRODUCTS=['760711','760719','260300','720270','220421','620342']
ORIGINS=['AM','GE','MD','AZ']
URL='https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409'
def source(p,origins=ORIGINS):
    return URL+'?'+urlencode(dict(freq='M',reporter='EU27_2020',partner=origins,product=p,flow='1',sinceTimePeriod='2017-01',untilTimePeriod='2025-12'),doseq=True)
def collect(root,products=PRODUCTS,origins=ORIGINS):
    root.mkdir(exist_ok=True,parents=True)
    for p in products:
        path=root/(p+'.json')
        if not path.exists():
            for attempt in range(3):
                try:
                    with urlopen(Request(source(p,origins),headers={'User-Agent':'Armenia Policy Watch research'}),timeout=65) as r:
                        body=r.read()
                        if r.status!=200 or json.loads(body).get('class')!='dataset': raise ValueError(body[:150])
                    break
                except HTTPError as err:
                    if err.code not in (500,502,503,504) or attempt==2: raise
                    time.sleep(3*(attempt+1))
            path.write_bytes(body)
            time.sleep(1)
        print(p,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__': collect(Path(sys.argv[1]))
