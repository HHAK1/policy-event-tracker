# Policy Event Tracker

A PSL M2 Data Streaming project about a practical question: when does a political announcement become a legal change? The first case follows Armenia’s 2025 law launching its EU accession process. The law’s entry into force is a domestic legal milestone. EU membership is a separate outcome.

## First experiment

Replay four historical events into the Kafka topic `policy-events`: a cabinet position on a draft, an interview, parliamentary adoption and entry into force. Deliver one event late and another twice. Five messages should produce four unique milestones in event-date order.

## Planned implementation

- A Python producer replays dated records with stable event IDs and source references.
- Spark Structured Streaming validates records and aggregates counts by event time. SQLite stores the timeline by event ID so replaying a message keeps one copy of each milestone.
- A text classifier predicts event categories. Evaluate it on separately labelled examples beyond the four demo records. Display predictions separately from source-verified legal status.
- A Streamlit dashboard updates the timeline, counts and predictions as new records arrive.

This repository currently contains the project outline. Setup instructions, evaluation results and the final report will accompany the implementation.
