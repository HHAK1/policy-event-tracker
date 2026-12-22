"""Bounded UN Comtrade public preview requests. Keep raw responses locally."""

from urllib.request import urlopen
from urllib.error import HTTPError
from pathlib import Path
import sys, time, json

CODES = {"GEO": 268, "MDA": 498, "KGZ": 417, "ARM": 51}
GROUPS = ["84,85,87", "1001,2711,3004,31"]


def url(k, y, g):
    return f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period={y}&reporterCode={CODES[k]}&cmdCode={g}&flowCode=M&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500&includeDesc=true"


def collect(root):
    root.mkdir(exist_ok=True, parents=True)
    for y in [2024, 2023, 2022, 2025, 2021]:
        for k in CODES:
            for g in GROUPS:
                path = root / f"{k}-{y}-{g}.json"
                if path.exists():
                    continue
                try:
                    b = urlopen(url(k, y, g), timeout=30).read()
                    data = json.loads(b)
                    n = data["count"]
                    if n and n < 500 and n == len(data["data"]):
                        path.write_bytes(b)
                    print(path, n, flush=True)
                    if n >= 500:
                        raise RuntimeError("truncated")
                except HTTPError as ex:
                    print(path, ex, flush=True)
                    if ex.code in (403, 429):
                        raise
                except (OSError, ValueError) as ex:
                    print(path, ex, flush=True)
                time.sleep(1.1)


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
