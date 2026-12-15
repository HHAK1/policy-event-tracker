# Policy Event Tracker — first demo

Start with `python demo.py` in the project directory. This uses only Python and SQLite, not actual streaming.

## Real streaming prototype
Prerequisites: Docker Compose, Python 3.10/3.11, Java 17, internet access for dependency downloads. Run from the project directory in an activated virtual environment.

```sh
pip install -r requirements.txt
docker compose up -d
```

Once Kafka is ready, run in terminal 1:

```sh
spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3 stream.py
```

In terminal 2 (same directory and environment):

```sh
python producer.py
python storage.py
```

Run storage.py again once Spark finishes processing. Expect four distinct events in chronological order. Replaying producer.py should leave four rows. Stop Spark with Ctrl+C, Kafka with docker compose down. Do not delete Kafka data while reusing Spark checkpoints. For a fresh experiment, stop services and remove the checkpoints and database together; use docker compose down -v only if you intend to delete Kafka's data.

## Analytics and dashboard

Run python demo.py then python analytics.py for local event-date statistics. The adoption-to-effect metric assumes a single policy case.

```sh
pip install -r requirements-ui.txt
python classifier.py
python -m unittest discover -s tests -v
streamlit run dashboard.py
```

Select demo.db for local replay or policy_events.db for Kafka/Spark. The dashboard refreshes its database view every three seconds.

## Expanded pilot

Run python demo.py --expanded for 13 messages and 12 distinct events in expanded.db. Run python analytics.py expanded.db for statistics. Select expanded.db in the dashboard. For Kafka/Spark, use python producer.py --expanded with the same streaming command above. The original four-event demo remains the default.

## Limitations

Historical replay only, manually assigned categories and source URLs requiring final verification. April 17 refers to a domestic law entering into force, not EU membership. The local tests verify SQLite deduplication and ordering, analytics and synthetic classifier behavior, not Kafka or Spark. Spark collects each small batch on the driver; this is not a production-scale design. Monthly counts are calculated from stored events, not native Spark windows. The dashboard has not been runtime-tested. The classifier uses 24 synthetic training and 8 synthetic test examples, supporting only the original four categories; predictions are not verified legal status. The 12 events are a purposive pilot, not a representative dataset. The adoption-to-effect metric pertains to one law; add case IDs before applying it to multiple laws. For a fresh demo use a fresh database; older databases retain their original source text for existing IDs.
