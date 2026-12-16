"""Curated case-level dataset and replay; never merge candidate headlines automatically."""
import argparse
import json
from pathlib import Path
from collections import Counter
from datetime import date
from storage import save_events, timeline
from producer import expanded_order

def load_research():
    return json.loads((Path(__file__).parent / 'data/research_events.json').read_text(encoding='utf-8'))

def case_summary(events):
    result = {}
    for case in sorted({e['case_id'] for e in events}):
        rows = sorted((e for e in events if e['case_id'] == case), key=lambda e: (e['event_date'], e['event_id']))
        result[case] = {'count': len(rows), 'first': rows[0]['event_date'], 'last': rows[-1]['event_date'],
                        'categories': dict(Counter(e['category'] for e in rows))}
        if case == 'accession_law':
            stages = {e['stage']: date.fromisoformat(e['event_date']) for e in rows}
            result[case]['adoption_to_force_days'] = (stages['entry_into_force'] - stages['adoption']).days
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--kafka', action='store_true', help='Send reviewed events to Kafka instead of local SQLite')
    args = parser.parse_args()
    events = load_research()
    messages = expanded_order(events)
    if args.kafka:
        from kafka import KafkaProducer
        import time
        p = KafkaProducer(bootstrap_servers='localhost:9092', value_serializer=lambda v: json.dumps(v).encode('utf-8'))
        try:
            for e in messages:
                p.send('policy-events', key=e['event_id'].encode(), value=e).get(timeout=30)
                print('Sent', e['event_id'], flush=True)
                time.sleep(0.5)
        finally:
            p.close()
    else:
        save_events(messages, 'research.db')
        print('Messages:', len(messages), '| unique stored:', len(timeline('research.db')))
    print(json.dumps(case_summary(events), indent=2))

if __name__ == '__main__':
    main()
