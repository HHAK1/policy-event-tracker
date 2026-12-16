"""Publish deduplicated metadata; optional English-only VADER lexical baseline."""
import argparse
import json
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit
from datetime import date
from historical import period_of

def prepare(root,out,analyzer=None):
    records={}
    for path in sorted(Path(root).rglob('publications.jsonl')):
        for line in path.read_text(encoding='utf-8').splitlines():
            if not line.strip(): continue
            r=json.loads(line)
            u=urlsplit(r['source'])
            if u.scheme!='https' or u.hostname not in ('www.president.am','www.primeminister.am'): continue
            date.fromisoformat(r['publication_date'])
            if r['language'] not in ('hy','en'): continue
            if r['office'] not in ('pm','president'): continue
            if r['section'] not in ('press-release','statements-and-messages','interviews-and-press-conferences'): continue
            key=u.hostname+u.path.rstrip('/')
            if key in records: continue
            item={k:r[k] for k in ('source','office','language','section','publication_date','headline','text_origin')}
            item['headline']=item['headline'][:400]
            item['tone']=None
            if analyzer is not None and item['language']=='en' and item['text_origin']=='anchor' and item['headline'].strip():
                item['tone']=analyzer.polarity_scores(item['headline'])['compound']
            try: item['period']=period_of(item['publication_date'])
            except ValueError: item['period']='pre2016' if item['publication_date']<'2016-01-01' else 'other'
            records[key]=item
    rows=sorted(records.values(),key=lambda x:(x['publication_date'],x['source']),reverse=True)
    if not rows: raise ValueError('No valid publication records')
    def counts(key): return dict(Counter(r[key] for r in rows))
    scored=[r['tone'] for r in rows if r['tone'] is not None]
    summary={'total':len(rows),'earliest':rows[-1]['publication_date'],'latest':rows[0]['publication_date'],
        'languages':counts('language'),'offices':counts('office'),'sections':counts('section'),'periods':counts('period'),
        'years':dict(sorted(Counter(r['publication_date'][:4] for r in rows).items())),
        'tone':{'positive':sum(v>=.05 for v in scored),'neutral':sum(-.05<v<.05 for v in scored),'negative':sum(v<=-.05 for v in scored)},
        'scored':len(scored),'sentiment_method':'VADER English headline lexical baseline; not validated on political text'}
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    (out/'publications.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    (out/'corpus-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False),flush=True)
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root');p.add_argument('out');p.add_argument('--sentiment',action='store_true')
    a=p.parse_args()
    analyzer=None
    if a.sentiment:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        analyzer=SentimentIntensityAnalyzer()
    prepare(a.root,a.out,analyzer)
