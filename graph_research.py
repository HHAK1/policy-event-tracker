"""Reproducible, evidence-linked agenda networks and parliamentary voting games.
No relationship in the agenda layer is an inferred alliance, sentiment, or causal effect.
"""
from __future__ import annotations
import argparse, itertools, json, math, heapq
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.stats import hypergeom

WINDOWS=[("all",2008,2026),("2008–12",2008,2012),("2013–17",2013,2017),("2018–21",2018,2021),("2022–25",2022,2025),("2026",2026,2026)]
ALPHA=.10
MIN_SUPPORT=3

def pair_key(a,b): return tuple(sorted((a,b)))

def primary(f):
    return min(f['editions'],key=lambda x:(x['language']!='hy',x['source']))

def block(f,e):
    return (f['date'][:4], f['office'], f['id'].split('/')[1],e['language'],len(set(e['tags'])))

@lru_cache(maxsize=40000)
def pmf(n,a,b):
    # Distribution on integer overlap; lower bound may exceed zero.
    x=np.arange(max(0,a+b-n),min(a,b)+1)
    return int(x[0]), np.asarray(hypergeom.pmf(x,n,a,b),dtype=float)

def tail(blocks, observed):
    dist=np.array([1.]); shift=0; expected=0.
    for n,a,b in blocks:
        if not a or not b: continue
        expected+=a*b/n
        offset, pdf=pmf(n,min(a,b),max(a,b))
        dist=np.convolve(dist,pdf);shift+=offset
    p=float(dist[max(0,observed-shift):].sum()) if observed>shift else 1.
    return min(1.,max(0.,p)),expected

def adjust(pvalues,by=False):
    """BH / BY step-up adjusted p-values, retaining all tests."""
    m=len(pvalues)
    if not m:return []
    factor=sum(1/i for i in range(1,m+1)) if by else 1
    order=sorted(range(m),key=lambda i:(pvalues[i],i))
    result=[1.]*m;last=1.
    for rank in range(m,0,-1):
        i=order[rank-1];last=min(last,pvalues[i]*m*factor/rank);result[i]=min(1.,last)
    return result

def graph_metrics(edges):
    """Weighted betweenness via Brandes/Dijkstra, and greedy modularity."""
    adj=defaultdict(dict)
    for e in edges:
        a,b=e['a'],e['b'];w=e.get('fractional',e['observed'])
        adj[a][b]=w;adj[b][a]=w
    nodes=sorted(adj);n=len(nodes)
    score=dict.fromkeys(nodes,0.)
    for s in nodes:
        stack=[];prev={v:[] for v in nodes};path=dict.fromkeys(nodes,0.);path[s]=1.
        dist=dict.fromkeys(nodes,math.inf);dist[s]=0.;pq=[(0.,s)]
        while pq:
            d,v=heapq.heappop(pq)
            if d>dist[v]+1e-12:continue
            stack.append(v)
            for w,weight in sorted(adj[v].items()):
                nd=d+1./weight
                if nd<dist[w]-1e-12:
                    dist[w]=nd;heapq.heappush(pq,(nd,w));prev[w]=[v];path[w]=path[v]
                elif abs(nd-dist[w])<=1e-12:
                    prev[w].append(v);path[w]+=path[v]
        delta=dict.fromkeys(nodes,0.)
        while stack:
            w=stack.pop()
            for v in prev[w]:delta[v]+=path[v]/path[w]*(1+delta[w])
            if w!=s:score[w]+=delta[w]
    den=(n-1)*(n-2) if n>2 else 1
    strength={v:sum(adj[v].values()) for v in nodes};tw=sum(strength.values())
    groups=[{v} for v in nodes]
    def delta_merge(a,b):
        cross=sum(adj[v].get(w,0) for v in a for w in b)
        return 2*cross/tw-2*sum(strength[v] for v in a)*sum(strength[v] for v in b)/tw**2
    while tw and len(groups)>1:
        gain,i,j=max((delta_merge(groups[i],groups[j]),i,j) for i in range(len(groups)) for j in range(i+1,len(groups)))
        if gain<=1e-12:break
        groups[i]|=groups[j];groups.pop(j)
    groups=sorted((sorted(g) for g in groups),key=lambda g:(-len(g),g))
    membership={v:i for i,g in enumerate(groups) for v in g}
    modularity=sum(sum(adj[v].get(w,0) for v in g for w in g)/tw-(sum(strength[v] for v in g)/tw)**2 for g in groups) if tw else None
    # Degeneracy peeling and participation coefficient: descriptive structural roles.
    remaining=set(nodes);core={};k=0
    while remaining:
        v=min(remaining,key=lambda u:(sum(w in remaining for w in adj[u]),u))
        k=max(k,sum(w in remaining for w in adj[v]));core[v]=k;remaining.remove(v)
    def participation(v):
        shares=Counter()
        for u,w in adj[v].items():shares[membership[u]]+=w
        return 1-sum((x/strength[v])**2 for x in shares.values())
    def components(removed=None):
        left=set(nodes)-{removed};groups=[]
        while left:
            q=[min(left)];left.remove(q[0]);total=0
            while q:
                v=q.pop();total+=1
                for u in adj[v]:
                    if u in left:left.remove(u);q.append(u)
            groups.append(total)
        return len(groups),max(groups,default=0)
    before=components()[0]
    return {'nodes':[{'id':v,'degree':len(adj[v]),'strength':round(strength[v],6),'betweenness':round(score[v]/den,6),'community':membership[v],'core':core[v],'participation':round(participation(v),6),'articulation':components(v)[0]>before} for v in nodes],'communities':groups,'modularity':round(modularity,6) if modularity is not None else None,'components':before}

def make_window(families,nodes,lo,hi):
    subset=[f for f in families if lo<=int(f['date'][:4])<=hi]
    counts=Counter();fractional=Counter();primary_counts=Counter();multis=Counter();by_block=defaultdict(list);evidence=defaultdict(list);paired_hy=Counter();paired_en=Counter();paired_both=Counter()
    for f in subset:
        e=primary(f);tags=sorted(set(e['tags']));primary_counts.update(tags)
        if len(tags)>=2:
            by_block[block(f,e)].append(tags);multis.update(tags)
            for a,b in itertools.combinations(tags,2):
                counts[a,b]+=1;fractional[a,b]+=1/math.comb(len(tags),2)
                evidence[a,b].append({'date':f['date'],'office':f['office'],'source':e['source'],'language':e['language']})
        ed={x['language']:x['tags'] for x in f['editions']}
        if 'en' in ed and 'hy' in ed:
            ep=set(itertools.combinations(sorted(set(ed['en'])),2));hp=set(itertools.combinations(sorted(set(ed['hy'])),2))
            paired_en.update(ep);paired_hy.update(hp);paired_both.update(ep&hp)
    margins=[(len(tags),Counter(t for row in tags for t in row)) for tags in by_block.values()]
    pairs=list(itertools.combinations(sorted(nodes),2))
    results=[]
    for a,b in pairs:
        obs=counts[a,b];p,exp=tail([(n,c[a],c[b]) for n,c in margins],obs)
        results.append({'a':a,'b':b,'observed':obs,'fractional':round(fractional[a,b],8),'expected':exp,'p':p})
    return dict(start=lo,end=hi,families=len(subset),matched=sum(bool(primary(f)['tags']) for f in subset),
        multi=sum(len(primary(f)['tags'])>=2 for f in subset),office=dict(Counter(f['office'] for f in subset)),
        languages=dict(Counter(primary(f)['language'] for f in subset)),paired=sum(len({e['language'] for e in f['editions']})==2 for f in subset),
        blocks=len(margins),mentions=dict(primary_counts),multi_mentions=dict(multis),_tests=results,_evidence=evidence,_en=paired_en,_hy=paired_hy,_both=paired_both)

def jsd(a,b):
    keys=set(a)|set(b);sa=sum(a.values());sb=sum(b.values())
    if not sa or not sb:return None
    ans=0.
    for k in keys:
        p=a.get(k,0)/sa;q=b.get(k,0)/sb;m=(p+q)/2
        if p:ans+=.5*p*math.log2(p/m)
        if q:ans+=.5*q*math.log2(q/m)
    return round(math.sqrt(max(0,ans)),6)

def compile_research(data):
    ids={n['id'] for n in data['nodes']}
    windows=[dict(id=k,**make_window(data['families'],ids,lo,hi)) for k,lo,hi in WINDOWS]
    tests=[e for w in windows for e in w['_tests']]
    for e,q,b in zip(tests,adjust([e['p'] for e in tests]),adjust([e['p'] for e in tests],True)):
        e['q_bh']=q;e['q_by']=b
    for w in windows:
        vals=w.pop('_tests');evidence=w.pop('_evidence');en=w.pop('_en');hy=w.pop('_hy');both=w.pop('_both')
        w['tested']=len(vals);w['observed_pairs']=sum(e['observed']>0 for e in vals)
        edges=[]
        for e in vals:
            if not e['observed']:continue
            k=e['a'],e['b'];exp=e['expected']
            e.update(lift=round(e['observed']/exp,5) if exp else None,expected=round(exp,6),supported=e['observed']>=MIN_SUPPORT and e['q_by']<=ALPHA and e['observed']>exp,
                paired_en=en[k],paired_hy=hy[k],paired_both=both[k],evidence=sorted(evidence[k],key=lambda x:(x['date'],x['source']),reverse=True)[:8])
            edges.append(e)
        w['edges']=sorted(edges,key=lambda e:(not e['supported'],e['q_by'],-e['observed'],e['a'],e['b']))
        w['backbone']=sum(e['supported'] for e in edges)
        w['backbone_metrics']=graph_metrics([e for e in edges if e['supported']])
        w['metrics']=graph_metrics([e for e in edges if e['observed']>=MIN_SUPPORT])
    intl={n['id'] for n in data['nodes'] if n['kind'] in {'country','institution'}}
    def vector(w):return {(e['a'],e['b']):e['observed'] for e in w['edges'] if e['a'] in intl and e['b'] in intl}
    shifts=[]
    for a,b in zip(windows[1:],windows[2:]):
        av,bv=vector(a),vector(b);sa,sb=sum(av.values()),sum(bv.values());changes=[]
        if sa and sb:
            for k in sorted(set(av)|set(bv)):
                prev=av.get(k,0);new=bv.get(k,0)
                changes.append({'a':k[0],'b':k[1],'before':prev,'after':new,'before_share':round(100*prev/sa,4),'after_share':round(100*new/sb,4),'change_pp':round(100*(new/sb-prev/sa),4)})
        shifts.append({'before':a['id'],'after':b['id'],'distance':jsd(av,bv) if min(sa,sb)>=30 else None,'attention_distance':jsd({n:a['mentions'].get(n,0) for n in intl},{n:b['mentions'].get(n,0) for n in intl}),'before_incidences':sa,'after_incidences':sb,
                       'gainers':sorted([e for e in changes if e['change_pp']>0],key=lambda e:(-e['change_pp'],e['a'],e['b']))[:5] if min(sa,sb)>=30 else [],'decliners':sorted([e for e in changes if e['change_pp']<0],key=lambda e:(e['change_pp'],e['a'],e['b']))[:5] if min(sa,sb)>=30 else []})
    return {'schema':'apw-graph-research-v1','archive_sha256':data['archive_sha256'],'latest_date':max(f['date'] for f in data['families']),
            'nodes':data['nodes'],'families':len(data['families']),'all_tests':len(tests),'alpha':ALPHA,'min_support':MIN_SUPPORT,'windows':windows,'shifts':shifts,
            'elections':data['elections']['elections']}

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');p.add_argument('--verify',action='store_true');a=p.parse_args()
    d=compile_research(json.loads(Path(a.input).read_text()))
    out=Path(a.output);encoded=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    if a.verify:
        if json.loads(out.read_text())!=d:raise ValueError('Graph research replay mismatch')
    else:out.write_text(encoded+'\n')
    print('Families:',d['families'],'Tests:',d['all_tests'])
    for w in d['windows']:print(w['id'],w['families'],'multi',w['multi'],'pairs',w['observed_pairs'],'backbone',w['backbone'])
if __name__=='__main__':main()
