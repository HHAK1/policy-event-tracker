"""Fixed bilingual publication-genre benchmark, with chronological holdouts.

Targets are the observed archive section labels (not speech acts or stance).
Inputs are only the collected listing anchors, never the URL / office / date.
Exact normalized duplicate titles are conservatively retained only at their
earliest date within a language; this tests novel anchors, not all publications.
"""
import argparse,json,hashlib,re
from collections import Counter
from pathlib import Path
from corpus_atlas import normalized, corpus_fingerprint
from corpus_audit import url_family

LABELS=('statements-and-messages','interviews-and-press-conferences')
CUTOFFS=('2020-01-01','2022-01-01','2024-01-01')

def partitions(rows,language):
    candidates=sorted((r for r in rows if r['language']==language and r['section'] in LABELS and r['publication_date']<CUTOFFS[2]),key=lambda r:(r['publication_date'],r['source']))
    parts={'train':[],'validation':[],'test':[]};excluded=Counter();seen=set();families=set()
    for r in candidates:
        d=r['publication_date'];split='train' if d<CUTOFFS[0] else 'validation' if d<CUTOFFS[1] else 'test'
        text=' '.join(normalized(r['headline'][:400]).split());fam=url_family(r['source'])
        if not text or text in seen or fam in families:excluded[split]+=1;continue
        seen.add(text);families.add(fam)
        parts[split].append(dict(source=r['source'],date=d,section=r['section'],text=text))
    return parts,dict(excluded),len(candidates)

GENRE_CUES={
 'en':re.compile(r'(?<!\w)(?:interview\w*|press\s+conference\w*|question\w*|answer\w*|speech\w*|statement\w*|message\w*|address\w*|remark\w*)(?!\w)'),
 'hy':re.compile(r'(?<!\w)(?:հարցազրույց\w*|ասուլիս\w*|հարց\w*|պատասխան\w*|ելույթ\w*|հայտարար\w*|ուղերձ\w*|խոսք\w*)(?!\w)')
}
def mask_genre(text,language):
    return GENRE_CUES[language].sub(' ',text)

def run(rows):
    import sklearn
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.metrics import accuracy_score, f1_score, confusion_matrix, balanced_accuracy_score
    result={'schema':'apw-genre-benchmark-v1','source_sha256':corpus_fingerprint(rows),'labels':list(LABELS),'cutoffs':list(CUTOFFS),'sklearn':sklearn.__version__,'languages':[]}
    for l in ('en','hy'):
        parts,excluded,total=partitions(rows,l)
        y=[r['section'] for r in parts['train']];x=[r['text'] for r in parts['train']]
        major=Counter(y).most_common(1)[0][0]
        models={
            'word_tfidf':make_pipeline(TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=24000,sublinear_tf=True),LogisticRegression(C=2,class_weight='balanced',max_iter=1000,random_state=42)),
            'char_tfidf':make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=2,max_features=35000,sublinear_tf=True),LogisticRegression(C=2,class_weight='balanced',max_iter=1000,random_state=42))}
        models['char_masked']=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=2,max_features=35000,sublinear_tf=True),LogisticRegression(C=2,class_weight='balanced',max_iter=1000,random_state=42))
        for name,model in models.items():model.fit([mask_genre(t,l) for t in x] if name=='char_masked' else x,y)
        report={'language':l,'candidates':total,'duplicate_excluded':excluded,
                'splits':{s:{'n':len(ds),'labels':dict(Counter(r['section'] for r in ds)),'earliest':ds[0]['date'],'latest':ds[-1]['date']} for s,ds in parts.items()},'results':[]}
        for split in ('validation','test'):
            ds=parts[split];truth=[r['section'] for r in ds];input_=[r['text'] for r in ds]
            for name in ('majority',*models):
                pred=[major]*len(ds) if name=='majority' else models[name].predict([mask_genre(t,l) for t in input_] if name=='char_masked' else input_).tolist()
                mistakes=[dict(source=d['source'],date=d['date'],actual=t,predicted=p) for d,t,p in zip(ds,truth,pred) if t!=p]
                report['results'].append({'split':split,'method':name,'n':len(ds),'accuracy':round(float(accuracy_score(truth,pred)),6),
                   'macro_f1':round(float(f1_score(truth,pred,labels=LABELS,average='macro',zero_division=0)),6),
                   'balanced_accuracy':round(float(balanced_accuracy_score(truth,pred)),6),
                   'confusion':confusion_matrix(truth,pred,labels=LABELS).tolist(),
                   'errors':mistakes})
        result['languages'].append(report)
    return result

def verify(rows,report):
    if report['source_sha256']!=corpus_fingerprint(rows) or report['labels']!=list(LABELS) or report['cutoffs']!=list(CUTOFFS):raise ValueError('Benchmark provenance mismatch')
    if report.get('schema')!='apw-genre-benchmark-v1' or sorted(x['language'] for x in report['languages'])!=['en','hy']:raise ValueError('Benchmark schema or language mismatch')
    for l in report['languages']:
        keys=[(r['split'],r['method']) for r in l['results']]
        expected={(s,m) for s in ('validation','test') for m in ('majority','word_tfidf','char_tfidf','char_masked')}
        if len(keys)!=len(expected) or set(keys)!=expected:raise ValueError('Incomplete benchmark methods')
        parts,excluded,total=partitions(rows,l['language'])
        if total!=l['candidates'] or excluded!=l['duplicate_excluded']:raise ValueError('Partition count mismatch')
        for s,ds in parts.items():
            if l['splits'][s]['n']!=len(ds) or l['splits'][s]['labels']!=dict(Counter(r['section'] for r in ds)):raise ValueError('Split mismatch')
        for r in l['results']:
            ds=parts[r['split']];lookup={d['source']:d for d in ds}
            if r['n']!=len(ds) or sum(map(sum,r['confusion']))!=len(ds):raise ValueError('Confusion mismatch')
            errors=r['errors']; seen=set()
            for e in errors:
                d=lookup[e['source']]
                if e['source'] in seen or e['actual']!=d['section'] or e['date']!=d['date'] or e['predicted']==e['actual'] or e['predicted'] not in LABELS:raise ValueError('Error rows mismatch')
                seen.add(e['source'])
            computed=[[0,0],[0,0]]
            by_error={e['source']:e['predicted'] for e in errors}
            for d in ds:computed[LABELS.index(d['section'])][LABELS.index(by_error.get(d['source'],d['section']))]+=1
            if computed!=r['confusion']:raise ValueError('Error rows do not reproduce confusion')
            cm=r['confusion']; n=len(ds);diag=cm[0][0]+cm[1][1]
            f=sum((2*cm[i][i]/(sum(cm[i])+sum(row[i] for row in cm))) if sum(cm[i])+sum(row[i] for row in cm) else 0 for i in range(2))/2
            ba=sum(cm[i][i]/sum(cm[i]) if sum(cm[i]) else 0 for i in range(2))/2
            if abs(r['accuracy']-diag/n)>1e-6 or abs(r['macro_f1']-f)>1e-6 or abs(r['balanced_accuracy']-ba)>1e-6:raise ValueError('Metric mismatch')
    return True

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive');p.add_argument('output');p.add_argument('--verify',action='store_true');a=p.parse_args()
    rows=json.loads(Path(a.archive).read_text(encoding='utf-8'))
    if a.verify:verify(rows,json.loads(Path(a.output).read_text(encoding='utf-8')));print('Genre benchmark verified');return
    r=run(rows);Path(a.output).write_text(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    verify(rows,r)
    for l in r['languages']:
        print(l['language'],l['splits'],l['duplicate_excluded'],[(v['split'],v['method'],v['macro_f1'],v['accuracy']) for v in l['results']],flush=True)
if __name__=='__main__':main()
