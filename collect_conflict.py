"""Ingest annual (not event-level) UCDP datasets; no tactical or attack-specific data."""
import csv, io, zipfile, json, hashlib, urllib.request, re
from pathlib import Path
from datetime import datetime, timezone
SOURCES={
 'country':'https://ucdp.uu.se/downloads/organizedviolencecy/organizedviolencecy-261-csv.zip',
 'conflict':'https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-261-csv.zip'}
def main():
 out=Path('conflict-data');out.mkdir(exist_ok=True)
 for k,url in SOURCES.items():
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'APW academic research 1.0'}),timeout=80) as f:raw=f.read()
   z=zipfile.ZipFile(io.BytesIO(raw));files=[n for n in z.namelist() if n.lower().endswith('.csv')]
   assert len(files)==1,files
   rr=csv.DictReader(io.TextIOWrapper(z.open(files[0]),encoding='utf-8-sig'))
   print(k,rr.fieldnames,flush=True)
   rows=list(rr);print('rows',len(rows),flush=True)
   # Country-year dataset includes all states, use just Armenia and Azerbaijan, and broad conflict rows for region.
   if k=='country':
    subset=[r for r in rows if any(str(v).strip() in ('Armenia','Azerbaijan','Georgia') for v in r.values())]
   else:
    # Search identity and location columns; no georeferenced event or attack records.
    subset=[r for r in rows if any(re.search(r'\b(Armenia|Azerbaijan|Nagorno[- ]Karabakh)\b',str(v),re.I) for col,v in r.items() if col in ('location','side_a','side_b','side_a_2nd','side_b_2nd','territory_name'))]
   print('regional annual rows',len(subset),'sample',str(subset[:2])[:2500],flush=True)
   (out/(k+'.json')).write_text(json.dumps({'source':url,'sha256':hashlib.sha256(raw).hexdigest(),'retrieved':datetime.now(timezone.utc).isoformat(),'version':'26.1','total_rows':len(rows),'fields':rr.fieldnames,'rows':subset},separators=(',',':')))
  except Exception as e:print(k,repr(e),flush=True)
 assert any(out.iterdir())
if __name__=='__main__':main()
