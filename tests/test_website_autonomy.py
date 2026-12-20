"""Independent LP implementation tests the browser's closed-form frontier."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]

class AutonomyLP(unittest.TestCase):
    def test_asset_integration(self):
        from build_site import build
        with tempfile.TemporaryDirectory() as out:
            dest=build(out)
            for name in ("autonomy-core.js","autonomy-ui.js"):
                self.assertEqual((dest/name).read_bytes(),(ROOT/"site"/name).read_bytes())
            self.assertIn('id="autonomy-workspace"',(dest/"index.html").read_text())

    def test_independent_lp(self):
        js = """
const fs=require('fs'),z=require('zlib'),C=require('./site/autonomy-core.js');
const d=JSON.parse(z.gunzipSync(fs.readFileSync('data/sector_trade.json.gz')));
const specs=[[2024,'industrial','history',3,.1,'ALL'],[2024,'industrial','history',3,.1,'RUS'],
[2024,'essential','history',3,.1,'ALL'],[2025,'essential','current',5,.02,'ALL'],
[2023,'all','history',2,.25,'ALL'],[2021,'broad','current',1,.5,'ALL']];
console.log(JSON.stringify(specs.map(([y,b,mode,m,B,target])=>{
 const p=C.network(d,y,b,mode,m);return {p,B,target,limit:C.optimize(p,B,target).limit};
})));
"""
        rows=json.loads(subprocess.check_output(['node','-e',js],cwd=ROOT,text=True))
        for item in rows:
            products=item['p']; B=item['B']; target=item['target']
            flat=[(j,l) for j,p in enumerate(products) for l in p['lanes']]
            n=len(flat); total=sum(p['d'] for p in products)
            # x per lane, scale-free ceiling z, t per lane for decrease.
            z=n; nvars=2*n+1
            obj=np.zeros(nvars);obj[z]=1
            Aeq=np.zeros((len(products),nvars));A=[];rhs=[]
            for i,(j,l) in enumerate(flat):
                Aeq[j,i]=1
                if target=='ALL' or l['country']==target:
                    row=np.zeros(nvars);row[i]=1;row[z]=-1;A.append(row);rhs.append(0)
                row=np.zeros(nvars);row[i]=-1;row[n+1+i]=-1;A.append(row);rhs.append(-l['b'])
            row=np.zeros(nvars)
            row[n+1:]=[products[j]['d']/total for j,_ in flat]
            A.append(row);rhs.append(B)
            bounds=[(0,l['u']) for _,l in flat]+[(0,1)]+[(0,1)]*n
            fit=linprog(obj,A_ub=np.asarray(A),b_ub=np.asarray(rhs),A_eq=Aeq,
                        b_eq=np.ones(len(products)),bounds=bounds, method='highs')
            self.assertTrue(fit.success,fit.message)
            self.assertAlmostEqual(fit.fun,item['limit'],places=6)

if __name__=='__main__':unittest.main()
