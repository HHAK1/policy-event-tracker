# Verified streaming integration — 16 December 2026

Successful GitHub Actions run: https://github.com/HHAK1/policy-event-tracker/actions/runs/49723295215
Code commit: 90bb6634ad59b6a345fc0a195708a8a9373ca48b
Evidence artifact: https://github.com/HHAK1/policy-event-tracker/actions/runs/49723295215/artifacts/16963459918

The integration experiment ran Apache Kafka 3.9.0, Spark 3.5.3, Java 17 and SQLite. The producer sent five valid messages and one invalid record through Kafka offsets 0–5. Spark processed both queries through the final offset. Four unique records remained in SQLite, ordered January 9, March 13, March 26 and April 17, 2025. April arrived first and was repeated. The invalid date was excluded. Three fixed 30-day windows contained 1, 2 and 1 events respectively. The experiment passed all assertions.

The test covers the original four-event replay; it does not establish production throughput, continuous hosting, fault tolerance under broker failures or live ML-in-streaming integration. Complete-mode windows retain unbounded state. The website is a separate static deployment. The classifier currently runs separately from Kafka/Spark. Verify the course rubric before claiming all requirements are fulfilled.

To reproduce, use a fresh isolated broker and output directory, install requirements.txt, run docker compose up -d, then python integration_check.py. Inspect integration-output/report.json and spark.log. Shut down the isolated broker after testing. Do not remove existing shared Kafka volumes or checkpoints.
