"""Produce exact five-history-message sequence; optional isolated invalid record."""
import argparse
from psl.pipeline import broker,replay_events,send
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--bootstrap",default="localhost:9092")
    p.add_argument("--invalid",action="store_true")
    p.add_argument("--repeat-only",action="store_true")
    a=p.parse_args()
    producer=broker(a.bootstrap,"replay")
    try:
        rows=replay_events()[-1:] if a.repeat_only else replay_events()
        if a.invalid:rows.append({"kind":"replay","event_id":"invalid"})
        for r in rows:
            m=send(producer,"replay",r)
            print(f"ack partition={m.partition} offset={m.offset} id={r['event_id']}",flush=True)
    finally:producer.close()
if __name__=="__main__":main()
