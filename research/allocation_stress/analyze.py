import argparse, csv, hashlib, json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from openpyxl import load_workbook
P=Path(__file__).parent
YEARS=[2017,2021,2024,2025]
def extract(path):
    w=load_workbook(path,data_only=True)
    data={'source_sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),'years':{}}
    for y in YEARS:
        r=list(w[str(y)].values)
        data['names']=[i[0] for i in r[7:42]]
        data['years'][str(y)]={k:np.asarray(a,float).tolist() for k,a in {
            'Z':[i[3:38] for i in r[7:42]],'M':[i[3:38] for i in r[42:77]],
            'x':[i[44] for i in r[7:42]],'e':[i[43] for i in r[7:42]],
            'd':np.array([i[38:43] for i in r[7:42]],float).sum(1),
            'v':r[83][3:38],'tax':r[79][3:38]}.items()}
    return data
def solve_year(raw, null=False):
    Z,M,x0,e0,d0,v0,tax=[np.array(raw[k]) for k in ('Z','M','x','e','d','v','tax')]
    n=len(x0); tol=1e-6
    assert np.max(abs(x0-Z.sum(1)-d0-e0))<tol
    assert np.max(abs(x0-Z.sum(0)-M.sum(0)-v0-tax))<tol
    assert min(d0.min(),e0.min(),Z.min(),M.min(),v0.min())>=-tol
    assert np.max(abs(Z[:,x0==0]),initial=0)<tol and np.max(abs(M[:,x0==0]),initial=0)<tol
    if null: Z=np.outer(Z.sum(1),Z.sum(0))/Z.sum()
    inv=np.divide(1,x0,out=np.zeros_like(x0),where=x0>0)
    A=Z*inv; B=M*inv; v=v0*inv
    assert max(abs(np.linalg.eigvals(A)))<1
    cap0=M.sum(1); eq=np.concatenate((np.eye(n)-A,-np.eye(n),-np.eye(n)),axis=1)
    ub=np.concatenate((B,np.zeros((n,2*n))),axis=1)
    bounds=list(zip(np.zeros(3*n),np.maximum(0,np.r_[x0,d0,e0])))
    G=np.r_[v,np.zeros(2*n)]; D=np.r_[np.zeros(n),np.ones(n),np.zeros(n)]
    def opt(c,cap,extra=None):
        mat=ub if extra is None else np.vstack([ub,extra[0]])
        rhs=cap if extra is None else np.r_[cap,extra[1]]
        r=linprog(-c,A_ub=mat,b_ub=rhs,A_eq=eq,b_eq=np.zeros(n),bounds=bounds,method='highs')
        assert r.success,r.message
        return r.x
    def run(h,product,rule):
        cap=cap0.copy()
        if product=='all':cap*=1-h
        else:cap[int(product[1:])-1]*=1-h
        if rule=='uniform':
            # x=r*x0 exactly from Leontief balance; proportional allocation.
            ratios=np.divide(cap,cap0,out=np.ones(n),where=cap0>1e-12)
            sol=np.r_[x0,d0,e0]*min(1,ratios.min())
        elif rule=='gva':sol=opt(G,cap)
        else:
            best=opt(D,cap);sol=opt(G,cap,(-D,-D@best+1e-3))
        assert np.max(abs(eq@sol))<1e-5 and np.max(ub@sol-cap)<1e-5
        assert np.min(sol)>-1e-6 and np.max(sol-np.r_[x0,d0,e0])<1e-5
        a,b,c=np.split(sol,3)
        return {'gva':float(v@a),'domestic':float(b.sum()),'exports':float(c.sum()),'output':float(a.sum()),'sectors':(v*(x0-a)).tolist()}
    base={'gva':float(v0.sum()),'domestic':float(d0.sum()),'exports':float(e0.sum()),'output':float(x0.sum())}
    for rule in ('uniform','gva','domestic'):
        z=run(0,'all',rule)
        assert all(abs(z[k]-base[k])<0.01 for k in base),(rule,z,base)
    return run,base,cap0
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--workbook');parser.add_argument('--output',default=str(P/'output'));args=parser.parse_args()
    if args.workbook:
        inp=extract(args.workbook);(P/'derived-input.json').write_text(json.dumps(inp,separators=(',',':')))
    else:inp=json.loads((P/'derived-input.json').read_text())
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    result={'schema':1,'source_sha256':inp['source_sha256'],'names':inp['names'],'years':{},'rules':['uniform','gva','domestic'],'haircuts':[10,20,30]}
    rows=[]
    for y,raw in inp['years'].items():
        run,base,cap=solve_year(raw);null,_,_=solve_year(raw,True)
        entries={}
        for product in ['all']+[f'c{i+1}' for i,c in enumerate(cap) if c>1e-8]:
            entries[product]={}
            for h in (10,20,30):
                vals={}
                for rule in result['rules']:
                    v=run(h/100,product,rule); metrics={k:round(100*v[k]/base[k],5) for k in base}
                    if rule=='gva': metrics['null_gva']=round(100*null(h/100,product,rule)['gva']/base['gva'],5)
                    vals[rule]={**metrics,'top_sectors':[[int(i),round(v['sectors'][i],4)] for i in np.argsort(v['sectors'])[-5:][::-1]]}
                    rows.append(dict(year=y,product=product,cut_pct=h,rule=rule,**metrics,gva_shortfall_musd=round(base['gva']-v['gva'],5)))
                entries[product][str(h)]=vals
        result['years'][y]={'baseline':base,'import_caps_musd':cap.tolist(),'scenarios':entries}
    (out/'allocation-stress-data.json').write_text(json.dumps(result,separators=(',',':')))
    with (out/'allocation-stress.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=['year','product','cut_pct','rule','gva','domestic','exports','output','null_gva','gva_shortfall_musd']);writer.writeheader();writer.writerows(rows)
    print('validated',len(rows),'allocations + null comparisons')
if __name__=='__main__':main()
