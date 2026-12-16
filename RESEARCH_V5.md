# Research pilot V5

44 curated, source-linked event records (22 additions), October 2022–December 2026. Includes additional CSTO statements, Russian bilateral contacts, EU mission decisions and the Armenia–Azerbaijan peace process. The additions were identified from official publication search results; the earlier 22 records still require a systematic independent link/date audit. The event and publication dates can differ. The Washington declaration and initialled peace treaty are distinct from ratification; the combined record summarizes the related August 8 milestones and must not be interpreted as treaty entry into force. Interviews may use publication date as a proxy. Calls use the existing meeting category with stage=call. Counts are selected observations, not an unbiased measure of geopolitical alignment.

Run `python research.py` for 45 messages and 44 distinct events in a fresh database. Metadata is now preserved by SQLite and Spark. Existing databases migrate in place and fill missing metadata for existing IDs; existing non-null values are not overwritten. Use a fresh database when comparing dataset versions.

For native Spark streaming windows, after starting Kafka, run:
```sh
spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3 stream.py --windows --db research_stream.db --checkpoint checkpoints/research_v5
```
Then in a second terminal run `python research.py --kafka`. The two independent streaming queries write events and fixed 30-day UTC event-time windows. Windows are anchored to the Unix epoch, not calendar months. Complete-mode collect_set counts distinct IDs per case/window, with no watermark so old events are retained. The approach has unbounded state and assumes stable case/date per ID; do not mix the legacy and enriched replays in the same topic for case-window evaluation. Separate queries may temporarily disagree, and the window snapshot can lag ingestion. Use fresh Kafka data and matching fresh checkpoints and databases for isolated experiments. The complete integration is not yet verified.

Live collector access could not be tested from the development environment. The 100–500-publication target remains open; 44 events are not 44 unique publications. No real-text classifier evaluation has been claimed.
