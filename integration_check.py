"""Run a real Kafka -> Spark -> SQLite experiment on an isolated fresh broker."""
import json
import os
import sqlite3
import subprocess
import sys
import time
from pathlib import Path
from datetime import date
from collections import Counter
from producer import replay_order
from storage import FIELDS

OUT=Path('integration-output')
def wait_for(check, seconds, process=None):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        if process is not None and process.poll() is not None:
            raise RuntimeError('Spark terminated early: '+str(process.returncode))
        try:
            result=check()
            if result: return result
        except (sqlite3.Error,OSError): pass
        time.sleep(2)
    raise TimeoutError('Expected condition was not reached; see Spark log.')

def main():
    from kafka import KafkaProducer
    from kafka.admin import KafkaAdminClient, NewTopic
    from kafka.errors import KafkaError
    OUT.mkdir(exist_ok=True)
    db=OUT/'events.db'; windows=OUT/'windows.db'
    if db.exists() or windows.exists(): raise RuntimeError('Use a fresh output directory')
    rows=json.loads(Path('data/events.json').read_text(encoding='utf-8'))
    messages=replay_order(rows)
    def connect():
        try:
            admin=KafkaAdminClient(bootstrap_servers='localhost:9092',request_timeout_ms=5000,api_version_auto_timeout_ms=3000)
            try:
                if 'policy-events' not in admin.list_topics():
                    admin.create_topics([NewTopic(name='policy-events',num_partitions=1,replication_factor=1)])
            finally: admin.close()
            return True
        except KafkaError: return False
    wait_for(connect,120)
    p=KafkaProducer(bootstrap_servers='localhost:9092',value_serializer=lambda v:json.dumps(v).encode(),acks='all')
    sent=[]
    def send(row):
        m=p.send('policy-events',key=row['event_id'].encode(),value=row).get(timeout=30)
        sent.append({'id':row['event_id'],'date':row['event_date'],'offset':m.offset})
    def read(path,sql):
        if not path.exists(): return []
        with sqlite3.connect(path) as con:return con.execute(sql).fetchall()
    command=['spark-submit','--packages','org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3','stream.py','--windows','--db',str(db),'--window-db',str(windows),'--checkpoint',str(OUT/'checkpoint')]
    expected=sorted((r['event_date'],r['event_id']) for r in rows)
    # Windows anchored to epoch; case is unassigned for the original replay.
    epoch=date(1970,1,1)
    expected_windows=Counter(((date.fromisoformat(r['event_date'])-epoch).days//30,r.get('case_id') or 'unassigned') for r in rows)
    def window_counts():
        raw=read(windows,'SELECT window_start,case_id,unique_events FROM event_windows')
        return {((date.fromisoformat(d[:10])-epoch).days//30,c):v for d,c,v in raw}
    with (OUT/'spark.log').open('w') as log:
        proc=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
        try:
            send(messages[0])
            wait_for(lambda:len(read(db,'SELECT event_id FROM events'))==1,240,proc)
            for row in messages[1:]:send(row)
            # Add invalid record after the five intended messages.
            bad=dict(rows[0],event_id='invalid-demo',event_date='not-a-date')
            send(bad)
            wait_for(lambda:read(db,'SELECT event_date,event_id FROM events ORDER BY event_date,event_id')==expected and window_counts()==dict(expected_windows),240,proc)
            # Wait for the final Kafka offset to be committed by both streaming queries.
            def offsets_done():
                for kind in ('events','windows'):
                    root=OUT/'checkpoint'/kind
                    commits=sorted((int(x.name) for x in (root/'commits').glob('*') if x.name.isdigit()),reverse=True)
                    if not commits:return False
                    lines=(root/'offsets'/str(commits[0])).read_text().splitlines()
                    end=json.loads(lines[-1])['policy-events']['0']
                    if end<sent[-1]['offset']+1:return False
                return True
            wait_for(offsets_done,180,proc)
            actual=read(db,'SELECT event_date,event_id FROM events ORDER BY event_date,event_id')
            assert actual==expected
            assert window_counts()==dict(expected_windows)
            report={'status':'passed','valid_messages_sent':5,'invalid_messages_sent':1,'unique_events':len(actual),'duplicate_messages':1,'chronological_rows':actual,'window_counts':[{'epoch_window':k[0],'case':k[1],'count':v} for k,v in window_counts().items()],'kafka_offsets':sent}
            (OUT/'report.json').write_text(json.dumps(report,indent=2))
            print(json.dumps(report,indent=2),flush=True)
        finally:
            p.close()
            proc.terminate()
            try:proc.wait(timeout=30)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
if __name__=='__main__':main()
