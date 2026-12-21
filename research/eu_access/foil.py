"""Exploratory extension selected AFTER pilot. Diagnostic only."""
import collect,analyze,sys,csv
from pathlib import Path
codes=['AM','TR','CH','NO','IS','EG','IN','CN','ZA','BR','US','CA','JP','KR','TH','MY','ID','TW','UA']
products=['760711']
root=Path(sys.argv[1])
collect.collect(root,products,codes)
import json,hashlib
b=(root/'760711.json').read_bytes()
d=json.loads(b)
r=list(analyze.decode(d,'760711',codes))
a=analyze.summarize(r,codes,products)
out=Path(sys.argv[2])
analyze.write(out/'foil_coverage.csv','partner positive_months_of_108 pre_2017_19_positive_of_36',[(o,sum(x[5] for x in a if x[0]==o),sum(x[5] for x in a if x[0]==o and x[2]<2020)) for o in codes])
(out/'foil_source.json').write_text(json.dumps(dict(source=collect.source('760711',codes),updated=d['updated'],sha256=hashlib.sha256(b).hexdigest()),indent=2)+'\n')
analyze.write(out/'foil_monthly.csv','partner hs6 month eur kg',r)
