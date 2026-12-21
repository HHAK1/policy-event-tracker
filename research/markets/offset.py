"""Descriptive market-loss accounting and historical peak scenarios."""
import csv, json, math, sys
from pathlib import Path
from measure import EU, PRODUCTS, parse, write

YEARS=range(2017,2026)

def inputs(root):
    panel={}
    for p in PRODUCTS:
        for y in YEARS:
            body=(root/f'{p}-{y}.json').read_bytes()
            a=parse(body,p,y)
            rows=json.loads(body)['data']
            usd={r['partnerISO']:r['primaryValue'] for r in rows if r['partnerISO'] in a['weights']}
            kg={r['partnerISO']:r['netWgt'] for r in rows if r['partnerISO'] in usd}
            world=next(r for r in rows if not r['partnerCode'])
            clean=all(r['isNetWgtEstimated'] is False and r['netWgt'] and r['netWgt']>0 for r in rows)
            valid=clean and abs(math.fsum(kg.values())-world['netWgt'])<0.05
            if a['unassigned']:continue
            for scale,values in [('USD',usd),('kg',kg)]:
                if scale=='kg' and not valid:continue
                for unit in ('country','EU27 pooled'):
                    group={}
                    for k,v in values.items():
                        key='EU27' if unit!='country' and k in EU else k
                        group[key]=group.get(key,0)+v
                    panel[p,y,unit,scale]=group
    return panel

def leader(d):
    return min(d,key=lambda k:(-d[k],k))

def compare(a,b,k):
    loss=a[k]-b.get(k,0)
    other=sorted((a.keys()|b.keys())-{k})
    gains={j:b.get(j,0)-a.get(j,0) for j in other}
    positive=sum(max(v,0) for v in gains.values())
    negative=sum(min(v,0) for v in gains.values())
    net=positive+negative
    total=math.fsum(b.values())-math.fsum(a.values())
    assert abs(net-loss-total)<0.05
    return dict(loss=loss,other_gains=positive,other_declines=negative,other_net=net,
                total_change=total,offset=net/loss if loss>0 else None,
                full=int(total>=-0.005) if loss>0 else None,
                new_recorded=sum(b[j] for j in sorted(b.keys()-a.keys()) if j!=k))

def peaks(history,k):
    now=history[-1]
    others=sorted(set().union(*history)-{k})
    base=sum(now.get(j,0) for j in others)
    joint=max(sum(d.get(j,0) for j in others) for d in history)-base
    separate=sum(max(d.get(j,0) for d in history) for j in others)-base
    assert -0.01<=joint<=separate+0.01
    return dict(exposed=now[k],share=now[k]/sum(now.values()),joint_extra=joint,
                separate_extra=separate,joint_cover=min(1,joint/now[k]),
                separate_cover=min(1,separate/now[k]))

def run(root,out):
    panel=inputs(root)
    records=[];scenarios=[]
    for p in PRODUCTS:
        for unit in ('country','EU27 pooled'):
            def get(y,s):return panel.get((p,y,unit,s))
            for y in YEARS:
                if not get(y,'USD'):continue
                k=leader(get(y,'USD'))
                if y==2025:
                    for length in (3,5,9):
                        for s in ('USD','kg'):
                            hist=[get(t,s) for t in range(y-length+1,y+1)]
                            if all(hist):
                                scenarios.append(dict(hs6=p,unit=unit,leader=k,years=length,scale=s,**peaks(hist,k)))
                    continue
                a=get(y,'USD');b=get(y+1,'USD')
                if not b:continue
                change=compare(a,b,k)
                row=dict(hs6=p,unit=unit,base=y,leader=k,baseline=a[k],drop=change['loss']/a[k],**change)
                kg0=get(y,'kg');kg1=get(y+1,'kg')
                mass=compare(kg0,kg1,k) if kg0 and kg1 else {}
                for key in ('loss','other_net','offset','full'):row['kg_'+key]=mass.get(key)
                # First later year in which other destinations alone cover the
                # initial loss. End observation at the first missing year.
                follow=[]
                for t in range(y+1,2026):
                    if not get(t,'USD'):break
                    follow.append(compare(a,get(t,'USD'),k)['other_net'])
                row['observed_years']=len(follow)
                row['first_cover_years']=next((i for i,n in enumerate(follow,1) if n>=change['loss']-0.005),None) if change['loss']>0 else None
                records.append(row)
    out.mkdir(exist_ok=True,parents=True)
    write(out/'offsets.csv',records)
    write(out/'peaks.csv',scenarios)
    for u in ('country','EU27 pooled'):
        for threshold in (0,.1,.25):
            r=[x for x in records if x['unit']==u and x['drop']>threshold]
            m=[x for x in r if x['kg_offset'] is not None]
            print(u,threshold,len(r),sum(x['full'] for x in r),sum(x['other_net']>0 for x in r),len(m),sum(x['kg_full'] for x in m),sum(x['full'] for x in m))
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
