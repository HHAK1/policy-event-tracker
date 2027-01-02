"""Reacquire WITS reported MFN SDMX files. Keep no-record response for provenance."""
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
import time
raw=Path(__file__).parent/'raw';raw.mkdir(exist_ok=True)
for y in range(2014,2024):
 url=f'https://wits.worldbank.org/API/V1/SDMX/V21/rest/data/DF_WITS_Tariff_TRAINS/.051.000..reported/?startperiod={y}&endperiod={y}'
 try:
  with urlopen(Request(url,headers={'User-Agent':'Armenia tariff research replication'}),timeout=90) as r:data=r.read()
 except HTTPError as e:
  if e.code!=404:raise
  data=e.read()
 (raw/f'wits-{y}.xml').write_bytes(data)
 print(y,len(data));time.sleep(1)
