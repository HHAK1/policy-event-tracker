"""Reproduce the public derived sector desk from existing aggregate research exports.
Usage: python build_sector_desk.py --metrics PATH --paths PATH --output PATH
No firm-level observations or raw ADB workbook are republished.
"""
import argparse, csv, hashlib, json, math
from collections import defaultdict
from pathlib import Path

FIELDS = {
 'output_usdm':'output','exports_usdm':'exports','dva_per_dollar':'dva','direct_dva':'direct',
 'other_sector_dva':'other','import_per_dollar':'imports','tax_per_dollar':'tax',
 'observed_industrial_employees':'jobs','producer_foreign_sales_usdm':'shipments',
 'adb_armstat_output_ratio':'ratio','job_scope_output_coverage':'coverage',
 'armstat_approx_real_growth_pct':'real_growth','export_attributed_dva_usdm':'export_dva',
 'armstat_output_usdm':'armstat_output',
}
def num(v):
    if v in ('', None): return None
    n=float(v)
    if not math.isfinite(n): raise ValueError(v)
    return n
def read(p):
    with open(p, encoding='utf-8', newline='') as f: return list(csv.DictReader(f))
def build(metrics, paths):
    rows=read(metrics); names={r['sector']:r['industry'] for r in rows}
    by=defaultdict(list)
    for r in read(paths): by[(int(r['year']),r['demand_sector'])].append(r)
    result=[]
    for r in rows:
        year=int(r['year']); key=r['sector']; out=dict(year=year,sector=key)
        out.update({short:num(r[long]) for long,short in FIELDS.items()})
        assert abs(out['dva']+out['imports']+out['tax']-1)<1e-8
        entries=by[(year,key)]; assert abs(sum(float(x['dva_per_dollar']) for x in entries)-out['dva'])<1e-8
        others=[x for x in entries if x['supplier_sector']!=key]
        assert abs(sum(float(x['dva_per_dollar']) for x in others)-out['other'])<1e-8
        def top(xs,col):
            arr=sorted(((x['supplier_sector'],float(x[col])) for x in xs if float(x[col])>0),key=lambda p:-p[1])
            return [[k,v] for k,v in arr[:5]],sum(v for k,v in arr[5:])
        out['upstream'],out['upstream_rest']=top(others,'dva_per_dollar')
        out['import_products'],out['import_rest']=top(entries,'import_product_per_dollar')
        assert abs(sum(v for k,v in out['import_products'])+out['import_rest']-out['imports'])<1e-8
        result.append(out)
    # Include any model input product not active in the domestic industry table.
    for entry in [r for xs in by.values() for r in xs]:
        names.setdefault(entry['supplier_sector'],entry['supplier_name'])
    assert len(result)==297 and len({(r['year'],r['sector']) for r in result})==297
    assert {r['year'] for r in result}==set(range(2017,2026))
    assert all(sum(x['jobs'] is not None for x in result if x['year']==y)==13 for y in range(2017,2026))
    return {'version':'2026-12-30','source_vintage':'ADB national IOT, December 2026; Armstat October 2026 snapshots',
      'input_hashes':{Path(p).name:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (metrics,paths)},
      'names':names,'records':result}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--metrics',required=True);p.add_argument('--paths',required=True);p.add_argument('--output',required=True)
    a=p.parse_args()
    Path(a.output).write_text(json.dumps(build(a.metrics,a.paths),ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
