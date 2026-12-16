"""Compare independently completed labels; never turn missing labels into neutral."""
import argparse,csv,json
from annotation_sample import LABELS
def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('Duplicate IDs')
    return {r['id']:r for r in rows}
def compare(a,b):
    from sklearn.metrics import cohen_kappa_score,confusion_matrix
    if a.keys()!=b.keys():raise ValueError('Reviewers must use the same sample')
    ids=[]
    for k in a:
        if a[k]['headline']!=b[k]['headline'] or a[k]['source']!=b[k]['source']:raise ValueError('Mismatched text/source')
        for r in (a[k],b[k]):
            if r['tone'] and r['tone'] not in LABELS:raise ValueError('Unknown tone label')
        if a[k]['tone'] and b[k]['tone']:ids.append(k)
    if not ids:return {'paired_labels':0,'agreement':None,'kappa':None}
    x=[a[k]['tone'] for k in ids];y=[b[k]['tone'] for k in ids]
    labels=sorted(LABELS)
    kappa=float(cohen_kappa_score(x,y)) if len(set(x+y))>1 else None
    return {'paired_labels':len(ids),'agreement':sum(i==j for i,j in zip(x,y))/len(ids),'kappa':kappa,'labels':labels,'confusion_matrix':confusion_matrix(x,y,labels=labels).tolist(),'disagreement_ids':[k for k in ids if a[k]['tone']!=b[k]['tone']]}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('a');p.add_argument('b');args=p.parse_args()
    print(json.dumps(compare(read(args.a),read(args.b)),indent=2))
