"""Immutable annual fiscal observation replay; approval-date cutoff, not publication discovery time.

Separates source date (report approval) from actual ingestion order. Uses exact
monetary strings and idempotent event IDs. Runs without Kafka for reproducibility;
can be used as a micro-batch sink by a future Spark/Kafka job.
"""
import argparse,json,random,sqlite3
from datetime import date
from pathlib import Path
from pair_review import digest
from fiscal_audit import compile_fiscal,VINTAGES
from armenian_ml import read

def observations(panel):
    events=[]
    for r in panel['rows']:
        for vintage in VINTAGES:
            identity=dict(year=r['year'],category=r['category'],vintage=vintage,source=r['source']['url'],approval_date=r['source']['document_date'])
            events.append(dict(identity,event_id=digest(identity),value_thousand_amd=r['values_thousand_amd'][vintage]))
    return events

def ingest(db,events):
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE IF NOT EXISTS fiscal_events (event_id TEXT PRIMARY KEY, approval_date TEXT NOT NULL, payload TEXT NOT NULL)')
        for r in events:
            identity={k:r[k] for k in ('year','category','vintage','source','approval_date')}
            if digest(identity)!=r['event_id']:raise ValueError('Identity mismatch')
            date.fromisoformat(r['approval_date'])
            payload=json.dumps(r,sort_keys=True,separators=(',',':'),ensure_ascii=False)
            old=con.execute('SELECT payload FROM fiscal_events WHERE event_id=?',(r['event_id'],)).fetchone()
            if old and old[0]!=payload:raise ValueError('Immutable observation conflict; correction needs a new source version')
            con.execute('INSERT OR IGNORE INTO fiscal_events VALUES (?,?,?)',(r['event_id'],r['approval_date'],payload))

def as_of(db,cutoff):
    date.fromisoformat(cutoff)
    with sqlite3.connect(db) as con:
        return [json.loads(x[0]) for x in con.execute('SELECT payload FROM fiscal_events WHERE approval_date<=? ORDER BY approval_date,event_id',(cutoff,))]

def replay(db,panel):
    events=observations(panel);messages=events+events[:4];random.Random(42).shuffle(messages)
    for i in range(0,len(messages),7):ingest(db,messages[i:i+7])
    return dict(raw_messages=len(messages),unique_observations=len(as_of(db,'9999-12-31')),cutoffs=[dict(date=d,observations=len(as_of(db,d))) for d in ['2019-01-01','2019-12-31','2020-12-31','2021-12-31']])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--db',default='fiscal_observations.db');a=p.parse_args()
    panel=compile_fiscal(read(Path('data/fiscal_revenue_vintages.json')),read(Path('data/armenian_statement_pilot.json')))
    print(json.dumps(replay(a.db,panel),indent=2))
