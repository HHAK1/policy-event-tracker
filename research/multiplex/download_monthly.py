"""Download Armenia monthly total trade, preserving raw responses.
Usage: python download_monthly.py 2010-01 2026-10
Public preview API; no key. Missing records are not treated as zeros.
"""
import csv
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent / "monthly"
BASE = "https://comtradeapi.un.org/public/v1/preview/C/M/HS"

def months(start, end):
    y,m = map(int,start.split("-"))
    while f"{y:04d}-{m:02d}" <= end:
        yield f"{y:04d}{m:02d}"
        y,m = (y+1,1) if m==12 else (y,m+1)

def run(start,end):
    raw = ROOT / "raw"
    raw.mkdir(parents=True,exist_ok=True)
    rows, audit = [], []
    for period in months(start,end):
        for flow in ("M","X"):
            path = raw / f"{period}_{flow}.json"
            try:
                if not path.exists():
                    query = urlencode(dict(reporterCode=51,period=period,
                        cmdCode="TOTAL",flowCode=flow,partner2Code=0,
                        customsCode="C00",motCode=0,maxRecords=500))
                    with urlopen(BASE+"?"+query,timeout=90) as response:
                        payload=json.load(response)
                    if not isinstance(payload.get("data"),list):
                        raise ValueError("Invalid response")
                    path.write_text(json.dumps(payload))
                    time.sleep(2)
                payload=json.loads(path.read_text())
                records=payload["data"]
                if len(records)>=500:
                    raise ValueError("Potential truncation")
                seen=set()
                batch=[]
                for r in records:
                    partner=int(r["partnerCode"])
                    if partner==0 or r.get("isAggregate",False) and r.get("partnerISO") in ("W00",""):
                        continue
                    if partner in seen:
                        raise ValueError("Duplicate partner")
                    seen.add(partner)
                    batch.append(dict(date=period[:4]+"-"+period[4:],flow=flow,
                        partner=partner,partner_iso=r.get("partnerISO"),
                        value=r.get("primaryValue"),net_weight=r.get("netWgt")))
                rows.extend(batch)
                audit.append(dict(period=period,flow=flow,status="ok" if records else "empty",records=len(records)))
            except Exception as exc:
                audit.append(dict(period=period,flow=flow,status=str(exc),records=0))
                time.sleep(10)
    for name,data,fields in [
        ("trade.csv",rows,["date","flow","partner","partner_iso","value","net_weight"]),
        ("audit.csv",audit,["period","flow","status","records"])]:
        with (ROOT/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=fields)
            w.writeheader()
            w.writerows(data)
    if any(r["status"]!="ok" for r in audit):
        raise SystemExit("Incomplete coverage; inspect audit.csv")

if __name__=="__main__":
    run(*sys.argv[1:])
