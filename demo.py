"""Local practice demo: no Kafka, Spark or extra packages needed."""
import json
from pathlib import Path
from producer import replay_order, expanded_order
from storage import save_events, timeline
import argparse
parser = argparse.ArgumentParser()
parser.add_argument("--expanded", action="store_true")
args = parser.parse_args()
db = "expanded.db" if args.expanded else "demo.db"
events = json.loads((Path(__file__).parent / ('data/expanded_events.json' if args.expanded else 'data/events.json')).read_text())
for i, event in enumerate(expanded_order(events) if args.expanded else replay_order(events), 1):
    save_events([event], db)
    print(f'Message {i}: {event["event_date"]} | stored unique events: {len(timeline(db))}')
print('\nFinal timeline:')
for row in timeline(db):
    print(' | '.join(row))
