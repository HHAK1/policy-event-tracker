"""Build the static site; optionally export only exact curated/database matches."""
import argparse
import csv
import os
import hashlib
from datetime import datetime, timezone
import json
import shutil
import sqlite3
import tempfile
from pathlib import Path
from storage import FIELDS
from evidence_register import compile_register
from controlled_nlp import verify_report
from corpus_audit import audit
from speech_snapshot import compile_snapshot
from statement_workbench import build as build_statements
from armenian_ml import compile_packet as compile_armenian, verify_report as verify_armenian, write_review_templates

from validation_lab import compile_audit, compile_contrast_audit
from position_ledger import compile_ledger
from fiscal_audit import compile_fiscal
from context_challenge import validate_report
from observatory import compile_observatory
from fiscal_replay import replay as fiscal_replay
from discourse_validation import compile_frozen as compile_discourse

ROOT=Path(__file__).resolve().parent
DATASETS=('historical_comparison.json','research_events.json')

def matched_snapshot(rows,db):
    path=Path(db).resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    # Read only; never migrate or modify an input database during publication.
    with sqlite3.connect(path.as_uri()+'?mode=ro',uri=True) as con:
        con.row_factory=sqlite3.Row
        columns={r[1] for r in con.execute('PRAGMA table_info(events)')}
        if not set(FIELDS)<=columns:
            raise ValueError('Database lacks enriched schema; replay the curated data first.')
        stored={r['event_id']:dict(r) for r in con.execute('SELECT '+','.join(FIELDS)+' FROM events')}
    matched=[r for r in rows if r['event_id'] in stored and all(stored[r['event_id']][k]==r.get(k) for k in FIELDS)]
    return matched,len(stored)-len(matched)

def build(destination=None,stream_db=None):
    out=Path(destination) if destination else ROOT/'dist'
    out.mkdir(parents=True,exist_ok=True)
    for name in ('index.html','archive.html','style.css','app.js','compare.js','i18n.js','corpus.js','figures.js','review.html','review.js','evidence.html','evidence.js','nlp.html','nlp.js','audit.html','audit.js','speech.html','speech.js','statements.html','statements.js','statement-review.html','statement-review.js','armenian-research.html','armenian-research.js','validation.html','validation.js','validation.css','research-v16.html','fiscal-research.html','research-v16.js','research-v16.css','observatory.html','observatory.js','observatory.css','atlas.html','atlas.js','atlas.css','discourse.html','discourse.js','discourse.css','accountability.html','accountability.js','accountability.css','political-map.html','accountability-core.js','political-map.js','political-map.css','leadership-core.js','leadership-ui.js','macro-comparison.js','macro-ui.js','assessment-core.js','assessment-ui.js','graph-research-core.js','graph-research-ui.js','un-votes-core.js','un-votes-ui.js','geopolitical-core.js','geopolitical-ui.js','geopolitical-regimes-ui.js','geopolitical-forecast-ui.js','political-economy-ui.js','sector-trade-core.js','sector-trade-ui.js','autonomy-core.js','autonomy-ui.js'):
        shutil.copyfile(ROOT/'site'/name,out/name)
    for name in ('streaming.html','streaming.css','streaming.js'):
        shutil.copyfile(ROOT/'site'/name,out/name)
    for name in ('publications.html', 'export-sensitivity.csv', 'productive-autonomy.html', 'productive-autonomy-literature.html', 'regional-allocation.html', 'dependent-growth.html', 'economy-desk.html', 'economy-desk.css', 'economy-desk.js', 'workspace.css', 'workspace.js', 'catalogue.html', 'catalogue.css', 'catalogue.js', 'sector-desk.html', 'sector-desk.css', 'sector-desk.js', 'sector-desk-data.json','business-structure.html','business-structure.css','business-structure.js','business-structure-data.json','business-panel-data.json','business-panel.js','real-economy-data.json','real-economy.js','trade-real.js','trade-real-data.json','trade-real-panel.csv','full-demand.js','full-demand-data.json','full-demand-panel.csv','transmission.js','transmission-data.json','transmission-panel.csv','entry-graph.js','entry-graph-data.json','entry-graph-events.csv','allocation-stress.js','allocation-stress-data.json','allocation-stress.csv','policy-decision.html','policy-decision.css','policy-decision.js','policy-decision-data.json','policy-decision-scenarios.csv','policy-evaluation.html','policy-evaluation.css','policy-evaluation.js','reform-lab.html','reform-lab.css','reform-lab.js','reform-data.json','reform-estimates.csv','eaeu-reform.html','eaeu-reform.js','eaeu-data.json','eaeu-estimates.csv','eaeu-panel.csv','gsp-counterfactual.html','gsp-counterfactual.js','gsp-peer-data.json','gsp-peer-estimates.csv','eaeu-schedule.csv','eaeu-schedule-data.json','eaeu-amendment-audit.html','eaeu-amendment-audit.js','eaeu-amendment-data.json','eaeu-amendment-ledger.csv','eaeu-prior-amendments.csv','eaeu-amendment-continuation.js','eaeu-amendment-continuation.json','eaeu-amendment-events.csv','eaeu-freeze-lines.csv','eaeu-selected-legal-rates.csv','eaeu-selected-code-crosswalk.csv','eaeu-wits-validation.html','eaeu-wits-validation.js','eaeu-wits-validation.json','eaeu-wits-freeze-validation.csv','eaeu-wits-2019-2020.csv','eaeu-wits-hs6-panel.csv.gz'):
        shutil.copyfile(ROOT/'site'/name,out/name)
    version=os.environ.get('GITHUB_SHA') or hashlib.sha256(b''.join((ROOT/'site'/n).read_bytes() for n in ('index.html','archive.html','style.css','app.js','compare.js','i18n.js','corpus.js','figures.js','review.html','review.js','evidence.html','evidence.js','nlp.html','nlp.js','audit.html','audit.js','speech.html','speech.js','statements.html','statements.js','statement-review.html','statement-review.js','armenian-research.html','armenian-research.js','validation.html','validation.js','validation.css','research-v16.html','fiscal-research.html','research-v16.js','research-v16.css','observatory.html','observatory.js','observatory.css','atlas.html','atlas.js','atlas.css','discourse.html','discourse.js','discourse.css','accountability.html','accountability.js','accountability.css','political-map.html','accountability-core.js','political-map.js','political-map.css','leadership-core.js','leadership-ui.js','macro-comparison.js','macro-ui.js','assessment-core.js','assessment-ui.js','graph-research-core.js','graph-research-ui.js','un-votes-core.js','un-votes-ui.js','geopolitical-core.js','geopolitical-ui.js','geopolitical-regimes-ui.js','geopolitical-forecast-ui.js','political-economy-ui.js','sector-trade-core.js','sector-trade-ui.js','autonomy-core.js','autonomy-ui.js','streaming.html','streaming.css','streaming.js','workspace.css','workspace.js','economy-desk.html','economy-desk.css','economy-desk.js','catalogue.html','catalogue.css','catalogue.js','sector-desk.html','sector-desk.css','sector-desk.js','sector-desk-data.json','business-structure.html','business-structure.css','business-structure.js','business-structure-data.json','business-panel-data.json','business-panel.js','real-economy-data.json','real-economy.js','trade-real.js','trade-real-data.json','trade-real-panel.csv','full-demand.js','full-demand-data.json','full-demand-panel.csv','transmission.js','transmission-data.json','transmission-panel.csv','entry-graph.js','entry-graph-data.json','entry-graph-events.csv','allocation-stress.js','allocation-stress-data.json','allocation-stress.csv','policy-decision.html','policy-decision.css','policy-decision.js','policy-decision-data.json','policy-decision-scenarios.csv','policy-evaluation.html','policy-evaluation.css','policy-evaluation.js','reform-lab.html','reform-lab.css','reform-lab.js','reform-data.json','reform-estimates.csv','eaeu-reform.html','eaeu-reform.js','eaeu-data.json','eaeu-estimates.csv','eaeu-panel.csv','gsp-counterfactual.html','gsp-counterfactual.js','gsp-peer-data.json','gsp-peer-estimates.csv','eaeu-schedule.csv','eaeu-schedule-data.json','eaeu-amendment-audit.html','eaeu-amendment-audit.js','eaeu-amendment-data.json','eaeu-amendment-ledger.csv','eaeu-prior-amendments.csv','eaeu-amendment-continuation.js','eaeu-amendment-continuation.json','eaeu-amendment-events.csv','eaeu-freeze-lines.csv','eaeu-selected-legal-rates.csv','eaeu-selected-code-crosswalk.csv','eaeu-wits-validation.html','eaeu-wits-validation.js','eaeu-wits-validation.json','eaeu-wits-freeze-validation.csv','eaeu-wits-2019-2020.csv','eaeu-wits-hs6-panel.csv.gz','translations.json'))).hexdigest()[:12]
    (out/'index.html').write_text((out/'index.html').read_text(encoding='utf-8').replace('__VERSION__',version),encoding='utf-8')
    (out/'streaming.html').write_text((out/'streaming.html').read_text(encoding='utf-8').replace('__VERSION__',version),encoding='utf-8')
    (out/'review.html').write_text((out/'review.html').read_text(encoding='utf-8').replace('__VERSION__',version),encoding='utf-8')
    (out/'evidence.html').write_text((out/'evidence.html').read_text(encoding='utf-8').replace('__VERSION__',version),encoding='utf-8')
    (out/'nlp.html').write_text((out/'nlp.html').read_text(encoding='utf-8').replace('__VERSION__',version),encoding='utf-8')
    (out/'audit.html').write_text((out/'audit.html').read_text(encoding='utf-8').replace('__VERSION__',version),encoding='utf-8')
    (out/'speech.html').write_text((out/'speech.html').read_text(encoding='utf-8').replace('__VERSION__',version),encoding='utf-8')
    for page in ('archive.html','statements.html','statement-review.html','armenian-research.html','validation.html','research-v16.html','fiscal-research.html','observatory.html','atlas.html','discourse.html','accountability.html','political-map.html','economy-desk.html'):
        (out/page).write_text((out/page).read_text(encoding='utf-8').replace('__VERSION__',version),encoding='utf-8')
    # One shared, cache-versioned workspace navigation across all published HTML.
    # Preserve page-local navigation and any existing shared script references.
    for page in out.glob('*.html'):
        markup=page.read_text(encoding='utf-8')
        markup=markup.replace('workspace.css?v=20261229','workspace.css?v='+version).replace('workspace.js?v=20261229','workspace.js?v='+version)
        if 'workspace.css' not in markup:
            markup=markup.replace('</head>', '<link rel="stylesheet" href="workspace.css?v='+version+'"></head>', 1)
        if 'workspace.js' not in markup:
            markup=markup.replace('</head>', '<script defer src="workspace.js?v='+version+'"></script></head>', 1)
        page.write_text(markup.replace('__VERSION__',version),encoding='utf-8')
    (out/'data').mkdir(exist_ok=True)
    shutil.copyfile(ROOT/'data'/'national_indicators.json',out/'data'/'national-indicators.json')
    shutil.copyfile(ROOT/'data'/'policy_record.json',out/'data'/'policy-record.json')
    if (ROOT/'data'/'macro_panel.json.gz').exists():
        import gzip
        from macro_panel import verify as verify_macro
        with gzip.open(ROOT/'data'/'macro_panel.json.gz','rb') as f:
            macro_bytes=f.read()
        verify_macro(json.loads(macro_bytes))
        (out/'data'/'macro-panel.json').write_bytes(macro_bytes)
    if (ROOT/'data'/'public_outcomes.json.gz').exists():
        import gzip
        with gzip.open(ROOT/'data'/'public_outcomes.json.gz','rb') as f:
            (out/'data'/'public-outcomes.json').write_bytes(f.read())
    if (ROOT/'data'/'un_votes.json.gz').exists():
        from un_vote_research import read as read_un, verify as verify_un
        un_votes=read_un(ROOT/'data'/'un_votes.json.gz'); verify_un(un_votes)
        (out/'data'/'un-votes.json').write_text(json.dumps(un_votes,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    from trade_network import read as read_trade, verify as verify_trade
    trade=read_trade(ROOT/'data'/'trade_network.json.gz');verify_trade(trade)
    (out/'data'/'trade-network.json').write_text(json.dumps(trade,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    shutil.copyfile(ROOT/'data'/'geopolitical_milestones.json',out/'data'/'geopolitical-milestones.json')
    from geopolitical_regimes import read as read_regimes, verify as verify_regimes
    regimes=read_regimes();verify_regimes(regimes)
    (out/'data'/'geopolitical-regimes.json').write_text(json.dumps(regimes,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    from geopolitical_forecast import read_gzip, verify as verify_forecast, OUTPUT as FORECAST_OUTPUT
    from geopolitical_latent import read as read_latent, verify as verify_latent
    forecast=read_gzip(FORECAST_OUTPUT);verify_forecast(forecast)
    latent=read_latent();verify_latent(latent)
    for name,p in [('geopolitical-forecast.json',forecast),('geopolitical-latent.json',latent)]:
        (out/'data'/name).write_text(json.dumps(p,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    from political_economy import read as read_pe, verify as verify_pe
    pe=read_pe();verify_pe(pe)
    (out/'data'/'political-economy.json').write_text(json.dumps(pe,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    from sector_trade import read as read_sector, verify as verify_sector
    st=read_sector();verify_sector(st)
    raw=st.pop('raw');st['provenance']={y:{c:{k:v for k,v in a.items() if k!='rows'} for c,a in qs.items()} for y,qs in raw.items()}
    (out/'data'/'sector-trade.json').write_text(json.dumps(st,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    compile_discourse(ROOT/'data',out/'data')
    if (ROOT/'data'/'semantic_expanded_results.json.gz').exists():
        import gzip
        from semantic_retrieval import verify_report as verify_expanded
        expanded_packet=json.loads((ROOT/'data'/'semantic_expanded_packet.json').read_text(encoding='utf-8'))
        with gzip.open(ROOT/'data'/'semantic_expanded_results.json.gz','rb') as f:
            expanded_bytes=f.read()
        verify_expanded(expanded_packet,json.loads(expanded_bytes))
        (out/'data'/'semantic-expanded.json').write_bytes(expanded_bytes)
    if (ROOT/'data'/'semantic_results.json').exists():
        from semantic_retrieval import verify_report as verify_semantic
        semantic_packet=json.loads((ROOT/'data'/'semantic_packet.json').read_text(encoding='utf-8'))
        semantic_result=json.loads((ROOT/'data'/'semantic_results.json').read_text(encoding='utf-8'))
        verify_semantic(semantic_packet,semantic_result)
        shutil.copyfile(ROOT/'data'/'semantic_results.json',out/'data'/'semantic.json')
        # Blind union of top-three candidate documents across methods: no rank,
        # score, known-source flag, or model identity in the annotation template.
        queries={q['id']:q for q in semantic_packet['queries']}
        source_dates={r['source']:r['date'] for r in semantic_packet['rows']}
        slots={}
        for language,report in semantic_result['languages'].items():
            for method in report['methods'].values():
                for detail in method['details']:
                    for hit in detail['top']:
                        key=(language,detail['id'],hit['source'])
                        slots[key]=dict(language=language,query_id=detail['id'],query=queries[detail['id']][language],source=hit['source'],publication_date=source_dates[hit['source']])
        fields=['review_id','language','query_id','query','source','publication_date','reviewer_id','relevant','same_speaker','same_proposition','stance','passage_locator','notes']
        with (out/'data'/'semantic-review.csv').open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
            for key,slot in sorted(slots.items(),key=lambda item:hashlib.sha256(str(item[0]).encode()).hexdigest()):
                writer.writerow(dict(slot,review_id=hashlib.sha256(str(key).encode()).hexdigest()[:20]))
    packet=json.loads((ROOT/'data'/'speech_inventory_packet.json').read_text(encoding='utf-8'))
    pool=json.loads((ROOT/'data'/'pair_review_pool.json').read_text(encoding='utf-8'))
    provenance=json.loads((ROOT/'data'/'speech_extraction_provenance.json').read_text(encoding='utf-8'))
    paths=[ROOT/'data'/('speech_extraction_'+office+'.json') for office in ('pm','president')]
    reports=[json.loads(path.read_text(encoding='utf-8')) for path in paths if path.is_file()]
    inventory=compile_snapshot(packet,reports,pool,provenance)
    (out/'data'/'speech_inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    statement_packet, statement_labels=build_statements(inventory,json.loads((ROOT/'data'/'statement_drafts.json').read_text(encoding='utf-8')))
    for name,value in [('statement_review_packet.json',statement_packet),('statement_drafts.json',statement_labels)]:
        (out/'data'/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    armenian_data=json.loads((ROOT/'data'/'armenian_statement_pilot.json').read_text(encoding='utf-8'))
    armenian_results=json.loads((ROOT/'data'/'armenian_ml_results.json').read_text(encoding='utf-8'))
    armenian_packet,armenian_drafts=compile_armenian(armenian_data,inventory)
    verify_armenian(armenian_data,inventory,armenian_results)
    discovery_slots=write_review_templates(out/'data',armenian_packet,inventory)
    for name,value in [('armenian_review_packet.json',armenian_packet),('armenian_drafts.json',armenian_drafts),
                       ('armenian_ml_results.json',armenian_results),('armenian_summary.json',{'discovery_slots':discovery_slots})]:
        (out/'data'/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    shutil.copyfile(ROOT/'data'/'speech_inventory_packet.json',out/'data'/'speech_inventory_packet.json')
    fields=['packet_id','sample_partition','source','family','publication_date','language','office','section','period','selector','paragraph_count','text_sha256','reviewer_id','source_status','speaker','speech_date','passage_locator','target','proposition','stance','speech_act','conditions','deadline','review_notes']
    for partition,filename in (('development','speech_annotation_template.csv'),('reserve','speech_annotation_reserve.csv')):
        with (out/'data'/filename).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore')
            writer.writeheader()
            writer.writerows(dict(r,packet_id=packet['packet_id'],sample_partition=partition) for r in inventory['rows'] if ('development' if r['publication_date']<'2024-01-01' else 'reserve')==partition)

    report=audit(json.loads((ROOT/'data'/'pair_review_pool.json').read_text(encoding='utf-8')))
    (out/'data'/'corpus_audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    nlp_data=json.loads((ROOT/'data'/'nlp_challenge.json').read_text(encoding='utf-8'))
    nlp_report=json.loads((ROOT/'data'/'nlp_results.json').read_text(encoding='utf-8'))
    verify_report(nlp_data,nlp_report)
    for name in ('nlp_challenge.json','nlp_results.json'):
        shutil.copyfile(ROOT/'data'/name,out/'data'/name)
    compiled=compile_register(json.loads((ROOT/'data'/'evidence_register.json').read_text(encoding='utf-8')))
    (out/'data'/'evidence_register.json').write_text(json.dumps(compiled,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    matched=json.loads((ROOT/'data'/'matched_encoder_audit.json').read_text(encoding='utf-8'))
    contrast_spec=json.loads((ROOT/'data'/'stance_contrast_spec.json').read_text(encoding='utf-8'))
    contrast_result=json.loads((ROOT/'data'/'stance_contrast_results.json').read_text(encoding='utf-8'))
    fiscal=compile_fiscal(json.loads((ROOT/'data'/'fiscal_revenue_vintages.json').read_text(encoding='utf-8')),armenian_data)
    crossed=validate_report(armenian_data,inventory,contrast_spec,json.loads((ROOT/'data'/'cross_context_spec.json').read_text(encoding='utf-8')),json.loads((ROOT/'data'/'cross_context_results.json').read_text(encoding='utf-8')),matched)
    for name,value in [('fiscal_audit.json',fiscal),('cross_context_audit.json',crossed)]:
        (out/'data'/name).write_text(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    with (out/'data'/'cross_context_review.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['packet_id','review_id','source','date','anchor','target_hy','reviewer_id','source_status','stance','scope','review_notes']
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in sorted(crossed['design']['examples'],key=lambda x:hashlib.sha256(x['id'].encode()).hexdigest()):
            w.writerow(dict(packet_id=crossed['design']['packet_id'],review_id=hashlib.sha256(r['id'].encode()).hexdigest()[:20],source=r['premise_source'],date=r['premise_date'],anchor=r['premise_anchor'],target_hy=r['target_hy']))
    for name,value in [('matched_encoder_summary.json',compile_audit(armenian_data,inventory,matched)),
                       ('stance_contrast_audit.json',compile_contrast_audit(armenian_data,inventory,contrast_spec,contrast_result,matched)),
                       ('position_ledger.json',compile_ledger(armenian_data,inventory,json.loads((ROOT/'data'/'position_comparisons.json').read_text(encoding='utf-8')),compiled,fiscal))]:
        (out/'data'/name).write_text(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')

    challenge=compile_contrast_audit(armenian_data,inventory,contrast_spec,contrast_result,matched)['challenge']
    with (out/'data'/'contrast_review_template.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['challenge_id','variant_id','source','date','anchor','target_hy','reviewer_id','source_status','stance','scope','review_notes']
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader()
        for pair in challenge['pairs']:
            for variant in pair['variants']:
                writer.writerow(dict(pair,challenge_id=challenge['challenge_id'],variant_id=variant['id'],target_hy=variant['target_hy'],scope=''))
    shutil.copyfile(ROOT/'data'/'pair_review_pool.json',out/'data'/'pair_review_pool.json')
    shutil.copyfile(ROOT/'site'/'translations.json',out/'data'/'translations.json')
    counts={}
    provenance={'mode':'repository_snapshot','built_at':datetime.now(timezone.utc).isoformat(),'commit':os.environ.get('GITHUB_SHA')}
    for name in DATASETS:
        rows=json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))
        if not isinstance(rows,list) or not rows:
            raise ValueError(f'Empty dataset: {name}')
        if name=='research_events.json' and stream_db is not None:
            rows,excluded=matched_snapshot(rows,stream_db)
            if not rows:
                raise ValueError('No exact curated matches in database; refusing empty database snapshot.')
            provenance.update(mode='matched_database_snapshot',matched=len(rows),excluded=excluded)
        counts[name]=len(rows)
        (out/'data'/name).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    load=lambda name:json.loads((out/'data'/name).read_text(encoding='utf-8'))
    obs=compile_observatory(compiled,inventory,load('position_ledger.json'),fiscal,load('matched_encoder_summary.json'),crossed,report,armenian_drafts,load('historical_comparison.json'),load('research_events.json'),json.loads((ROOT/'data'/'election_turnout_2021.json').read_text(encoding='utf-8')))
    with tempfile.TemporaryDirectory() as replay_dir:
        obs['fiscal_replay']=fiscal_replay(Path(replay_dir)/'observations.db',fiscal)
    (out/'data'/'observatory.json').write_text(json.dumps(obs,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    provenance.update(historical_count=counts['historical_comparison.json'],research_count=counts['research_events.json'])
    (out/'data'/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf-8')
    return out

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output')
    parser.add_argument('--stream-db',help='Optional enriched SQLite database; exact curated matches only')
    args=parser.parse_args()
    print('Website built:',build(args.output,args.stream_db))




