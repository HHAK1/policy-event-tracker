"""Minimum modeled imported-input access recovery for simultaneous policy floors.
Run from any directory: python solve.py --input path/to/derived-input.json --out path/to/output.
"""
import argparse,json,csv
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from itertools import product
LEVELS=(70,80,85,90,95,100)
CUTS=(10,20,30)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--input',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
 a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 src=json.loads(a.input.read_text());raw=src['years']['2025'];names=src['names']
 Z,M,x,d,e,v,tax=[np.array(raw[k],float) for k in ['Z','M','x','d','e','v','tax']]
 n=len(x);inv=np.divide(1,x,out=np.zeros_like(x),where=x>0);A=Z*inv;B=M*inv;va=v*inv;cap=M.sum(1)
 assert np.max(abs(x-Z.sum(1)-d-e))<1e-6
 assert np.max(abs(x-Z.sum(0)-M.sum(0)-v-tax))<1e-6
 assert max(abs(np.linalg.eigvals(A)))<1
 # x,d,e,r; r is recovery of imported intermediate availability relative to the imposed cap.
 G=np.r_[va,np.zeros(3*n)];D=np.r_[np.zeros(n),np.ones(n),np.zeros(2*n)];E=np.r_[np.zeros(2*n),np.ones(n),np.zeros(n)]
 C=np.r_[np.zeros(3*n),np.ones(n)]
 eq=np.c_[np.eye(n)-A,-np.eye(n),-np.eye(n),np.zeros((n,n))]
 ub=np.vstack([np.c_[B,np.zeros((n,2*n)),-np.eye(n)],-np.vstack([G,D,E])])
 baseline=np.array([v.sum(),d.sum(),e.sum()])
 # Choose high-value imported categories (top five), plus utilities and other named sensitivity cases.
 selected=sorted(set(np.argsort(cap)[-5:].tolist()+[7,8,11,16,27,31]))
 selected=[i for i in selected if cap[i]>1e-8]
 cases=['all']+[f'c{i+1}' for i in selected]
 results={'schema':1,'year':2025,'source_sha256':src['source_sha256'],'levels':LEVELS,'cuts':CUTS,'names':names,'baseline_musd':baseline.tolist(),'cases':{},'method':'Minimize sum of restored imported intermediate availability, USD million valued at baseline; constrained by jointly specified minimum retention of GVA, domestic final use and exports.'}
 records=[]
 for case in cases:
  basecase={'name':'All imported intermediates' if case=='all' else names[int(case[1:])-1],'scenarios':{}}
  for cut in CUTS:
   loss=cap*cut/100 if case=='all' else np.eye(n)[int(case[1:])-1]*cap*cut/100
   available=cap-loss;bounds=list(zip(np.zeros(4*n),np.maximum(0,np.r_[x,d,e,loss])))
   grid={}
   for g,dom,ex in product(LEVELS,repeat=3):
    key=f'{g}/{dom}/{ex}'; floors=baseline*np.array([g,dom,ex])/100
    rhs=np.r_[available,-floors+1e-5]
    opt=linprog(C,A_ub=ub,b_ub=rhs,A_eq=eq,b_eq=np.zeros(n),bounds=bounds,method='highs')
    assert opt.success,(case,cut,key,opt.message)
    w=opt.x;recovery=w[3*n:];val=float(C@w)
    assert np.max(abs(eq@w))<2e-5 and np.max(ub@w-rhs)<2e-5
    assert np.min(w)>-2e-6 and np.max(w-np.r_[x,d,e,loss])<2e-5
    assert val>=-1e-6 and val<=loss.sum()+2e-5
    achieved=np.vstack([G,D,E])@w/baseline*100
    top=[[int(i),round(float(recovery[i]),4)] for i in np.argsort(recovery)[::-1] if recovery[i]>1e-5][:5]
    grid[key]=[round(val,5),[round(float(k),4) for k in achieved],top]
    records.append([case,cut,g,dom,ex,round(val,5),round(float(loss.sum()),5),*map(lambda z:round(float(z),4),achieved),json.dumps(top,separators=(',',':'))])
   assert abs(grid['100/100/100'][0]-loss.sum())<2e-3
   # Targets must have weakly increasing minimum modeled restoration.
   for g,dom,ex in product(range(len(LEVELS)),repeat=3):
    idx=[g,dom,ex]; low=grid['/'.join(str(LEVELS[i]) for i in idx)][0]
    for j in range(3):
     if idx[j]+1<len(LEVELS):
      hi=idx.copy();hi[j]+=1
      high=grid['/'.join(str(LEVELS[i]) for i in hi)][0]
      assert high+2e-5>=low
   basecase['scenarios'][str(cut)]={'lost_input_musd':round(float(loss.sum()),5),'grid':grid}
  results['cases'][case]=basecase
  print('validated',case,flush=True)
 with (a.out/'policy-decision-data.json').open('w') as f:json.dump(results,f,separators=(',',':'))
 with (a.out/'policy-decision-scenarios.csv').open('w') as f:
  wr=csv.writer(f);wr.writerow(['input','cut_pct','gva_floor_pct','domestic_use_floor_pct','export_floor_pct','minimum_recovery_musd','imposed_unavailable_musd','achieved_gva_pct','achieved_domestic_use_pct','achieved_exports_pct','illustrative_top_recoveries_index_musd']);wr.writerows(records)
 print('validated',len(records),'policy target combinations')
if __name__=='__main__':main()
