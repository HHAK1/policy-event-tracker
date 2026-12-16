"""Descriptive chronology, not a political truth score."""
import json
from pathlib import Path
from datetime import date
from collections import Counter

PERIODS = (
    ('pre_2018','2016-01-01','2018-05-08'),
    ('prewar','2018-05-08','2020-09-27'),
    ('war','2020-09-27','2020-11-10'),
    ('postwar','2020-11-10','2023-09-19'),
    ('artsakh_crisis','2023-09-19','2024-01-01'),
    ('recent','2024-01-01','2026-12-17'),
)
def period_of(value):
    for name,start,end in PERIODS:
        if start <= value < end:
            return name
    raise ValueError('Date outside study period: '+value)

def load_history():
    return json.loads((Path(__file__).parent/'data/historical_comparison.json').read_text(encoding='utf-8'))

def summary(rows):
    counts={p[0]:Counter() for p in PERIODS}
    for r in rows:
        counts[period_of(r['event_date'])][r['kind']]+=1
    return {p:dict(c) for p,c in counts.items()}

def interval(rows,first,second):
    by_id={r['id']:r for r in rows}
    a,b=by_id[first],by_id[second]
    if a['case_id']!=b['case_id']:
        raise ValueError('Different policy cases')
    return (date.fromisoformat(b['event_date'])-date.fromisoformat(a['event_date'])).days

if __name__=='__main__':
    rows=load_history()
    print(json.dumps({'selected_records':len(rows),'coverage_counts_only':summary(rows),
        'documented_intervals_days':{
            'cepa_signature_to_full_effect':interval(rows,'hist-006','hist-016'),
            'border_regulation_signature_to_effect':interval(rows,'hist-023','hist-024'),
            'vienna_commitment_to_draft_delivery':interval(rows,'hist-002','hist-003'),
            'peace_initialling_to_text_publication':interval(rows,'hist-025','hist-026')
        }},indent=2))
