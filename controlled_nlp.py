"""Controlled bilingual classification benchmark; no real-speaker conclusions."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import platform

SCHEMA = 'apw-controlled-nlp-v1'
LABELS = {'speech_act': ['factual_claim','commitment','forecast','opinion'],
          'stance': ['support','oppose','conditional','no_stance']}
LANGUAGES = ('en','hy')
MODEL = 'intfloat/multilingual-e5-small'
REVISION = '614241f622f53c4eeff9890bdc4f31cfecc418b3'

def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False,
                                     separators=(',',':')).encode()).hexdigest()

def validate(data):
    if data['schema'] != SCHEMA or data['origin'] != 'researcher_authored_hypothetical':
        raise ValueError('Wrong dataset or missing synthetic origin')
    groups = {g['id']:g['split'] for g in data['groups']}
    if len(groups) != len(data['groups']) or set(groups.values()) != {'train','test'}:
        raise ValueError('Invalid group manifest')
    seen, seen_text, coverage = set(), set(), Counter()
    for r in data['rows']:
        if r['id'] in seen or groups.get(r['group']) != r['split']:
            raise ValueError('Duplicate ID or scenario crosses split')
        seen.add(r['id'])
        if r['task'] not in LABELS or r['label'] not in LABELS[r['task']] or r['language'] not in LANGUAGES:
            raise ValueError('Unknown label, task, or language')
        if not isinstance(r['text'],str) or not r['text'].strip():
            raise ValueError('Missing sentence')
        key = (r['task'],r['language'],r['text'].strip().casefold())
        if key in seen_text:
            raise ValueError('Duplicate example text')
        seen_text.add(key)
        if r['task']=='stance':
            if not isinstance(r['target'],str) or not r['target'].strip():
                raise ValueError('Stance requires a target proposition')
        elif r['target'] is not None:
            raise ValueError('Speech-act task must not be conditioned on a target')
        coverage[(r['group'],r['task'],r['language'],r['label'])] += 1
    expected = {(g,t,l,y) for g in groups for t,ys in LABELS.items() for l in LANGUAGES for y in ys}
    if set(coverage) != expected or any(n != 1 for n in coverage.values()):
        raise ValueError('Each scenario needs every task/label in both languages exactly once')
    return list(groups)

def input_text(row):
    # The target is part of the task, not the label; same across all four stances.
    return row['text'] if row['target'] is None else row['target'] + ' [SEP] ' + row['text']

def select(rows,task,training):
    train = [r for r in rows if r['task']==task and r['split']=='train' and
             (training=='bilingual' or r['language']=='en')]
    test = [r for r in rows if r['task']==task and r['split']=='test']
    if not train or not test or {r['group'] for r in train}&{r['group'] for r in test}:
        raise ValueError('Train/test contamination')
    return train,test

def score(y_true,y_pred,labels):
    from sklearn.metrics import accuracy_score, f1_score, confusion_matrix, precision_recall_fscore_support
    p,r,f,s = precision_recall_fscore_support(y_true,y_pred,labels=labels,zero_division=0)
    return {'n':len(y_true), 'accuracy':float(accuracy_score(y_true,y_pred)),
            'macro_f1':float(f1_score(y_true,y_pred,labels=labels,average='macro',zero_division=0)),
            'labels':labels, 'confusion':confusion_matrix(y_true,y_pred,labels=labels).tolist(),
            'per_class':{label:{'precision':float(p[i]),'recall':float(r[i]),'f1':float(f[i]),'support':int(s[i])} for i,label in enumerate(labels)}}

def model_embeddings(rows):
    from sentence_transformers import SentenceTransformer
    model=SentenceTransformer(MODEL,revision=REVISION,device='cpu',trust_remote_code=False)
    model.max_seq_length=256
    X=model.encode(['passage: '+input_text(r) for r in rows],batch_size=16,
                   normalize_embeddings=True,show_progress_bar=False)
    return {r['id']:x for r,x in zip(rows,X)}

def run(data, use_embeddings=False):
    import numpy as np
    import sklearn
    from sklearn.dummy import DummyClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    validate(data)
    rows=data['rows']
    vectors=model_embeddings(rows) if use_embeddings else None
    methods=['majority','word_tfidf','char_tfidf']+(['e5_logreg'] if vectors is not None else [])
    metrics,predictions=[],[]
    for task,labels in LABELS.items():
        for training in ('bilingual','english_only'):
            train,test=select(rows,task,training)
            y=[r['label'] for r in train]
            tx=[input_text(r) for r in train];vx=[input_text(r) for r in test]
            for method in methods:
                if method=='majority':
                    estimator=DummyClassifier(strategy='most_frequent')
                    pred=estimator.fit(np.zeros((len(train),1)),y).predict(np.zeros((len(test),1)))
                elif method=='e5_logreg':
                    estimator=LogisticRegression(C=1.0,max_iter=1000,random_state=42)
                    pred=estimator.fit(np.stack([vectors[r['id']] for r in train]),y).predict(np.stack([vectors[r['id']] for r in test]))
                else:
                    tfidf=(TfidfVectorizer(analyzer='word',ngram_range=(1,2),sublinear_tf=True) if method=='word_tfidf'
                           else TfidfVectorizer(analyzer='char',ngram_range=(3,5),sublinear_tf=True))
                    estimator=make_pipeline(tfidf,LogisticRegression(C=1.0,max_iter=1000,random_state=42))
                    pred=estimator.fit(tx,y).predict(vx)
                for lang in LANGUAGES:
                    ii=[i for i,r in enumerate(test) if r['language']==lang]
                    result=score([test[i]['label'] for i in ii],[str(pred[i]) for i in ii],labels)
                    metrics.append(dict(result,task=task,training=training,method=method,language=lang,
                                        train_n=len(train),test_groups=len({test[i]['group'] for i in ii})))
                for r,p in zip(test,pred):
                    predictions.append({'id':r['id'],'group':r['group'],'task':task,'language':r['language'],
                                        'training':training,'method':method,'expected':r['label'],'predicted':str(p)})
    return {'schema':'apw-controlled-nlp-results-v1','dataset_sha256':digest(data),
            'origin': data['origin'],'rows':len(rows),'groups':len(data['groups']),
            'train_groups':sorted(g['id'] for g in data['groups'] if g['split']=='train'),
            'test_groups':sorted(g['id'] for g in data['groups'] if g['split']=='test'),
            'environment': {'python':platform.python_version(),'sklearn':sklearn.__version__,
                            'numpy':np.__version__},
            'embedding':{'name':MODEL,'revision':REVISION} if vectors is not None else None,
            'metrics':metrics,'predictions':predictions}

def verify_report(data, report):
    """Dependency-free validation of the frozen results at website build time."""
    validate(data)
    if (report['schema'] != 'apw-controlled-nlp-results-v1' or
        report['dataset_sha256'] != digest(data) or report['origin'] != data['origin'] or
        report['rows'] != len(data['rows']) or report['groups'] != len(data['groups'])):
        raise ValueError('Results do not match benchmark')
    if report['embedding'] not in (None, {'name':MODEL,'revision':REVISION}):
        raise ValueError('Unexpected embedding provenance')
    methods={'majority','word_tfidf','char_tfidf'}|({'e5_logreg'} if report['embedding'] else set())
    test={r['id']:r for r in data['rows'] if r['split']=='test'}
    expected={(task,train,method,lang) for task in LABELS for train in ('bilingual','english_only')
              for method in methods for lang in LANGUAGES}
    by_key={}
    for p in report['predictions']:
        r=test.get(p['id'])
        key=(p['task'],p['training'],p['method'],p['language'])
        if (not r or key not in expected or
            any(p[k]!=r[k] for k in ('group','task','language')) or
            p['expected']!=r['label'] or p['predicted'] not in LABELS[r['task']]):
            raise ValueError('Invalid prediction export')
        if p['id'] in by_key.setdefault(key,{}):
            raise ValueError('Duplicate prediction')
        by_key[key][p['id']]=p
    if set(by_key)!=expected:
        raise ValueError('Missing prediction groups')
    observed=set()
    for m in report['metrics']:
        key=(m['task'],m['training'],m['method'],m['language'])
        if key not in expected or key in observed:
            raise ValueError('Unexpected or duplicated metric')
        observed.add(key)
        labels=LABELS[m['task']]
        subset={r['id'] for r in test.values() if r['task']==m['task'] and r['language']==m['language']}
        pred=by_key[key]
        if set(pred)!=subset or m['n']!=len(subset) or m['labels']!=labels:
            raise ValueError('Test coverage or labels do not match')
        expected_train,_=select(data['rows'],m['task'],m['training'])
        if m['train_n']!=len(expected_train) or m['test_groups']!=len({test[i]['group'] for i in subset}):
            raise ValueError('Invalid sample counts')
        cross=Counter((p['expected'],p['predicted']) for p in pred.values())
        matrix=[[cross[x,y] for y in labels] for x in labels]
        accuracy=sum(matrix[i][i] for i in range(len(labels)))/len(subset)
        fs=[]
        for i,label in enumerate(labels):
            tp=matrix[i][i]; support=sum(matrix[i]); predicted=sum(row[i] for row in matrix)
            precision=tp/predicted if predicted else 0
            recall=tp/support if support else 0
            f1=2*tp/(support+predicted) if support+predicted else 0
            fs.append(f1)
            item=m['per_class'][label]
            if item['support']!=support or any(abs(item[k]-v)>1e-8 for k,v in
                    [('f1',f1),('recall',recall),('precision',precision)]):
                raise ValueError('Invalid class metrics')
        if (m['confusion']!=matrix or abs(m['accuracy']-accuracy)>1e-8 or
            abs(m['macro_f1']-sum(fs)/len(fs))>1e-8):
            raise ValueError('Invalid aggregate metrics')
    if observed!=expected:
        raise ValueError('Missing evaluation rows')
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--data',default='data/nlp_challenge.json')
    p.add_argument('--output',required=True)
    p.add_argument('--embeddings',action='store_true')
    a=p.parse_args()
    out=run(json.loads(Path(a.data).read_text(encoding='utf-8')),a.embeddings)
    Path(a.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for r in out['metrics']:
        print(r['task'],r['training'],r['method'],r['language'],r['n'],round(r['macro_f1'],4),round(r['accuracy'],4),flush=True)

if __name__=='__main__':
    main()
