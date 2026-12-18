"""Validate and compile documented claims and narrow commitment outcomes.

Evidence relations are manually assigned, not model predictions. No actor score.
"""
import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

SCHEMA = 'apw-evidence-v1'
KINDS = {'factual_claim', 'commitment'}
SCOPES = {'individual', 'joint', 'institutional'}
ROLES = {'counterparty', 'mediator', 'legal_authority', 'statistical_authority', 'implementer', 'same_party', 'observer'}
CLAIM_RELATIONS = {'corroborates', 'contradicts', 'context'}
COMMITMENT_RELATIONS = {'target_completed', 'progress', 'outstanding', 'reported_departure', 'context', 'mixed_outcome', 'legal_effect'}
TEXT_FIELDS = ('title', 'statement', 'criterion', 'conditions', 'limit')
SOURCE_FIELDS = ('publisher', 'url', 'locator', 'document_date')


def day(value):
    if not isinstance(value, str) or len(value) != 10:
        raise ValueError('Require exact ISO calendar date')
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError('Require canonical date')
    return parsed


def text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Missing text')
    return value


def bilingual(value):
    if not isinstance(value, dict) or set(value) != {'en', 'hy'}:
        raise ValueError('Require English and Armenian text')
    for v in value.values():
        text(v)


def check_source(source):
    if set(source) != set(SOURCE_FIELDS):
        raise ValueError('Invalid source fields')
    for field in SOURCE_FIELDS:
        text(source[field])
    url = urlsplit(source['url'])
    if url.scheme != 'https' or not url.hostname or url.username or url.password or url.port:
        raise ValueError('Source must be a plain HTTPS URL')
    return day(source['document_date'])


def derive(case):
    """Use only the explicit coded relationship, never topical proximity."""
    relations = {e['relation'] for e in case['evidence']}
    if case['kind'] == 'factual_claim':
        # The same party repeating an assertion cannot corroborate it.
        elig = {e['relation'] for e in case['evidence'] if e['role'] in
                {'counterparty', 'mediator', 'legal_authority', 'statistical_authority'}
                and e['source']['publisher'] != case['anchor']['publisher']}
        if {'corroborates', 'contradicts'} <= elig:
            status = 'conflicting_evidence'
        elif 'contradicts' in elig:
            status = 'contradicted'
        elif 'corroborates' in elig:
            status = 'supported'
        else:
            status = 'insufficient_evidence'
        return {'status': status, 'timing': 'not_applicable', 'days_from_deadline': None}
    completions = [e for e in case['evidence'] if e['relation'] in {'target_completed','legal_effect'}]
    timing, delta = 'not_applicable', None
    if completions and ('reported_departure' in relations or 'outstanding' in relations or 'mixed_outcome' in relations):
        status = 'conflicting_evidence'
    elif completions:
        status = 'completion_documented'
        # Unknown date does not become source publication date.
        exact_dates = {e['event_date'] for e in completions if e['event_date'] is not None}
        if case['deadline']:
            if len(exact_dates) == 1:
                delta = (day(next(iter(exact_dates))) - day(case['deadline'])).days
                timing = 'on_time' if delta <= 0 else 'after_deadline'
            else:
                timing = 'timing_unresolved'
    elif 'mixed_outcome' in relations:
        status = 'mixed_outcome_reported'
    elif 'reported_departure' in relations:
        status = 'reported_departure'
    elif 'progress' in relations:
        status = 'progress_documented'
    elif 'outstanding' in relations:
        status = 'outstanding_reported'
    else:
        status = 'insufficient_evidence'
    if case['deadline'] and not completions:
        timing = 'deadline_passed_unresolved' if day(case['cutoff']) > day(case['deadline']) else 'deadline_not_passed'
    return {'status': status, 'timing': timing, 'days_from_deadline': delta}


def validate_case(case, snapshot):
    start, cutoff = day(case['date']), day(case['cutoff'])
    if not start <= cutoff <= snapshot:
        raise ValueError('Invalid observation interval')
    if case['kind'] not in KINDS or case['scope'] not in SCOPES:
        raise ValueError('Invalid case type or scope')
    if (not isinstance(case['actors'], list) or not case['actors'] or
            len(set(case['actors'])) != len(case['actors'])):
        raise ValueError('Invalid actor attribution')
    for actor in case['actors']:
        text(actor)
    if case['scope'] == 'individual' and len(case['actors']) != 1:
        raise ValueError('Individual attribution requires exactly one actor')
    text(case['id'])
    text(case['topic'])
    for k in TEXT_FIELDS:
        bilingual(case[k])
    if check_source(case['anchor']) > cutoff:
        raise ValueError('Anchor unavailable at cutoff')
    if case['deadline'] is not None:
        if case['kind'] != 'commitment' or day(case['deadline']) < start:
            raise ValueError('Deadline must be prospective and commitment-specific')
    if not case['evidence']:
        raise ValueError('At least one evidence item required')
    relations = CLAIM_RELATIONS if case['kind'] == 'factual_claim' else COMMITMENT_RELATIONS
    seen = set()
    for e in case['evidence']:
        pub = check_source(e['source'])
        url = e['source']['url']
        if url == case['anchor']['url'] or url in seen:
            raise ValueError('Do not count the same source twice in a case')
        seen.add(url)
        if pub > cutoff or e['relation'] not in relations or e['role'] not in ROLES:
            raise ValueError('Ineligible evidence')
        bilingual(e['note'])
        when = day(e['event_date']) if e['event_date'] is not None else None
        if when and when > cutoff:
            raise ValueError('Evidence action after observation cutoff')
        if e['relation']=='mixed_outcome' and e['role']!='observer':
            raise ValueError('Mixed observation requires an independent observer role')
        if e['relation'] == 'legal_effect':
            if e['role'] != 'legal_authority' or when is None or not start <= pub <= when <= cutoff:
                raise ValueError('Prospective statutory effect requires legal authority and an explicit effective date')
        if e['relation'] == 'target_completed':
            if e['role'] not in {'implementer', 'mediator', 'legal_authority', 'counterparty'}:
                raise ValueError('Completion requires an operative documentary source')
            if pub < start or (when and not start <= when <= pub):
                raise ValueError('Completion must be retrospective and after commitment')
    return derive(case)


def compile_register(raw):
    if raw.get('schema') != SCHEMA or raw.get('review_mode') != 'single_researcher_documentary_pilot':
        raise ValueError('Wrong research schema or missing pilot qualification')
    snapshot = day(raw['snapshot_date'])
    seen = set()
    compiled = []
    for case in raw['cases']:
        if case['id'] in seen:
            raise ValueError('Duplicate case ID')
        seen.add(case['id'])
        outcome = validate_case(case, snapshot)
        compiled.append(dict(case, assessment=outcome))
    if not compiled:
        raise ValueError('Empty register')
    compiled.sort(key=lambda c:(c['date'], c['id']))
    return {'schema': SCHEMA, 'snapshot_date': raw['snapshot_date'],
            'review_mode': raw['review_mode'],
            'input_sha256': hashlib.sha256(json.dumps(raw, sort_keys=True, ensure_ascii=False,
                                                      separators=(',', ':')).encode()).hexdigest(),
            'counts': {'cases': len(compiled), 'types': dict(Counter(c['kind'] for c in compiled)),
                       'statuses': dict(Counter(c['assessment']['status'] for c in compiled))},
            'cases': compiled}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--input', default='data/evidence_register.json')
    p.add_argument('--output')
    a = p.parse_args()
    output = compile_register(json.loads(Path(a.input).read_text(encoding='utf-8')))
    print(json.dumps(output['counts'], indent=2))
    if a.output:
        Path(a.output).write_text(json.dumps(output, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
