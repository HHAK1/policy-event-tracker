"""Reproducible, unlabelled Armenian headline sample for independent reviewers."""
import argparse,csv,hashlib,json,random
from collections import defaultdict,Counter
from pathlib import Path

FIELDS=['id','headline','publication_date','office','section','period','source','tone','target','uncertainty','notes']
LABELS={'positive','neutral','negative','mixed','unclear'}
def sample(rows,limit=300,seed=42):
    groups=defaultdict(list); seen=set()
    for r in sorted(rows,key=lambda x:x['source']):
        if r.get('language')!='hy' or r.get('text_origin')!='anchor':continue
        text=' '.join(r['headline'].split())
        if not text or not any('\u0531'<=c<='\u0587' for c in text):continue
        key=text.casefold()
        if key in seen:continue
        seen.add(key)
        groups[(r['period'],r['office'],r['section'])].append(dict(r,headline=text))
    rng=random.Random(seed)
    for k in sorted(groups):rng.shuffle(groups[k])
    picked=[]
    while len(picked)<limit and any(groups.values()):
        for k in sorted(groups):
            if groups[k] and len(picked)<limit:picked.append(groups[k].pop())
    rng.shuffle(picked)
    return [dict(id=hashlib.sha256(r['source'].encode()).hexdigest()[:16],**{k:r[k] for k in FIELDS[1:7]},tone='',target='',uncertainty='',notes='') for r in picked]

def write_sample(rows,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    for name in ('reviewer_a.csv','reviewer_b.csv'):
        with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    report={'sample_size':len(rows),'by_period':dict(Counter(r['period'] for r in rows)),'by_office':dict(Counter(r['office'] for r in rows)),'by_section':dict(Counter(r['section'] for r in rows)),'labels_available':0,'design':'stratified round-robin pilot; not representative'}
    (out/'sample_report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('corpus');p.add_argument('out');p.add_argument('--size',type=int,default=300)
    a=p.parse_args();rows=sample(json.loads(Path(a.corpus).read_text(encoding='utf-8')),a.size)
    if not rows:raise ValueError('No eligible Armenian headlines')
    write_sample(rows,a.out)
