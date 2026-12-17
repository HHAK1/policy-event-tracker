"""Frozen, score-blinded longitudinal review packet and independent-label agreement."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

SCHEMA = 'apw-pairs-v1'
TOPICS = {'karabakh_security', 'eu_integration', 'csto', 'border_peace', 'economic_policy'}
HOSTS = {'www.primeminister.am', 'www.president.am'}
SOURCE_FIELDS = ('source', 'document_id', 'locator', 'publication_date', 'text_sha256', 'office')
SOURCES = ('verified', 'unavailable', 'changed', 'unclear')
TRISTATE = ('yes', 'no', 'unclear')
STANCES = ('support', 'oppose', 'conditional', 'mixed', 'no_stance', 'unclear')
ACTS = ('factual_claim', 'forecast', 'commitment', 'normative_position', 'other', 'unclear')
RELATIONS = ('consistent', 'position_shift', 'qualified_change', 'incompatible_claims',
             'not_comparable', 'insufficient_evidence')
COMPARABLE = set(RELATIONS[:4])


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def source_key(row):
    return tuple(str(row[k]) for k in SOURCE_FIELDS)


def make_pool(pair_rows, passage_rows, provenance):
    if not pair_rows:
        raise ValueError('Empty pair sample')
    lookup = {}
    for p in passage_rows:
        key = source_key(p)
        metadata = {k: p[k] for k in ('selector', 'period', 'language')}
        if key in lookup and lookup[key] != metadata:
            raise ValueError('Conflicting passage metadata')
        lookup[key] = metadata
    pairs = []
    ids = set()
    for row in pair_rows:
        pid = row['pair_id']
        if pid in ids or row['topic'] not in TOPICS or row['language'] not in ('hy', 'en'):
            raise ValueError('Duplicate ID or invalid topic/language')
        ids.add(pid)
        pair = {k: row[k] for k in ('pair_id', 'topic', 'language')}
        for side in ('earlier', 'later'):
            item = {k: row[side+'_'+k] for k in SOURCE_FIELDS}
            meta = lookup[source_key(item)]
            u = urlsplit(item['source'])
            if u.scheme != 'https' or u.hostname not in HOSTS or u.username or u.password or u.port:
                raise ValueError('Unexpected source origin')
            if meta['language'] != row['language']:
                raise ValueError('Source language mismatch')
            item.update(selector=meta['selector'], period=meta['period'])
            item['locator'] = int(item['locator'])
            if item['locator'] < 1:
                raise ValueError('Invalid paragraph locator')
            if len(item['text_sha256']) != 64 or any(c not in '0123456789abcdef' for c in item['text_sha256']):
                raise ValueError('Invalid document text hash')
            pair[side] = item
        a, b = pair['earlier'], pair['later']
        if a['document_id'] == b['document_id'] or (date.fromisoformat(b['publication_date']) - date.fromisoformat(a['publication_date'])).days < 30:
            raise ValueError('Invalid longitudinal pair')
        pairs.append(pair)
    # Strip model ranks, similarity, and pre-existing labels; canonical order is not rank order.
    content = {'schema': SCHEMA, 'provenance': provenance, 'pairs': sorted(pairs, key=lambda x: x['pair_id'])}
    return dict(content, packet_id=digest(content))


def verify_pool(pool):
    content = {k: v for k, v in pool.items() if k != 'packet_id'}
    if content.get('schema') != SCHEMA or digest(content) != pool.get('packet_id'):
        raise ValueError('Wrong or modified packet')
    pairs = {p['pair_id']: p for p in pool['pairs']}
    if not pairs or len(pairs) != len(pool['pairs']):
        raise ValueError('Invalid pair IDs')
    return pairs


def check_choice(r, field, choices):
    if r.get(field) not in choices:
        raise ValueError('Missing or invalid ' + field)


def nonempty(r, field):
    if not isinstance(r.get(field), str) or not r[field].strip():
        raise ValueError('Missing ' + field)


def validate_label(r):
    for side in ('earlier', 'later'):
        check_choice(r, side+'_source_status', SOURCES)
        if r[side+'_source_status'] == 'verified':
            for field in ('speaker', 'proposition', 'context'):
                nonempty(r, side+'_'+field)
            check_choice(r, side+'_stance', STANCES)
            check_choice(r, side+'_act', ACTS)
            if r.get(side+'_speech_date'):
                date.fromisoformat(r[side+'_speech_date'])
    for field in ('same_actor', 'same_proposition', 'same_scope'):
        check_choice(r, field, TRISTATE)
    check_choice(r, 'relation', RELATIONS)
    nonempty(r, 'rationale')
    verified = all(r[s+'_source_status'] == 'verified' for s in ('earlier', 'later'))
    matches = [r[f] for f in ('same_actor', 'same_proposition', 'same_scope')]
    if r['relation'] in COMPARABLE:
        if not verified or matches != ['yes']*3:
            raise ValueError('Comparable relation requires two verified sources and all comparability gates')
        if r['earlier_speaker'].strip().casefold() != r['later_speaker'].strip().casefold():
            raise ValueError('Use the same canonical speaker name for both verified passages')
        for s in ('earlier', 'later'):
            nonempty(r, s+'_speech_date')
        if date.fromisoformat(r['earlier_speech_date']) >= date.fromisoformat(r['later_speech_date']):
            raise ValueError('Actual speech dates must establish chronological order')
        if r['relation'] == 'incompatible_claims' and any(r[s+'_act'] != 'factual_claim' for s in ('earlier', 'later')):
            raise ValueError('Incompatible factual claims require two factual speech acts')
        if r['relation'] in ('consistent', 'position_shift', 'qualified_change') and any(r[s+'_stance'] in ('unclear', 'no_stance') for s in ('earlier', 'later')):
            raise ValueError('Political position comparison requires two interpretable stances')
    if r['relation'] == 'not_comparable' and (not verified or 'no' not in matches):
        raise ValueError('Not comparable requires two verified sources and a failed comparability gate')


def validate_review(pool, review):
    pairs = verify_pool(pool)
    if review.get('schema') != SCHEMA or review.get('packet_id') != pool['packet_id']:
        raise ValueError('Review is for another packet')
    nonempty(review, 'reviewer_id')
    if not isinstance(review.get('labels'), dict):
        raise ValueError('Expected labels object')
    for pid, row in review['labels'].items():
        if pid not in pairs:
            raise ValueError('Unknown pair ID')
        try:
            validate_label(row)
        except (ValueError, TypeError) as e:
            raise ValueError(f'{pid}: {e}') from e
    return review['labels']


def agreement(a, b, field, ids, categories):
    ids = [pid for pid in ids if a[pid].get(field) in categories and b[pid].get(field) in categories]
    n = len(ids)
    if not n:
        return {'paired': 0, 'raw_agreement': None, 'kappa': None, 'confusion': {}, 'disagreement_ids': []}
    ca, cb = Counter(a[i][field] for i in ids), Counter(b[i][field] for i in ids)
    cross = Counter((a[i][field], b[i][field]) for i in ids)
    disagree = [i for i in ids if a[i][field] != b[i][field]]
    observed = 1 - len(disagree)/n
    expected = sum(ca[k]*cb[k] for k in categories)/n**2
    return {'paired': n, 'raw_agreement': observed,
            'kappa': None if expected == 1 else (observed-expected)/(1-expected),
            'confusion': {x: {y: cross[x,y] for y in categories} for x in categories},
            'disagreement_ids': disagree}


def evaluate(pool, review_a, review_b):
    a, b = validate_review(pool, review_a), validate_review(pool, review_b)
    if review_a['reviewer_id'].strip().casefold() == review_b['reviewer_id'].strip().casefold():
        raise ValueError('Two independent reviewer IDs required')
    paired = sorted(set(a) & set(b))
    fields = {'relation': RELATIONS, **{k: TRISTATE for k in ('same_actor','same_proposition','same_scope')}}
    for s in ('earlier','later'):
        fields.update({s+'_source_status': SOURCES, s+'_stance': STANCES, s+'_act': ACTS})
    results = {f: agreement(a,b,f,paired,c) for f,c in fields.items()}
    for side in ('earlier','later'):
        for field in (side+'_stance',side+'_act'):
            eligible = [i for i in paired if a[i][side+'_source_status'] == b[i][side+'_source_status'] == 'verified']
            results[field] = agreement(a,b,field,eligible,fields[field])
    both_comparable = [i for i in paired if a[i]['relation'] in COMPARABLE and b[i]['relation'] in COMPARABLE]
    return {'packet_id': pool['packet_id'], 'candidate_pairs': len(pool['pairs']),
            'completed_a': len(a), 'completed_b': len(b), 'paired': len(paired),
            'paired_by_language': dict(Counter(p['language'] for p in pool['pairs'] if p['pair_id'] in paired)),
            'metrics': results,
            'relation_given_both_comparable': agreement(a,b,'relation',both_comparable,RELATIONS[:4]),
            'interpretation': 'Independent annotation agreement, not truth accuracy or individual performance. No labels are automatically adjudicated.'}


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='command', required=True)
    pack = sub.add_parser('pack')
    pack.add_argument('pairs'); pack.add_argument('passages'); pack.add_argument('output')
    pack.add_argument('--run-id', required=True); pack.add_argument('--artifact-id', required=True)
    ev = sub.add_parser('evaluate')
    ev.add_argument('pool'); ev.add_argument('review_a'); ev.add_argument('review_b'); ev.add_argument('output')
    args = p.parse_args()
    if args.command == 'pack':
        result = make_pool(read_csv(args.pairs), read_csv(args.passages),
                           {'run_id': args.run_id, 'artifact_id': args.artifact_id})
        print(json.dumps({'pairs': len(result['pairs']), 'languages': dict(Counter(x['language'] for x in result['pairs'])), 'packet_id': result['packet_id']}))
    else:
        result = evaluate(*(json.loads(Path(f).read_text(encoding='utf-8')) for f in (args.pool,args.review_a,args.review_b)))
        print(json.dumps({k:result[k] for k in ('candidate_pairs','completed_a','completed_b','paired')}))
    write_json(args.output, result)

if __name__ == '__main__':
    main()
