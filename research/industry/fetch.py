"""Public data only. Existing snapshots are retained on reruns."""

from pathlib import Path
import sys, time, json
from urllib.request import urlopen
from urllib.error import HTTPError, URLError

codes = (
    "ARM;DEU;BEL;FRA;POL;NLD;USA;GBR;ESP;ITA;TUR;WLD;GEO;RUS;CHN;IND;KOR;KAZ;AZE;EUU"
)
ind = "NY.GDP.MKTP.KD.ZG;FP.CPI.TOTL.ZG;PA.NUS.FCRF;BX.KLT.DINV.WD.GD.ZS;NE.GDI.FTOT.ZS;NV.IND.MANF.KD.ZG;FS.AST.PRVT.GD.ZS;NE.IMP.GNFS.KD.ZG;FR.INR.LEND;BN.CAB.XOKA.GD.ZS;PX.REX.REER;BX.TRF.PWKR.DT.GD.ZS;NV.IND.MANF.ZS;NY.GDP.MKTP.CD"


def urls():
    yield "wdi.json", f"https://api.worldbank.org/v2/country/{codes}/indicator/{ind}?source=2&date=2017:2025&format=json&per_page=5000"
    for y in range(2025, 2016, -1):
        yield f"input-{y}.json", f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period={y}&reporterCode=51&cmdCode=7601&flowCode=M&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true"
    for y in (2024, 2025):
        yield f"foil-{y}.json", f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period={y}&reporterCode=51&cmdCode=7607&flowCode=X&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true"


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(exist_ok=True, parents=True)
    for name, url in urls():
        p = root / name
        if p.exists():
            continue
        for i in range(2):
            try:
                with urlopen(url, timeout=100) as r:
                    b = r.read()
                if name.endswith(".json"):
                    d = json.loads(b)
                    if name != "wdi.json":
                        assert 0 < d["count"] == len(d["data"]) < 500
                    else:
                        assert d[0]["pages"] == 1 and d[0]["total"] == len(d[1])
                else:
                    assert b[:2] == b"PK"
                print(name, len(b), flush=True)
                p.write_bytes(b)
                break
            except (URLError, TimeoutError) as e:
                print(name, e, flush=True)
                if isinstance(e, HTTPError) and e.code in (403, 429):
                    raise
                if isinstance(e, HTTPError) and e.code < 500:
                    break
                time.sleep(4)
        time.sleep(1.5)
