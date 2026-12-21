"""Public preview, five annual observations per reporting country."""

from pathlib import Path
import json, sys, time
from urllib.request import urlopen
from urllib.error import HTTPError, URLError

REPORTERS = {
    "POL": 616,
    "NLD": 528,
    "ITA": 380,
    "FRA": 251,
    "ESP": 724,
    "USA": 842,
    "GBR": 826,
    "BEL": 56,
    "DEU": 276,
}


def url(code, y):
    return f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period={y}&reporterCode={code}&cmdCode=760711&flowCode=M&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true"


def collect(root):
    root.mkdir(exist_ok=True, parents=True)
    for y in (2025, 2024, 2023, 2022, 2021):
        for k, c in REPORTERS.items():
            path = root / (f"{k}-{y}.json")
            if path.exists():
                continue
            for attempt in range(2):
                try:
                    with urlopen(url(c, y), timeout=45) as f:
                        b = f.read()
                    d = json.loads(b)
                    assert (
                        not d.get("error") and 0 <= d["count"] == len(d["data"]) < 500
                    ), str(d)[:180]
                    path.write_bytes(b)
                    print(
                        k,
                        d["count"],
                        sorted({r["refYear"] for r in d["data"]}),
                        flush=True,
                    )
                    break
                except (URLError, TimeoutError) as e:
                    print(k, e, flush=True)
                    if isinstance(e, HTTPError) and e.code in (400, 403, 429):
                        raise
                    time.sleep(4)
            time.sleep(1.2)


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
