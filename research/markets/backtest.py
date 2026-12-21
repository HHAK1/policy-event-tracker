"""Rolling-origin benchmark. Condition on observed loss size, never future alternative sales."""
from offset import inputs,compare,leader,peaks,write
from pathlib import Path
import sys

def run(panel):
    rows=[]
    for (p,y,u,s),a in panel.items():
        if s!='USD':continue
        history=[panel.get((p,t,u,s)) for t in (y-2,y-1,y)]
        b=panel.get((p,y+1,u,s))
        if not b or not all(history):continue
        k=leader(a)
        result=compare(a,b,k)
        if result['loss']<=0:continue
        caps=peaks(history,k)
        rows.append(dict(hs6=p,base=y,unit=u,leader=k,loss=result['loss'],
                         joint=caps['joint_extra'],separate=caps['separate_extra'],
                         actual=result['full'],net=result['other_net']))
    return rows

if __name__=='__main__':
    rows=run(inputs(Path(sys.argv[1])))
    write(Path(sys.argv[2])/'backtest.csv',rows)
    for u in ('country','EU27 pooled'):
        for method in ('joint','separate'):
            r=[x for x in rows if x['unit']==u]
            print(u,method,'TN FP FN TP',*[sum((x[method]>=x['loss'])==pred and x['actual']==obs for x in r) for obs in (0,1) for pred in (0,1)])
