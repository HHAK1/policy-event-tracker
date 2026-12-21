"""Re-extract conventional CN duties using Poppler. Keep actual preference use separate."""
import re,hashlib,subprocess,sys,csv,json
from pathlib import Path
from urllib.request import urlopen
files={'32020R1577':'32020R1577','32021R1832':'32021R1832','32012R0978':'32012R0978','consolidated':'02012R0978-20220101','arm':'52023SC0367'}
def run(root,out):
    root.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    records=[];meta=[]
    for stem,celex in files.items():
        url='https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=celex%3A'+celex
        pdf=root/(stem+'.pdf')
        if not pdf.exists():
            with urlopen(url,timeout=120) as r:b=r.read()
            if not b.startswith(b'%PDF'):raise ValueError('PDF unavailable: '+url)
            pdf.write_bytes(b)
        meta.append({'url':url,'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest()})
        text=root/(stem+'.txt')
        if not text.exists():subprocess.run(['pdftotext','-layout',str(pdf),str(text)],check=True)
        s=text.read_text()
        if stem=='arm':
            assert all(x in s for x in ('234.00','243.18','376.67','96.20'))
        elif stem in ('32012R0978','consolidated'):
            annex=' '.join(s.split('ANNEX IX')[-1].split())
            for phrase in ('7202 Ferro-alloys','Chapter 62 Articles of apparel','ex Chapter 76 Aluminium','heading 7601','2204 10 11 to 2204 30 10'):assert phrase in annex,phrase
        else:
            year=2021 if stem=='32020R1577' else 2022
            for n,page in enumerate(s.split('\f'),1):
                for line in page.splitlines():
                    m=re.match(r'^\s*((?:7202 70|7607 11|7607 19|2603 00|6203 42) \d\d)\s',line)
                    if not m:continue
                    k=m[1].replace(' ','');rate=line.split()[-2]
                    duty=0. if rate=='Free' else float(rate.replace(',','.'))
                    records.append((year,k[:6],k,duty,n,celex))
    assert len(records)==28 and len(set((r[0],r[2]) for r in records))==28
    assert {r[2:4] for r in records if r[0]==2021}=={r[2:4] for r in records if r[0]==2022}
    with (out/'tariffs.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['year','hs6','cn8','conventional_percent','pdf_page','celex']);w.writerows(records)
    (out/'legal_sources.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('28 annual CN8 entries verified. Wine excluded from ad valorem table.')
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
