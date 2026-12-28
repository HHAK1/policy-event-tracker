"""ADB national IO 2017–2025; harmonized 13-sector sensitivity, native accounting checks."""
from pathlib import Path
import numpy as np,pandas as pd,openpyxl
P=Path(__file__).resolve().parent; I=P/'inputs'; O=P/'results'; O.mkdir(exist_ok=True)
s=pd.read_csv(I/'sector_margins.csv'); sn=s.sector.tolist(); x=s.output_bn.to_numpy(); t=s.intermediate_bn.to_numpy()/x; v=s.gva_bn.to_numpy()/x; j=s.employment_people.to_numpy()/x
b=pd.read_csv(I/'observed_partner_baskets.csv').set_index('partnerCode'); codes=b.index.to_numpy(); B=b.to_numpy(); conv=.2*386.82/1000
D=np.eye(len(sn))[:,[sn.index(g) for g in ['Agriculture','Mining','Manufacturing','Manufacturing','Manufacturing','Manufacturing','Utilities']]]; trade=np.eye(len(sn))[:,sn.index('Trade')]
q=np.array([.65,.95,.8,.6,.1,.15,.8]); dl=(D*q+trade[:,None]*(1-q)*.03)@B.T*conv
mapping=[0,1]+[2]*14+[3,4]+[5]*3+[6]+[7]*5+[8]+[7]*2+[9,10,11,12,12]; assert len(mapping)==35
C=np.eye(len(sn))[:,mapping]; w=openpyxl.load_workbook(P/'raw/ARM_IOT_2017-2025.xlsx',data_only=True,read_only=True)
old=pd.read_csv(I/'A_60_0.csv',index_col=0).loc[sn,sn].to_numpy(); oldP=old/old.sum(0)
results=[]; audit=[]; sectors=[]; checks=[]; matrixlist={}
for year in range(2017,2026):
 sh=w[str(year)]; data=list(sh.values); labels=[r[0] for r in data[7:42]]
 Z=np.array([r[3:38] for r in data[7:42]],float); M=np.array([r[3:38] for r in data[42:77]],float); X=np.array(data[85][3:38],float); VA=np.array(data[83][3:38],float); TAX=np.array(data[79][3:38],float); gross=np.array([r[44] for r in data[7:42]]); FD=np.array([r[38:44] for r in data[7:42]],float)
 assert all(data[k][1]=='ARM' for k in range(7,42));assert all(data[k][1]=='IMP' for k in range(42,77));assert np.min(Z)>=-1e-8 and np.min(M)>=-1e-8
 assert np.max(abs(X-(Z.sum(0)+M.sum(0)+VA+TAX)))<1e-6 and np.max(abs(X-(Z.sum(1)+FD.sum(1))))<1e-6
 z=C@Z@C.T; m=C@M@C.T; xx=C@X; va=C@VA; tx=C@TAX; rho=z.sum(0)/(z+m).sum(0); p=z/z.sum(0); native=z/xx; harmon=p*(rho*t); same=p*(.6*t); retold=oldP*(rho*t)
 assert np.allclose(native.sum(0)+(m.sum(0)+va+tx)/xx,1)
 for i,g in enumerate(sn): sectors.append(dict(year=year,sector=g,adb_output_usdm=xx[i],adb_gva_usdm=va[i],adb_domestic_input_share=rho[i],adb_intermediate_intensity=(z+m).sum(0)[i]/xx[i],armstat_2025_intermediate_intensity=t[i],adb_output_share=xx[i]/xx.sum(),armstat_2025_output_share=x[i]/x.sum()))
 pd.DataFrame({'adb_code':[f'c{i+1}' for i in range(35)],'adb_sector':labels,'harmonized':np.array(sn)[mapping]}).to_csv(O/'crosswalk.csv',index=False)
 for name,A,wv in [('native',native,va/xx),('harmonized',harmon,v),('same_retention',same,v),('old_topology_new_retention',retold,v)]:
  L=np.linalg.inv(np.eye(len(sn))-A); assert np.all(L>=-1e-9)
  basis=xx if name=='native' else x; rowmax=max((A@basis)/basis); checks.append(dict(year=year,model=name,spectral_radius=max(abs(np.linalg.eigvals(A))),row_capacity_ratio_max=rowmax,feasible=bool(rowmax<=1+1e-8)))
  y=L@dl; V=wv@y; output=y.sum(0)
  for k,code in enumerate(codes):results.append(dict(year=year,model=name,partner_code=code,gva_bn=V[k],output_bn=output[k],job_equivalents=(j@y)[k] if name!='native' else np.nan))
  if name=='harmonized':
   matrixlist[year]=A; pd.DataFrame(A,index=sn,columns=sn).to_csv(O/f'ADB_harmonized_A_{year}.csv')
 audit.append(dict(year=year,adb_output_usdm=xx.sum(),adb_gva_usdm=va.sum(),domestic_intermediate_share=z.sum()/(z+m).sum(),armstat_2025_gva_share=s.gva_bn.sum()/x.sum(),adb_gva_share=va.sum()/xx.sum(),recipe_L1_vs_old=np.mean(np.sum(abs(p-oldP),axis=0)),balance_error_usdm=np.max(abs(X-(Z.sum(0)+M.sum(0)+VA+TAX)))))
pd.DataFrame(results).to_csv(O/'adb_partner_exposure.csv',index=False);pd.DataFrame(audit).to_csv(O/'adb_national_audit.csv',index=False);pd.DataFrame(sectors).to_csv(O/'adb_sector_inputs.csv',index=False);pd.DataFrame(checks).to_csv(O/'adb_network_checks.csv',index=False)
print(pd.DataFrame(audit).to_string(index=False)); print(pd.DataFrame(results).query('year>=2024 and partner_code in [643,156,784]').to_string(index=False));print(pd.DataFrame(checks).query('feasible==False').to_string(index=False))
