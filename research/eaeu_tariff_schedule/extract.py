"""Extract pre-announced legal tariff rates from Annex 4 (2014 treaty).
Not enacted tariff rates. CCT markers are not numeric and never imputed."""
from pathlib import Path
import re,csv,json,hashlib,subprocess,collections
P=Path(__file__).parent
pdf=P/'treaty.pdf'
text=subprocess.check_output(['pdftotext','-layout',str(pdf),'-'],text=True)
pages=text.split('\f')
assert 'ANNEX 4' in pages[58] and 'ANNEX 5' in pages[133]
years=list(range(2015,2023));rows=[]
for i in range(58,133):
 lines=pages[i].splitlines()
 h=next(l for l in lines if all(str(y) in l for y in years));pos=[h.index(str(y))+1.5 for y in years]
 for l in lines:
  m=re.match(r'^\s*(\d{4} \d{2} \d{3} \d)\s+(.*)',l)
  if not m:continue
  z=re.search(r'\s{2,}((?:\d+(?:[.,]\d+)?\s{2,})*\d+(?:[.,]\d+)?(?:\s+CCT rate)?|CCT rate)\s*$',m.group(2))
  assert z,(i+1,l)
  tok=list(re.finditer(r'\d+(?:[.,]\d+)?|CCT rate',z.group(1)))
  centers=[m.start(2)+z.start(1)+(t.start()+t.end()-1)/2 for t in tok]
  ix=[min(range(8),key=lambda j:abs(pos[j]-x)) for x in centers]
  assert ix==list(range(len(ix))) and all(abs(pos[j]-x)<=6 for j,x in zip(ix,centers)),(i+1,l)
  rates={str(y):'' for y in years};cct=None
  for j,t in enumerate(tok):
   if t.group()=='CCT rate':
    assert j==len(tok)-1;cct=years[j];rates[str(years[j])]='CCT'
   else:rates[str(years[j])]=float(t.group().replace(',','.'))
  assert cct or len(tok)==8,(i+1,l)
  rows.append(dict(code=m.group(1).replace(' ',''),pdf_page=i+1,cct_first_year=cct,**rates))
assert len(rows)==len({r['code'] for r in rows})
assert len(rows)==770
with (P/'eaeu-schedule.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
audit=[]
for y in years:
 n=sum(isinstance(r[str(y)],float) for r in rows)
 cct=sum(r['cct_first_year']==y for r in rows)
 prev=str(y-1);cur=str(y)
 comp=[r for r in rows if y>2015 and isinstance(r[prev],float) and isinstance(r[cur],float)]
 audit.append(dict(year=y,numeric=n,first_cct=cct,comparable=len(comp),increases=sum(r[cur]>r[prev] for r in comp),decreases=sum(r[cur]<r[prev] for r in comp)))
result=dict(source='https://docs.eaeunion.org/upload/iblock/47d/kc23lvsl5rbkoz22ai54as0qrd7eweva/itia_11102014_doc.pdf',pdf_sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),annex_pdf_pages=[59,133],lines=len(rows),hs6=len({r['code'][:6] for r in rows}),audit=audit,examples=[r for r in rows if r['code'] in ['0202100008','0207121009','3906906000','9603210000']])
(P/'eaeu-schedule-data.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
