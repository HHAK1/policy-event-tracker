# Policy Event Tracker V3

PSL M2 Data Streaming prototype. Distinguishes political statements from legal milestones using a historical replay of Armenia's 2025 domestic EU accession law process. This does not imply EU membership.

Start with `python demo.py` and `python analytics.py`. See [QUICKSTART.md](QUICKSTART.md) for Kafka, Spark, classifier, dashboard, and tests.

Current version: persistent event-ID deduplication, chronological timeline, event-date analytics, experimental TF-IDF/logistic regression classifier and auto-refreshing Streamlit dashboard. Real streaming integration and real-world classifier evaluation remain unverified.

## V3 source-linked pilot

12 selected events spanning 2024–2025 across EU, Russia and CSTO. Run `python demo.py --expanded` for the local replay, or `python producer.py --expanded` with Kafka and Spark running. Source links are provisional pending final verification. The classifier currently supports only the original four categories.
