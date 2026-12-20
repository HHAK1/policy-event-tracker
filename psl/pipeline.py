"""Isolated PSL Kafka/Spark stream. Publication predictions are not legal events."""
import argparse
import hashlib
import json
import logging
import sqlite3
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from publication_model import load_labels
from stream_publications import split, train_model, MODEL_VERSION

ROOT = Path(__file__).resolve().parents[1]
TOPICS = {"replay": "psl-policy-replay", "live": "psl-policy-publications"}
LOG = logging.getLogger("psl")
def now():
    return datetime.now(timezone.utc).isoformat()

def atomic_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(path.suffix + ".tmp")
    partial.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    partial.replace(path)

def model():
    train, test = split(load_labels())
    ident = MODEL_VERSION + "-" + hashlib.sha256(json.dumps(train, sort_keys=True).encode()).hexdigest()[:12]
    return train_model(train), ident

def evaluation():
    from sklearn.dummy import DummyClassifier
    from sklearn.metrics import classification_report, confusion_matrix
    import sklearn
    train, test = split(load_labels())
    X, y = [x["headline"] for x in train], [x["label"] for x in train]
    xx, yy = [x["headline"] for x in test], [x["label"] for x in test]
    labels = sorted(set(y))
    def score(p):
        return {"metrics": classification_report(yy, p, labels=labels, zero_division=0, output_dict=True),
                "confusion_matrix": confusion_matrix(yy, p, labels=labels).tolist()}
    return {"train": len(train), "test": len(test), "labels": labels,
            "train_groups": len(set(x["group"] for x in train)), "test_groups": len(set(x["group"] for x in test)),
            "train_counts": dict(Counter(y)), "test_counts": dict(Counter(yy)), "sklearn": sklearn.__version__,
            "model": score(train_model(train).predict(xx)),
            "baseline": score(DummyClassifier(strategy="most_frequent").fit(X, y).predict(xx))}

def replay_events():
    records = json.loads((ROOT / "data/events.json").read_text())
    return [dict(records[i], kind="replay", date_basis="curated historical milestone") for i in [3, 1, 2, 0, 3]]

def validate(raw, mode):
    r = json.loads(raw)
    if not isinstance(r, dict) or r.get("kind") != mode:
        raise ValueError("wrong kind")
    for k in ("event_id", "title", "source", "event_date", "date_basis"):
        if not isinstance(r.get(k), str) or not r[k].strip() or len(r[k]) > 2000:
            raise ValueError("missing or oversized " + k)
    if date.fromisoformat(r["event_date"]).isoformat() != r["event_date"]:
        raise ValueError("noncanonical date")
    u = urlsplit(r["source"])
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        raise ValueError("invalid source")
    if mode == "live":
        from collect import PM_PATTERN
        if u.netloc != "www.primeminister.am" or not PM_PATTERN.fullmatch(u.path) or u.query or u.fragment:
            raise ValueError("unapproved publication URL")
        canonical = "https://" + u.hostname + u.path.rstrip("/") + "/"
        if canonical != r["source"] or r["event_id"] != "pub-" + hashlib.sha256(canonical.encode()).hexdigest():
            raise ValueError("noncanonical identity")
        if "/".join(r["event_date"].split("-")) not in u.path:
            raise ValueError("publication date conflicts with URL")
        if r.get("category") is not None:
            raise ValueError("publication cannot assert legal category")
    elif r.get("category") not in {"government_position", "statement", "adoption", "entry_into_force"}:
        raise ValueError("unknown curated category")
    return {k: r.get(k) for k in ("event_id", "event_date", "kind", "category", "title", "source", "date_basis")}

class Sink:
    def __init__(self, path, mode, stream_id, classifier, model_id):
        self.path, self.mode, self.stream_id = Path(path), mode, stream_id
        self.classifier, self.model_id = classifier, model_id
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as con:
            con.executescript("""
            CREATE TABLE IF NOT EXISTS events(event_id TEXT PRIMARY KEY, event_date TEXT NOT NULL,
              payload TEXT NOT NULL, prediction TEXT NOT NULL, confidence REAL NOT NULL, model_id TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS messages(stream_id TEXT, topic TEXT, partition_id INTEGER, offset_id INTEGER,
              event_id TEXT, event_date TEXT, outcome TEXT NOT NULL, late INTEGER NOT NULL,
              processed_at TEXT NOT NULL, latency_ms REAL, reason TEXT,
              PRIMARY KEY(stream_id,topic,partition_id,offset_id));
            CREATE TABLE IF NOT EXISTS metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
            """)
            con.execute("INSERT OR IGNORE INTO metadata VALUES('mode',?)", (mode,))
            if con.execute("SELECT value FROM metadata WHERE key='mode'").fetchone()[0] != mode:
                raise ValueError("do not mix live and replay databases")
    def batch(self, rows):
        counts = Counter()
        with sqlite3.connect(self.path) as con:
            con.execute("BEGIN IMMEDIATE")
            high = con.execute("SELECT MAX(event_date) FROM messages WHERE outcome!='invalid'").fetchone()[0]
            for row in sorted(rows, key=lambda x: (x["topic"],x["partition"],x["offset"])):
                key = (self.stream_id,row["topic"],row["partition"],row["offset"])
                if row["topic"] != TOPICS[self.mode] or row["partition"] != 0:
                    raise ValueError("expected single-partition mode-specific topic")
                if con.execute("SELECT 1 FROM messages WHERE stream_id=? AND topic=? AND partition_id=? AND offset_id=?", key).fetchone():
                    counts["offset_retry"] += 1
                    continue
                stamp = datetime.now(timezone.utc)
                ts = row.get("timestamp")
                latency = (stamp - ts.replace(tzinfo=timezone.utc)).total_seconds()*1000 if ts else None
                event_id = event_date = reason = None
                late = 0
                try:
                    r = validate(row["value"],self.mode)
                except (ValueError,TypeError,KeyError) as exc:
                    outcome, reason = "invalid", str(exc)[:160]
                else:
                    event_id, event_date = r["event_id"],r["event_date"]
                    late = int(high is not None and event_date < high)
                    high = max(high or event_date,event_date)
                    payload = json.dumps(r,sort_keys=True,ensure_ascii=False)
                    prior = con.execute("SELECT payload FROM events WHERE event_id=?", (event_id,)).fetchone()
                    if prior:
                        outcome = "duplicate" if prior[0] == payload else "conflict"
                    else:
                        p = self.classifier.predict_proba([r["title"]])[0]
                        i = int(p.argmax())
                        con.execute("INSERT INTO events VALUES(?,?,?,?,?,?)",(event_id,event_date,payload,str(self.classifier.classes_[i]),float(p[i]),self.model_id))
                        outcome = "inserted"
                con.execute("INSERT INTO messages VALUES(?,?,?,?,?,?,?,?,?,?,?)",(*key,event_id,event_date,outcome,late,stamp.isoformat(),latency,reason))
                counts[outcome] += 1
                counts["late"] += late
        LOG.info("committed %s",dict(counts))
        return dict(counts)
    def snapshot(self):
        with sqlite3.connect(self.path) as con:
            counts = dict(con.execute("SELECT outcome,COUNT(*) FROM messages GROUP BY outcome"))
            events = [dict(json.loads(r[0]),prediction=r[1],confidence=r[2],model_id=r[3]) for r in con.execute(
                "SELECT payload,prediction,confidence,model_id FROM events ORDER BY event_date DESC,event_id DESC LIMIT 100")]
            n = con.execute("SELECT COUNT(*) FROM events").fetchone()[0]
            late, last = con.execute("SELECT COALESCE(SUM(late),0),MAX(processed_at) FROM messages").fetchone()
            predictions = dict(con.execute("SELECT prediction,COUNT(*) FROM events GROUP BY prediction"))
            latencies = [r[0] for r in con.execute("SELECT latency_ms FROM messages WHERE stream_id=? AND latency_ms IS NOT NULL AND outcome!='invalid' ORDER BY latency_ms",(self.stream_id,))]
            arrivals = [dict(zip(("offset","id","event_date","outcome","late","latency_ms"),r)) for r in con.execute(
                "SELECT offset_id,event_id,event_date,outcome,late,latency_ms FROM messages WHERE stream_id=? ORDER BY offset_id LIMIT 200",(self.stream_id,))]
        return {"schema":1,"mode":self.mode,"stream_id":self.stream_id,"exported_at":now(),"last_processed_at":last,
                "processed":sum(counts.values()),"unique":n,"duplicates":counts.get("duplicate",0),"conflicts":counts.get("conflict",0),
                "invalid":counts.get("invalid",0),"late":late,"classifications":predictions,"events":events,"arrivals":arrivals,
                "latency_current_stream":{"n":len(latencies),"min_ms":min(latencies,default=None),"median_ms":latencies[len(latencies)//2] if latencies else None,"max_ms":max(latencies,default=None)}}
def broker(bootstrap, mode):
    from kafka.admin import KafkaAdminClient, NewTopic
    from kafka.errors import TopicAlreadyExistsError
    import time
    for _ in range(40):
        try:
            admin = KafkaAdminClient(bootstrap_servers=bootstrap, request_timeout_ms=5000)
            break
        except Exception:
            time.sleep(2)
    else:
        raise RuntimeError("Kafka unavailable")
    try:
        try:
            admin.create_topics([NewTopic(TOPICS[mode],num_partitions=1,replication_factor=1)])
        except TopicAlreadyExistsError:
            pass
        metadata = admin.describe_topics([TOPICS[mode]])[0]
        if len(metadata["partitions"]) != 1:
            raise ValueError("topic must have a single partition")
    finally:
        admin.close()
    from kafka import KafkaProducer
    return KafkaProducer(bootstrap_servers=bootstrap,acks="all",retries=5,max_in_flight_requests_per_connection=1,
                         value_serializer=lambda v: json.dumps(v,ensure_ascii=False).encode(),key_serializer=lambda k:k.encode())
def send(p,mode,r):
    return p.send(TOPICS[mode],key=r.get("event_id","invalid"),value=r,partition=0).get(timeout=30)
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=TOPICS)
    parser.add_argument("--bootstrap",default="localhost:9092")
    parser.add_argument("--db",required=True)
    parser.add_argument("--checkpoint",required=True)
    parser.add_argument("--output",required=True)
    parser.add_argument("--stream-id",required=True,help="stable broker epoch; change only for fresh broker")
    parser.add_argument("--once",action="store_true")
    a=parser.parse_args()
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s")
    p=broker(a.bootstrap,a.mode);p.close()
    classifier, mid=model()
    sink=Sink(a.db,a.mode,a.stream_id,classifier,mid)
    from pyspark.sql import SparkSession
    spark=SparkSession.builder.appName("PSLPolicyEvents").master("local[2]").config("spark.sql.session.timeZone","UTC").config("spark.jars.packages","org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    raw=(spark.readStream.format("kafka").option("kafka.bootstrap.servers",a.bootstrap).option("subscribe",TOPICS[a.mode])
         .option("startingOffsets","earliest").option("maxOffsetsPerTrigger",500).load()
         .selectExpr("topic","partition","offset","timestamp","CAST(value AS STRING) AS value"))
    def batch(df,batch_id):
        LOG.info("Spark microbatch %s",batch_id)
        sink.batch([r.asDict() for r in df.collect()])
        atomic_json(a.output,sink.snapshot())
    writer=raw.writeStream.foreachBatch(batch).option("checkpointLocation",a.checkpoint)
    q=(writer.trigger(availableNow=True) if a.once else writer.trigger(processingTime="5 seconds")).start()
    try:
        q.awaitTermination()
    except KeyboardInterrupt:
        LOG.info("Stopping on interrupt")
    finally:
        q.stop()
        atomic_json(a.output,sink.snapshot())
        spark.stop()
if __name__=="__main__":
    main()
