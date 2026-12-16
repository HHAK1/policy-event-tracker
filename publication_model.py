"""Small real-headline baseline; publication type is not legal status."""
import json
from pathlib import Path
from collections import Counter

def load_labels():
    return json.loads((Path(__file__).parent/'data/publication_labels.json').read_text(encoding='utf-8'))

def evaluate(rows):
    from sklearn.pipeline import make_pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.dummy import DummyClassifier
    from sklearn.model_selection import GroupKFold,cross_val_predict
    from sklearn.metrics import classification_report,confusion_matrix
    X=[r['headline'] for r in rows]
    y=[r['label'] for r in rows]
    groups=[r['group'] for r in rows]
    splits=list(GroupKFold(n_splits=4).split(X,y,groups))
    for train,test in splits:
        assert not {groups[i] for i in train}&{groups[i] for i in test}
    model=make_pipeline(TfidfVectorizer(ngram_range=(1,2)),LogisticRegression(max_iter=1000,class_weight='balanced',random_state=42))
    baseline=DummyClassifier(strategy='most_frequent')
    labels=sorted(set(y))
    def score(estimator):
        pred=cross_val_predict(estimator,X,y,cv=splits)
        return {'metrics':classification_report(y,pred,labels=labels,zero_division=0,output_dict=True),'confusion_matrix':confusion_matrix(y,pred,labels=labels).tolist()}
    return {'samples':len(rows),'groups':len(set(groups)),'label_counts':dict(Counter(y)),'label_order':labels,'split':'4-fold group-held-out','model':score(model),'baseline':score(baseline)}

if __name__=='__main__':
    print(json.dumps(evaluate(load_labels()),indent=2))
