from pathlib import Path
import pandas as pd,json
P=Path(__file__).resolve().parent; R=P/'results'; s=pd.read_csv(R/'adb_national_audit.csv'); sect=pd.read_csv(R/'adb_sector_inputs.csv'); d=pd.read_csv(R/'adb_partner_exposure.csv'); old=pd.read_csv(R/'central_bounds.csv'); old=old.query('metric=="gva_bn" and retention==.6'); codes={643:'Russia',156:'China',784:'UAE'}; mr={}
for y in [2024,2025]:
 a=pd.read_csv(R/f'mrio_final_demand_exposure_{y}.csv'); mr[str(y)]=a.to_dict('records')
D={'retention':s[['year','domestic_intermediate_share']].to_dict('records'),'sector':sect.query('year>=2024')[['year','sector','adb_domestic_input_share']].to_dict('records'),'partners':{name:{'old':float(old.query('partner_code==@code').historical_central.iloc[0]),'bounds':old.query('partner_code==@code')[['minimum_relaxed','maximum_relaxed']].iloc[0].tolist(),'new':{str(y):float(d.query('partner_code==@code and year==@y and model=="harmonized"').gva_bn.iloc[0]) for y in range(2017,2026)}} for code,name in codes.items()},'mrio':mr}
payload=json.dumps(D,ensure_ascii=False,separators=(',',':'),allow_nan=False)
template=Path(P/'page_template.html').read_text();(P/'production-networks.html').write_text(template.replace('__DATA__',payload),encoding='utf-8')
