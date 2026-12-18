"""Reproducible, compact matched-source encoder audit. No source body or weights exported."""
from collections import Counter
import argparse
import math
from armenian_ml import read,write,verify_report,compile_packet,statement_id,folds,metrics,TASKS,REGIMES
from pair_review import digest
from controlled_nlp import MODEL,REVISION
METHODS=('majority','char_target_only','balanced_char_target_text','e5_logreg','e5_balanced_logreg')

def import_encoder(data,inventory,baseline,encoder,audit):
    verify_report(data,inventory,baseline)
    if encoder['packet_id']!=baseline['packet_id'] or encoder['model']!=MODEL or encoder['revision']!=REVISION or not encoder['encoder_frozen']:
        raise ValueError('Encoder provenance mismatch')
    key=lambda r:{k:r[k] for k in ('statement_id','source','context_sha256','locator')}
    if sorted(map(key,baseline['contexts']),key=lambda r:r['statement_id'])!=sorted(map(key,encoder['contexts']),key=lambda r:r['statement_id']):
        raise ValueError('Unmatched source contexts')
    lookup={r['source']:r for r in inventory['rows']}
    byid={statement_id(r):r for r in data['rows']}
    matched={(r['source'],r['anchor']):r for r in audit if r['status']=='matched'}
    for r in baseline['contexts']:
        a=matched[(r['source'],byid[r['statement_id']]['anchor'])]
        if a['text_sha256']!=lookup[r['source']]['text_sha256'] or 'paragraph '+str(a['locator'])!=r['locator']:
            raise ValueError('Original document hash or location mismatch')
    # Reuse exact original out-of-fold assignments; compare metrics on same 48 passages.
    manifest={(r['regime'],r['held_out']):r for r in baseline['folds']}
    seen=set()
    for p in encoder['predictions']:
        k=(p['regime'],p['fold'],p['task'],p['method'],p['statement_id'])
        if k in seen: raise ValueError('Duplicate encoder prediction')
        seen.add(k); f=manifest[k[:2]]
        if p['statement_id'] not in f['test_ids'] or p['expected']!=byid[p['statement_id']][p['task']] or p['predicted'] not in TASKS[p['task']] or p['label_seen_in_train']!=(p['expected'] in {byid[i][p['task']] for i in f['train_ids']}): raise ValueError('Encoder prediction mismatch')
    if seen!={(r,h,t,m,i) for (r,h),f in manifest.items() for t in TASKS for m in ('majority','e5_logreg','e5_balanced_logreg') for i in f['test_ids']}: raise ValueError('Incomplete encoder predictions')
    for s in encoder['metrics']:
        p=[p for p in encoder['predictions'] if (p['regime'],p['task'],p['method'])==(s['regime'],s['task'],s['method'])]
        if any((not math.isclose(s[k],v,rel_tol=0,abs_tol=1e-12) if k=='macro_f1' else s[k]!=v) for k,v in metrics([x['expected'] for x in p],[x['predicted'] for x in p],TASKS[s['task']]).items()): raise ValueError('Nonreproducible encoder metric')
    records=[]
    for p in baseline['predictions']+[x for x in encoder['predictions'] if x['method']!='majority']:
        if p['task']!='stance' or p['method'] not in METHODS: continue
        records.append([p[k] for k in ('regime','fold','method','statement_id','predicted')])
    result=dict(schema='apw-matched-v1',packet_id=baseline['packet_id'],dataset_sha256=digest(data),model=MODEL,revision=REVISION,run_url='https://github.com/HHAK1/policy-event-tracker/actions/runs/50291677966',artifact_id=17224955713,baseline_environment=baseline['environment'],encoder_sklearn=encoder['sklearn'],contexts=baseline['contexts'],retrieval_audit=audit,predictions=records)
    # Avoid checking truth against the same report; derive from original input.
    compile_audit(data,inventory,result)
    return result

def compile_audit(data,inventory,report):
    packet,_=compile_packet(data,inventory)
    if report['schema']!='apw-matched-v1' or report['packet_id']!=packet['packet_id'] or report['dataset_sha256']!=digest(data) or report['model']!=MODEL or report['revision']!=REVISION:
        raise ValueError('Invalid matched experiment')
    items={r['statement_id']:r for r in packet['items']}
    rows=report['contexts']; byid={statement_id(r):r for r in data['rows']}
    if len({r['statement_id'] for r in rows})!=len(rows): raise ValueError('Duplicate source')
    matched={(r['source'],r['anchor']):r for r in report['retrieval_audit'] if r['status']=='matched'}
    for r in rows:
        meta=items[r['statement_id']]; label=byid[r['statement_id']]
        if r['source_mode']!='official_extraction_hash_match' or any(r[k]!=meta[k] for k in ('source','family','publication_date','target_id')) or r['speaker']!=label['speaker']: raise ValueError('Invalid source context')
        a=matched[(r['source'],label['anchor'])]
        if a['text_sha256']!=meta['inventory_document_sha256'] or r['locator']!='paragraph '+str(a['locator']): raise ValueError('Document hash mismatch')
    required={(g,h,m,r['statement_id']) for g in REGIMES for h,tr,te in folds(rows,g) for m in METHODS for r in te}
    pred={}
    for g,h,m,sid,p in report['predictions']:
        k=(g,h,m,sid)
        if k in pred or p not in TASKS['stance']: raise ValueError('Bad matched prediction')
        pred[k]=p
    if set(pred)!=required: raise ValueError('Incomplete or unmatched predictions')
    stats=[]
    for g in REGIMES:
        for m in METHODS:
            p=[(byid[k[3]]['stance'],v) for k,v in pred.items() if k[0]==g and k[2]==m]
            stats.append(dict(regime=g,method=m,**metrics([x[0] for x in p],[x[1] for x in p],TASKS['stance'])))
    return {k:v for k,v in report.items() if k not in ('predictions','contexts','retrieval_audit')}|dict(metrics=stats,matched=len(rows),total=len(items),missing=[dict(statement_id=sid,source=v['source']) for sid,v in items.items() if sid not in {r['statement_id'] for r in rows}],independent_reviews=0)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('dataset');p.add_argument('inventory');p.add_argument('artifact_dir');p.add_argument('output');a=p.parse_args()
    from pathlib import Path
    path=Path(a.artifact_dir)
    write(a.output,import_encoder(read(a.dataset),read(a.inventory),read(path/'matched-baselines.json'),read(path/'transformer-probe.json'),read(path/'retrieval-audit.json')))


def compile_contrast_audit(data,inventory,spec,report,matched):
    from contrast_lab import compile_challenge, summarize, REGIMES as G, METHODS as M, LABELS, NLI_MODEL,NLI_REVISION
    challenge=compile_challenge(data,inventory,spec)
    if report['challenge_id']!=challenge['challenge_id'] or report['source_mode']!='official_extraction_hash_match' or report['models']!=list(M) or report['nli']!={'model':NLI_MODEL,'revision':NLI_REVISION,'neutral':'abstain'} or report['encoder']!={'model':MODEL,'revision':REVISION}:
        raise ValueError('Contrast provenance mismatch')
    source={r['statement_id']:r for r in matched['contexts']}
    pairs={r['statement_id']:r for r in challenge['pairs']}
    rows=report['contexts']
    if not rows or len({r['statement_id'] for r in rows})!=len(rows): raise ValueError('Bad contrast source coverage')
    for r in rows:
        sid=r['statement_id']
        if sid not in pairs or any(r[k]!=source[sid][k] for k in ('source','locator','context_sha256','family','speaker','target_id','publication_date')): raise ValueError('Contrast context differs from verified original')
    expected={(g,h):(sorted(r['statement_id'] for r in tr),sorted(r['statement_id'] for r in te)) for g in G for h,tr,te in folds(rows,g)}
    actual={(f['regime'],f['held_out']):(f['train_ids'],f['test_ids']) for f in report['folds']}
    if actual!=expected or len(actual)!=len(report['folds']): raise ValueError('Invalid contrast folds')
    variants={v['id']:(p['statement_id'],v['expected']) for p in challenge['pairs'] for v in p['variants']}
    seen=set(); pred=[]
    for p in report['predictions']:
        k=(p['regime'],p['fold'],p['method'],p['variant_id'])
        if k in seen or p['method'] not in M or p['statement_id'] not in actual[k[:2]][1] or variants[p['variant_id']]!=(p['statement_id'],p['expected']) or p['predicted'] not in (*LABELS,'abstain') or (p['method']!='nli_zero_shot' and p['predicted']=='abstain'):
            raise ValueError('Invalid contrast prediction')
        seen.add(k);pred.append(p)
    required={(g,h,m,v['id']) for (g,h),(tr,te) in actual.items() for m in M for sid in te for v in pairs[sid]['variants']}
    if seen!=required: raise ValueError('Incomplete contrast predictions')
    stats=[]; audited={}
    for g in G:
        for m in M:
            pp=[p for p in pred if (p['regime'],p['method'])==(g,m)]
            v=summarize(pp)
            if m in ('constant','text_only') and (v['pair_accuracy']!=0 or v['accuracy']!=.5): raise ValueError('Control cannot discriminate same-text alternatives')
            audited[g,m]=v
            stats.append(dict(regime=g,method=m,**v))
    if len(report['metrics'])!=len(stats) or any(audited[m['regime'],m['method']]!={k:v for k,v in m.items() if k not in ('regime','method')} for m in report['metrics']): raise ValueError('Contrast metrics mismatch')
    # Post-hoc diagnostic: label balance across examples does not balance
    # affirmative-vs-negative orientation. Equal-weight the two source strata.
    orientation={p['statement_id']:p['variants'][0]['expected'] for p in challenge['pairs']}
    for row in stats:
        pp=[p for p in pred if (p['regime'],p['method'])==(row['regime'],row['method'])]
        strata={y:summarize([p for p in pp if orientation[p['statement_id']]==y]) for y in LABELS if any(orientation[p['statement_id']]==y for p in pp)}
        row['orientation_strata']={y:{'pairs':v['pairs'],'pair_accuracy':v['pair_accuracy']} for y,v in strata.items()}
        row['balanced_pair_accuracy']=sum(v['pair_accuracy'] for v in strata.values())/len(strata) if len(strata)==2 else None
    # Zero-shot model does not train on any folds and must predict identically in all splits.
    nli={}
    for p in pred:
        if p['method']=='nli_zero_shot':
            if nli.setdefault(p['variant_id'],p['predicted'])!=p['predicted']: raise ValueError('Zero-shot output differs across folds')
    return dict(challenge=challenge,metrics=stats,run_url='https://github.com/HHAK1/policy-event-tracker/actions/runs/50340945268',artifact_id=17245389231,matched=len(rows),total=len(pairs),model=report['nli'],predictions=[{k:p[k] for k in ('regime','method','variant_id','predicted')} for p in pred],interpretation=report['interpretation'])
