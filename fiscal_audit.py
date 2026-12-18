"""Accounting-vintage-aware fiscal audit. Numeric inputs are source transcriptions.

Original plan, revised full-year plan, and actual execution are separate estimands.
All exact arithmetic uses Decimal in the original source unit (thousand AMD).
No attribution of macroeconomic outcomes to individuals.
"""
from decimal import Decimal, ROUND_HALF_UP
from datetime import date
from urllib.parse import urlsplit
from evidence_register import bilingual,check_source,day
from pair_review import digest
from armenian_ml import statement_id

CATEGORIES=('total','tax_duties','grants','other')
VINTAGES=('original','revised','actual')
SCALE=Decimal('1000000')
def dec(s):
    if not isinstance(s,str):raise ValueError('Store monetary inputs as exact decimal strings')
    d=Decimal(s)
    if not d.is_finite() or d<0:raise ValueError('Invalid monetary value')
    return d
def fmt(d):return str(d.quantize(Decimal('0.0000001'),rounding=ROUND_HALF_UP))
def billion(d):return fmt(d/SCALE)
def pct(a,b):
    if not b:raise ValueError('Zero baseline')
    return str((100*(a/b-1)).quantize(Decimal('0.0001'),rounding=ROUND_HALF_UP))

def compile_fiscal(raw,pilot):
    if raw['schema']!='apw-fiscal-v1' or raw['unit']!='thousand AMD' or raw['scope']!='Republic of Armenia state budget revenue, nominal' or raw['review_mode']!='single-researcher documentary transcription':
        raise ValueError('Wrong fiscal schema')
    if not raw['years']:raise ValueError('Empty fiscal panel')
    rows=[];seen=set();byid={statement_id(r):r for r in pilot['rows']}
    for r in raw['years']:
        y=r['year']
        if not isinstance(y,int) or y in seen:raise ValueError('Duplicate fiscal year')
        seen.add(y)
        source_date=check_source(r['source'])
        if urlsplit(r['approval_source']).scheme!='https' or urlsplit(r['approval_source']).hostname!='www.minfin.am':raise ValueError('Missing Ministry approval reference')
        if source_date<date(y+1,1,1):raise ValueError('Annual execution cannot be known before fiscal year end')
        if set(r['values'])!=set(CATEGORIES):raise ValueError('Missing fiscal category')
        v={k:{w:dec(s) for w,s in x.items()} for k,x in r['values'].items()}
        if any(set(z)!=set(VINTAGES) for z in v.values()):raise ValueError('Incomplete budget vintages')
        for w in VINTAGES:
            if abs(v['total'][w]-sum(v[k][w] for k in CATEGORIES[1:]))>Decimal('0.2'):raise ValueError('Revenue components do not reconcile; source rounding tolerance is 200 AMD')
        for k in CATEGORIES:
            a,b,c=(v[k][w] for w in VINTAGES)
            rows.append(dict(year=y,category=k,source=r['source'],approval_source=r['approval_source'],values_thousand_amd=r['values'][k],values_billion_amd={w:billion(v[k][w]) for w in VINTAGES},actual_minus_original_billion=billion(c-a),actual_minus_revised_billion=billion(c-b),revised_minus_original_billion=billion(b-a),actual_vs_original_pct=pct(c,a),actual_vs_revised_pct=pct(c,b)))
    forecast=raw['forecast'];f=byid[forecast['statement_id']]
    if f['speech_act']!='forecast' or f['source']!=forecast['anchor']['url'] or f['speaker']!=forecast['actor'] or forecast['year'] not in seen:
        raise ValueError('Forecast provenance mismatch')
    y=forecast['year'];start=check_source(forecast['anchor'])
    if start.year!=y:raise ValueError('Forecast must predate outcome')
    if check_source(forecast['clarification'])<=date(y,12,31):raise ValueError('Clarification must be retrospective')
    for k in ('statement','interpretation','limit'):bilingual(forecast[k])
    target=dec(forecast['increment_billion_amd']);tol=dec(forecast['rounding_tolerance_billion_amd'])
    if tol!=Decimal('0.5'):raise ValueError('Use nearest-billion rounding interval')
    alternatives=[]
    for category in ('total','tax_duties'):
        r=next(r for r in rows if r['year']==y and r['category']==category)
        for baseline in ('original','revised'):
            delta=Decimal(r['actual_minus_'+baseline+'_billion'])
            err=delta-target
            alternatives.append(dict(category=category,baseline=baseline,actual_increment_billion=fmt(delta),difference_from_forecast_billion=fmt(err),within_rounding=abs(err)<tol,eligible_forecast_interpretation=baseline=='original'))
    return dict(schema=raw['schema'],review_mode=raw['review_mode'],input_sha256=digest(raw),rows=sorted(rows,key=lambda x:(x['year'],CATEGORIES.index(x['category']))),
        forecast=dict(forecast,alternatives=alternatives),years=len(seen),observations=len(rows)*3)
