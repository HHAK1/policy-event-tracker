"""Read and validate a continuous Kafka stream with Spark."""
from storage import save_events

def main():
    from pyspark.sql import SparkSession, functions as F, types as T
    spark = SparkSession.builder.appName('PolicyEventTracker').master('local[2]').getOrCreate()
    spark.sparkContext.setLogLevel('WARN')
    fields = ('event_id', 'event_date', 'category', 'title', 'source')
    schema = T.StructType([T.StructField(name, T.StringType()) for name in fields])
    messages = (spark.readStream.format('kafka').option('kafka.bootstrap.servers', 'localhost:9092').option('subscribe', 'policy-events').option('startingOffsets', 'earliest').load())
    valid = messages.select(F.from_json(F.col('value').cast('string'), schema).alias('event')).select('event.*')
    for name in fields:
        valid = valid.filter(F.col(name).isNotNull() & (F.length(F.trim(F.col(name))) > 0))
    valid = valid.filter(F.to_date('event_date', 'yyyy-MM-dd').isNotNull() & F.col('category').isin('government_position', 'statement', 'adoption', 'entry_into_force', 'meeting', 'formal_action', 'policy_agreement'))
    def write_batch(batch, batch_id):
        rows = [r.asDict() for r in batch.collect()]
        save_events(rows)
        print(f'Batch {batch_id}: {len(rows)} valid messages', flush=True)
    query = valid.writeStream.foreachBatch(write_batch).option('checkpointLocation', 'checkpoints/policy-events').start()
    try:
        query.awaitTermination()
    finally:
        spark.stop()

if __name__ == '__main__':
    main()
