"""Reconcile original treaty and official amended legal tables; never infer numerical CCT rates."""
from pathlib import Path
import csv, io, re, json, zipfile, hashlib, collections
from decimal import Decimal
import docx
P=Path(__file__).parent
ORIG=P.parent/'eaeu_tariff_schedule/eaeu-schedule.csv'
if not ORIG.exists():ORIG=P.parents[1]/'site/eaeu-schedule.csv'
YEARS=list(range(2015,2023))
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def scalar(x):
    return format(Decimal(x.replace(',','.')).normalize(),'f') if re.fullmatch(r'\d+(?:[.,]\d+)?',x) else None
def num(x):
    try:return Decimal(x) if x not in ('','CCT','PARTIAL','SPLIT') else None
    except Exception:return None
def cell_parts(cell):
    base=[];notes=[]
    for p in cell.paragraphs:
        for r in p.runs:
            (notes if r.font.superscript else base).append(r.text)
    return ' '.join(''.join(base).split()),''.join(notes).strip()
def parse(path,label):
    with zipfile.ZipFile(path) as z:
        docs=[docx.Document(io.BytesIO(z.read(m))) for m in z.infolist() if m.filename.lower().endswith('.docx')]
    candidates=[(d,t) for d in docs for t in d.tables if len(t.rows)>50]
    assert len(candidates)==1,(label,len(candidates))
    d,t=candidates[0];header=[c.text for c in t.rows[1].cells]
    slots={y:[i for i,x in enumerate(header) if str(y) in x] for y in YEARS}
    assert all(slots.values()),(label,header)
    entries=[]
    for i,r in enumerate(t.rows[2:],3):
        code=re.sub(r'\s','',r.cells[0].text)
        if not re.fullmatch(r'\d{10}',code):raise ValueError((label,i,code))
        row={'code':code,'source_row':i}
        for y,ix in slots.items():
            cells=[r.cells[j] for j in ix];seen=set();parts=[]
            for c in cells:
                key=c._tc
                if key in seen:continue
                seen.add(key);parts.append(cell_parts(c))
            # Multiple physical cells for a year may denote different periods.
            raw=' | '.join(x+(f' [fn {n}]' if n else '') for x,n in parts)
            norm=[];notes=[]
            for x,n in parts:
                n=n.strip();notes.append(n)
                if x.casefold()=='ставка етт':norm.append('CCT')
                elif scalar(x) is not None:norm.append(scalar(x))
                else:raise ValueError((label,i,y,x,n))
            if len(set(norm))>1:val='SPLIT'
            elif label=='62' and y==2020 and notes==['2']:val='CCT'
            elif label=='62' and y==2020 and notes==['3']:val='PARTIAL'
            elif any(notes):val='PARTIAL' # No unknown note is flattened.
            else:val=norm[0]
            row[str(y)]=val;row[f'raw_{y}']=raw
        entries.append(row)
    assert len(entries)==len({r['code'] for r in entries})
    return entries,[p.text for p in d.paragraphs if p.text.strip()]
def original():
    with ORIG.open() as f: rows=list(csv.DictReader(f))
    out={}
    for r in rows:
        a={'code':r['code']}
        for y in YEARS:
            x=r[str(y)]
            a[str(y)]= 'CCT' if y>=int(r['cct_first_year']) else (scalar(x) or x)
        out[r['code']]=a
    return out
def compare(base,revision,year):
    y=str(year);comparable=[];counts=collections.Counter();detailed=[]
    for code in sorted(set(base)|set(revision)):
        a=base.get(code,{}).get(y,'');b=revision.get(code,{}).get(y,'')
        if code not in base:status='revision_only'
        elif code not in revision:status='original_only'
        elif a in ('PARTIAL','SPLIT','') or b in ('PARTIAL','SPLIT',''):status='unresolved'
        elif (x:=num(a)) is not None and (z:=num(b)) is not None:
            v=z-x;status='lower' if v<0 else 'higher' if v>0 else 'same_numeric';comparable.append(float(v))
        elif a=='CCT' and num(b) is not None:status='cct_to_numeric'
        elif b=='CCT' and num(a) is not None:status='numeric_to_cct'
        elif a==b=='CCT':status='same_cct'
        else:raise ValueError((code,y,a,b))
        counts[status]+=1;detailed.append(dict(code=code,year=year,original=a,revised=b,status=status,delta_pp=float(num(b)-num(a)) if status in ('lower','higher','same_numeric') else None))
    return dict(year=year,counts=dict(counts),numeric_comparable=len(comparable),mean_delta_pp=sum(comparable)/len(comparable) if comparable else None),detailed
def write_csv(path,rows):
    with path.open('w') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    orig=original();r62,notes62=parse(P/'raw/decision62.zip','62');d62={r['code']:r for r in r62}
    write_csv(P/'decision62.csv',r62)
    records=[];details=[]
    for y in YEARS:
        s,a=compare(orig,d62,y);records.append(s);details+=a
    intersection=set(orig)&set(d62);summary=dict(original_lines=len(orig),decision62_lines=len(d62),exact_code_matches=len(intersection),original_only=len(set(orig)-set(d62)),decision62_only=len(set(d62)-set(orig)),source_sha256={'original_csv':digest(ORIG),'decision62_zip':digest(P/'raw/decision62.zip')},decision62_notes=notes62,original_vs_62=records,example_0202100008=d62['0202100008'])
    write_csv(P/'original-vs-62.csv',details)
    am20={x['code']:x for x in details if x['year']==2020}
    summary['first64_official_rows']=dict(collections.Counter(am20[r['code']]['status'] for r in r62[:64]))
    summary['decision62_2020_footnotes']={str(i):sum(f'[fn {i}]' in r['raw_2020'] for r in r62) for i in [2,3]}
    summary['decision62_2021_split_cells']=sum(r['2021']=='SPLIT' for r in r62)
    print(json.dumps({k:v for k,v in summary.items() if k!='decision62_notes'},indent=2))
    if (P/'raw/decision113.zip').exists():
        r113,notes113=parse(P/'raw/decision113.zip','113');d113={r['code']:r for r in r113};write_csv(P/'decision113.csv',r113)
        orig113=[];detail113=[];baseline62=[];details622=[]
        for y in YEARS:
            a,b=compare(orig,d113,y);orig113.append(a);detail113+=b
            a,b=compare(d113,d62,y);baseline62.append(a);details622+=b
        write_csv(P/'original-vs-113.csv',detail113);write_csv(P/'113-vs-62.csv',details622)
        summary.update(decision113_lines=len(d113),original_vs_113=orig113,decision113_vs_62=baseline62,exact_113_62=len(set(d113)&set(d62)))
        summary['source_sha256']['decision113_zip']=digest(P/'raw/decision113.zip')
    if (P/'raw/decision137.zip').exists():
        r137,notes137=parse(P/'raw/decision137.zip','137');d137={r['code']:r for r in r137};write_csv(P/'decision137.csv',r137)
        records137=[];details137=[]
        for y in YEARS:
            s,a=compare(d62,d137,y);records137.append(s);details137+=a
        write_csv(P/'62-vs-137.csv',details137)
        summary.update(decision137_lines=len(d137),decision137_notes=notes137,decision62_vs_137=records137)
        with zipfile.ZipFile(P/'raw/decision137.zip') as z:
            docs=[docx.Document(io.BytesIO(z.read(m))) for m in z.infolist() if m.filename.lower().endswith('.docx')]
        prior=[p.text for d in docs for p in d.paragraphs if re.match(r'^\d+\.\s*Пункт',p.text)];assert len(prior)==15
        write_csv(P/'prior-amendments-inventory.csv',[dict(item=i+1,source='Decision 137 annex 2',legal_reference=' '.join(x.split())) for i,x in enumerate(prior)])
        summary['prior_amendment_provisions']=len(prior)
        summary['source_sha256']['decision137_zip']=digest(P/'raw/decision137.zip')
    # Compact versioned register. Each legal source retained, no post-revision backfill.
    if 'd113' in locals() and 'd137' in locals():
        rows=[];comp={x['code']:x for x in details622 if x['year']==2020}
        for code in sorted(set(orig)|set(d113)|set(d62)|set(d137)):
            r={'code':code};r['2020_113_to_62_status']=comp.get(code,{}).get('status','not_in_either')
            r['2020_revision_pp']=comp.get(code,{}).get('delta_pp',None)
            for version,source in [('treaty',orig),('113',d113),('62',d62),('137',d137)]:
                r[version+'_listed']=int(code in source)
                for y in YEARS:r[f'{version}_{y}']=source.get(code,{}).get(str(y),'')
            r['62_2020_raw']=d62.get(code,{}).get('raw_2020','');r['62_2021_raw']=d62.get(code,{}).get('raw_2021','')
            rows.append(r)
        write_csv(P/'eaeu-amendment-ledger.csv',rows)
        summary['ledger_lines']=len(rows)
    summary['wto_idb_status']='Not downloaded: official bulk tariff-line file/API requires account. No notified rate or realized tariff imputed.'
    summary['employment_regression_gate']='BLOCKED: legal vintages, pre-2020 amendments, current CCT/national-line concordance and notified/applied rates not fully reconciled.'
    (P/'eaeu-amendment-data.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
