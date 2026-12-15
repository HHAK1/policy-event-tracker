"""Replay historical milestones into Kafka."""
import json
import time
from pathlib import Path

def replay_order(events):
    return [events[i] for i in (3, 1, 2, 0, 3)]

def expanded_order(events):
    return [events[-1], *events[:-1], events[-1]]

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--expanded", action="store_true")
    args = parser.parse_args()
    from kafka import KafkaProducer
    events = json.loads((Path(__file__).parent / ('data/expanded_events.json' if args.expanded else 'data/events.json')).read_text(encoding='utf-8'))
    producer = KafkaProducer(bootstrap_servers='localhost:9092', value_serializer=lambda v: json.dumps(v).encode('utf-8'))
    try:
        for event in (expanded_order(events) if args.expanded else replay_order(events)):
            producer.send('policy-events', value=event).get(timeout=30)
            print('Sent:', event['event_date'], event['title'], flush=True)
            time.sleep(1)
    finally:
        producer.close()

if __name__ == '__main__':
    main()
