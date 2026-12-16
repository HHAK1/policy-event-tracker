"""Replay group-held-out labelled real headlines through Kafka and Spark."""
import json,sqlite3,subprocess
from pathlib import Path
from integration_check import wait_for
from publication_model import load_labels
from stream_publications import split
def main():
    from kafka import KafkaProducer
    from kafka.admin import KafkaAdminClient,NewTopic
    from kafka.errors import KafkaError
    from sklearn.metrics import classification_report,confusion_matrix
    out=Path('ml-integration-output');out.mkdir(exist_ok=True)
    db=out/'predictions.db'
    if db.exists():raise ValueError('Fresh output required')
    train,test=split(load_labels())
    def ready():
        try:
            a=KafkaAdminClient(bootstrap_servers='localhost:9092',request_timeout_ms=5000,api_version_auto_timeout_ms=3000)
            try:
                if 'publication-ml' not in a.list_topics():a.create_topics([NewTopic(name='publication-ml',num_partitions=1,replication_factor=1)])
            finally:a.close()
            return True
        except KafkaError:return False
    wait_for(ready,120)
    producer=KafkaProducer(bootstrap_servers='localhost:9092',value_serializer=lambda r:json.dumps(r).encode(),acks='all')
    with (out/'spark.log').open('w') as log:
        proc=subprocess.Popen(['spark-submit','--packages','org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3','stream_publications.py','--db',str(db),'--checkpoint',str(out/'checkpoint')],stdout=log,stderr=subprocess.STDOUT)
        try:
            offsets=[]
            for row in [*test,test[0]]:
                payload={k:row[k] for k in ('id','headline','source')};payload['language']='en'
                offsets.append(producer.send('publication-ml',value=payload).get(timeout=30).offset)
            offsets.append(producer.send('publication-ml',value={'id':'invalid','headline':'','source':'https://example.org','language':'en'}).get(timeout=30).offset)
            def complete():
                commits=sorted([int(p.name) for p in (out/'checkpoint'/'commits').glob('*') if p.name.isdigit()],reverse=True)
                if not commits:return False
                offset=json.loads((out/'checkpoint'/'offsets'/str(commits[0])).read_text().splitlines()[-1])['publication-ml']['0']
                return offset>=offsets[-1]+1
            wait_for(complete,300,proc)
            with sqlite3.connect(db) as con:
                rows=con.execute('SELECT publication_id,predicted_type,max_probability,model_id FROM predictions').fetchall()
            assert len(rows)==len(test) and {r[0] for r in rows}=={r['id'] for r in test}
            assert all(0<=r[2]<=1 for r in rows)
            pred={r[0]:r[1] for r in rows};labels=sorted({r['label'] for r in train})
            truth=[r['label'] for r in test];y=[pred[r['id']] for r in test]
            report={'status':'passed','train_n':len(train),'heldout_n':len(test),'train_groups':sorted({r['group'] for r in train}),'test_groups':sorted({r['group'] for r in test}),'messages_sent':len(offsets),'unique_predictions':len(rows),'model_id':rows[0][3],'metrics':classification_report(truth,y,labels=labels,zero_division=0,output_dict=True),'label_order':labels,'confusion_matrix':confusion_matrix(truth,y,labels=labels).tolist(),'predictions':[{'id':r['id'],'human_label':r['label'],'predicted':pred[r['id']]} for r in test]}
            (out/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
        finally:
            producer.close();proc.terminate()
            try:proc.wait(timeout=30)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
if __name__=='__main__':main()
