"""Real publication classification in Spark microbatches; predictions are not legal findings."""
import argparse,hashlib,json,sqlite3
from pathlib import Path
from publication_model import load_labels
MODEL_VERSION='tfidf-logreg-group-pilot-v1'

def split(rows):
    from sklearn.model_selection import GroupKFold
    y=[r['label'] for r in rows];groups=[r['group'] for r in rows]
    for train,test in GroupKFold(4).split(rows,y,groups):
        a,b=[rows[i] for i in train],[rows[i] for i in test]
        if set(r['label'] for r in a)==set(y):
            assert not {r['group'] for r in a}&{r['group'] for r in b}
            return a,b
    raise ValueError('No valid group split')

def train_model(rows):
    from sklearn.pipeline import make_pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    return make_pipeline(TfidfVectorizer(ngram_range=(1,2)),LogisticRegression(max_iter=1000,class_weight='balanced',random_state=42)).fit([r['headline'] for r in rows],[r['label'] for r in rows])

def persist(db,rows,model,model_id):
    if not rows:return
    probabilities=model.predict_proba([r['headline'] for r in rows])
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE IF NOT EXISTS predictions (publication_id TEXT, model_id TEXT, headline TEXT, source TEXT, predicted_type TEXT, max_probability REAL, PRIMARY KEY(publication_id,model_id))')
        values=[]
        for r,p in zip(rows,probabilities):
            idx=int(p.argmax())
            values.append((r['id'],model_id,r['headline'],r['source'],str(model.classes_[idx]),float(p[idx])))
        con.executemany('INSERT OR IGNORE INTO predictions VALUES (?,?,?,?,?,?)',values)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--db',required=True);p.add_argument('--checkpoint',required=True)
    a=p.parse_args()
    from pyspark.sql import SparkSession,functions as F,types as T
    train,test=split(load_labels())
    model=train_model(train)
    model_id=MODEL_VERSION+'-'+hashlib.sha256(json.dumps(train,sort_keys=True).encode()).hexdigest()[:12]
    spark=SparkSession.builder.appName('PublicationML').master('local[2]').getOrCreate()
    spark.sparkContext.setLogLevel('WARN')
    schema=T.StructType([T.StructField(k,T.StringType()) for k in ('id','headline','source','language')])
    raw=spark.readStream.format('kafka').option('kafka.bootstrap.servers','localhost:9092').option('subscribe','publication-ml').option('startingOffsets','earliest').load()
    rows=raw.select(F.from_json(F.col('value').cast('string'),schema).alias('r')).select('r.*')
    rows=rows.filter((F.col('language')=='en')&F.col('source').startswith('https://')&F.col('id').isNotNull()&(F.length(F.trim('id'))>0)&F.col('headline').isNotNull()&(F.length(F.trim('headline'))>0))
    def batch(df,batch_id):
        persist(a.db,[r.asDict() for r in df.collect()],model,model_id)
    q=rows.writeStream.foreachBatch(batch).option('checkpointLocation',a.checkpoint).start()
    try:q.awaitTermination()
    finally:q.stop();spark.stop()
if __name__=='__main__':main()
