"""Kafka ingestion with enriched SQLite storage and optional native Spark event-time windows."""
import argparse
from storage import save_events, save_windows, REQUIRED, FIELDS

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--windows', action='store_true', help='Enable exact distinct counts in 30-day UTC windows')
    parser.add_argument('--db', default='policy_events.db')
    parser.add_argument('--checkpoint', default='checkpoints/v5')
    parser.add_argument('--window-db', default='policy_windows.db')
    args = parser.parse_args()
    from pyspark.sql import SparkSession, functions as F, types as T
    spark = SparkSession.builder.appName('PolicyEventTracker').master('local[2]').config('spark.sql.session.timeZone','UTC').config('spark.sql.ansi.enabled','false').getOrCreate()
    spark.sparkContext.setLogLevel('WARN')
    schema = T.StructType([T.StructField(name, T.StringType()) for name in FIELDS])
    messages = (spark.readStream.format('kafka').option('kafka.bootstrap.servers', 'localhost:9092').option('subscribe', 'policy-events').option('startingOffsets', 'earliest').load())
    valid = messages.select(F.from_json(F.col('value').cast('string'), schema).alias('event')).select('event.*')
    for name in REQUIRED:
        valid = valid.filter(F.col(name).isNotNull() & (F.length(F.trim(F.col(name))) > 0))
    valid = valid.withColumn('event_time', F.to_timestamp('event_date','yyyy-MM-dd')).filter(F.col('event_time').isNotNull() & F.col('category').isin('government_position','statement','adoption','entry_into_force','meeting','formal_action','policy_agreement'))
    def write_batch(batch, batch_id):
        rows = [r.asDict() for r in batch.select(*FIELDS).collect()]
        save_events(rows,args.db)
        print(f'Batch {batch_id}: {len(rows)} valid messages',flush=True)
    query = valid.writeStream.foreachBatch(write_batch).option('checkpointLocation',args.checkpoint+'/events').start()
    try:
        if args.windows:
            # No watermark: old historical replay and late messages must remain eligible.
            # collect_set deduplicates IDs within each fixed window and case.
            # Complete mode keeps unbounded state; intended only for the finite demo.
            windowed = (valid.groupBy(F.window('event_time','30 days'), F.coalesce('case_id',F.lit('unassigned')).alias('case_id'))
                         .agg(F.size(F.collect_set('event_id')).alias('unique_events'))
                         .select(F.col('window.start').cast('string').alias('window_start'),F.col('window.end').cast('string').alias('window_end'),'case_id','unique_events'))
            def write_windows(batch,batch_id):
                save_windows([r.asDict() for r in batch.collect()],args.window_db)
            windowed.writeStream.outputMode('complete').foreachBatch(write_windows).option('checkpointLocation',args.checkpoint+'/windows').start()
        spark.streams.awaitAnyTermination()
    finally:
        for active in spark.streams.active:
            active.stop()
        spark.stop()

if __name__ == '__main__':
    main()
