"""Merge archive shards, reporting URL coverage without claiming unique events."""
import argparse
import json
from pathlib import Path
from bulk_collect import coverage

def merge(root,out):
    records={}
    shards=[]
    for path in sorted(Path(root).rglob('publications.jsonl')):
        for line in path.read_text(encoding='utf-8').splitlines():
            if line.strip():
                r=json.loads(line)
                records.setdefault(r['candidate_id'],r)
        report=path.parent/'coverage.json'
        if report.exists():
            shards.append(json.loads(report.read_text(encoding='utf-8')))
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    rows=sorted(records.values(),key=lambda r:(r['publication_date'],r['candidate_id']))
    (out/'publications.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    report=coverage(rows)
    report['shards']=shards
    report['pages_with_links']=sum(p['status']=='ok' for s in shards for p in s['pages'])
    report['pages_empty_or_failed']=sum(p['status']!='ok' for s in shards for p in s['pages'])
    (out/'coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='shards'},ensure_ascii=False,indent=2))
    if not rows:
        raise ValueError('No publications collected.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root')
    p.add_argument('out')
    a=p.parse_args()
    merge(a.root,a.out)
