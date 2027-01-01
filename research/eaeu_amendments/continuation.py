"""Generate amendment timing and 2020 statutory freeze diagnostics; not applied rates."""
import csv,json,collections
from pathlib import Path
from datetime import datetime
from decimal import Decimal
P=Path(__file__).parent
SITE=P.parent/'real_desk/site'
if not SITE.exists():SITE=P.parents[1]/'site'
def date(s):return datetime.strptime(s,'%d.%m.%Y').date() if s else None
def write_csv(name,rows):
    with (SITE/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    source=json.loads((P/'prior_events_source.json').read_text())
    events=[]
    official={'15kr0004':'https://docs.eaeunion.org/documents/292/1461/','17kr0012':'https://docs.eaeunion.org/documents/315/2770/','17kr0141':'https://docs.eaeunion.org/documents/315/3254/','18kr0060':'https://docs.eaeunion.org/documents/253/3597/','18sr0097':'https://docs.eaeunion.org/documents/326/4051/','19kr0106':'https://docs.eaeunion.org/documents/335/4511/','20sr0015':'https://docs.eaeunion.org/documents/248/5007/'}
    for r in source:
        a,p,e,t=map(date,[r['adopted'],r['published'],r['entry'],r['retroactive']])
        conflict=r['slug']=='16sr0152'
        events.append(dict(decision=r['slug'],body=r['body'],number=r['number'],adopted=a.isoformat(),published=p.isoformat(),entry=e.isoformat(),application=(t or e).isoformat(),timing_status='conflicting dates' if conflict else 'retroactive' if t and t<e else 'entry date (no earlier application stated in metadata)',days_application_before_entry=(e-t).days if t else 0,annex137_inventory=r['body']=='Board',source_url=r['source_url'],official_url=r.get('official_url',official.get(r['slug'],'')),date_note=r['date_note'],line_reconstruction='selected examples only; full annex not reconciled'))
    assert len(events)==27 and len({r['decision'] for r in events})==27
    assert sum(x['annex137_inventory'] for x in events)==15
    events.sort(key=lambda x:x['adopted']);write_csv('eaeu-amendment-events.csv',events)
    raw=list(csv.DictReader((SITE/'eaeu-amendment-ledger.csv').open()))
    rows=[]
    for r in raw:
        if r['2020_113_to_62_status'] not in ('lower','same_numeric','higher'):continue
        try:b,p,n=map(Decimal,[r['113_2019'],r['113_2020'],r['62_2020']])
        except Exception:continue
        rows.append(dict(code=r['code'],hs2=r['code'][:2],baseline_2019=str(b),planned_2020=str(p),amended_2020=str(n),planned_change_pp=str(p-b),amended_vs_original_2019_pp=str(n-b),revision_pp=str(n-p)))
    write_csv('eaeu-freeze-lines.csv',rows)
    chapters=[]
    for c in sorted({r['hs2'] for r in rows}):
        rr=[r for r in rows if r['hs2']==c]
        chapters.append(dict(hs2=c,comparable=len(rr),cancelled_increases=sum(Decimal(r['planned_change_pp'])>0 and Decimal(r['amended_vs_original_2019_pp'])==0 for r in rr),mean_revision_pp=float(sum(Decimal(r['revision_pp']) for r in rr)/len(rr))))
    chapters.sort(key=lambda r:(-r['cancelled_increases'],r['hs2']))
    examples=[
     dict(code='3212100000',product='Stamping foil',from_date='2016-03-04',to_date='2017-08-31',rate_pct=0,decision='Board 13 (2016)',source='https://www.alta.ru/tamdoc/16kr0013/',basis='Footnote 62C and Armenian list amendment; CCT temporarily zero'),
     dict(code='3212100000',product='Stamping foil',from_date='2017-09-01',to_date='2019-08-31',rate_pct=0,decision='Board 141 (2017)',source='https://www.arlis.am/en/acts/132152',basis='Retroactive CCT zero; Armenian list footnote amended'),
     dict(code='3212100000',product='Stamping foil',from_date='2019-09-01',to_date='2022-08-31',rate_pct=0,decision='Board 2 + Council 15 (2020)',source='https://docs.eaeunion.org/upload/iblock/71c/7k5hrvptqr7nae7f9ty6lxymclixpxc5/err_17012020_2_doc.pdf',basis='Enacted interval; later replacement/nomenclature after 2021 not audited'),
     dict(code='3906909003',product='Superabsorbents for diapers',from_date='2018-01-01',to_date='2020-12-31',rate_pct=0,decision='Council 51 (2018)',source='https://base.garant.ru/71991974/',basis='Deleted from Armenian exception list; explicit CCT zero'),
     dict(code='3904220001',product='Plasticised PVC for wallpaper',from_date='2018-09-01',to_date='2020-12-31',rate_pct=0,decision='Council 97 (2018)',source='https://base.garant.ru/72123346/',basis='Deleted from Armenian exception list; explicit CCT zero')
    ]
    write_csv('eaeu-selected-legal-rates.csv',examples)
    pairs=[
     ('15kr0004','7103100000','7103100001|7103100009','Split'),
     ('15kr0004','7103990000','7103990001|7103990009','Split'),
     ('15kr0004','7104900000','7104900001|7104900009','Split'),
     ('15sr0021','3920202100','3920202101|3920202109','Split'),
     ('16sr0019','3906909009','3906909002|3906909003|3906909008','Split'),
     ('16sr0039','1006306700','1006306709','Exception replacement; other child not automatically eligible'),
     ('16sr0039','1006309800','1006309809','Exception replacement; other child not automatically eligible'),
     ('16sr0053','8704900000','8704900001|8704900009','Split'),
     ('17kr0012','3402901009','3402901002|3402901008','Split'),
     ('17sr0047','3904220000','3904220001|3904220009','Split'),
     ('17sr0047','3906909008','3906909004|3906909007','Split'),
     ('18sr0051','3906909003','','Exception deletion; explicit CCT zero'),
     ('18sr0097','3904220001','','Exception deletion; explicit CCT zero'),
     ('19sr0087','5112200000','5112200001|5112200009','Split')
    ]
    by={e['decision']:e for e in events}
    cross=[dict(decision=d,old_code=o,new_codes=n,operation=op,application=by[d]['application'],source=by[d]['source_url'],allocation_weight='',status='selected legal crosswalk; trade weights not identified') for d,o,n,op in pairs]
    write_csv('eaeu-selected-code-crosswalk.csv',cross)
    data=dict(event_count=len(events),board_count=15,council_count=12,retroactive_count=sum(r['timing_status']=='retroactive' for r in events),date_conflicts=sum(r['timing_status']=='conflicting dates' for r in events),numeric_sample=len(rows),cancelled_increases=sum(c['cancelled_increases'] for c in chapters),unchanged=sum(Decimal(r['planned_change_pp'])==0 and Decimal(r['amended_vs_original_2019_pp'])==0 for r in rows),mean_original_change_pp=float(sum(Decimal(r['planned_change_pp']) for r in rows)/len(rows)),mean_amended_vs_original_2019_pp=float(sum(Decimal(r['amended_vs_original_2019_pp']) for r in rows)/len(rows)),chapters=chapters,examples=examples,crosswalk_count=len(cross),events=events,gate='BLOCKED: all amendment annexes, CCT, notified rates, product mapping and actual exposure not reconciled')
    (SITE/'eaeu-amendment-continuation.json').write_text(json.dumps(data,indent=2))
    print({k:v for k,v in data.items() if k not in ('chapters','examples','events')})
if __name__=='__main__':main()
