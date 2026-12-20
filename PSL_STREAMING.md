# Policy Event Tracker — PSL Data Lakes & Streaming

Université PSL · Master AI & Society · Group 6
Harutyun Hakobyan and Dileep Kumar Malhi · Professor Nour Ben Ali

[Academic report (PDF)](report.pdf) · [Streaming dashboard](https://hhak1.github.io/policy-event-tracker/streaming.html) · [GitHub Actions](https://github.com/HHAK1/policy-event-tracker/actions/workflows/psl-streaming.yml)

This directory isolates the course deliverable from the larger Armenia Policy Watch research platform. The existing observatory, strategic autonomy, trade, graph and political economy analyses remain intact. The original replay and Spark window experiments are retained in [STREAMING_RESULTS.md](STREAMING_RESULTS.md) and [ML_STREAMING_RESULTS.md](ML_STREAMING_RESULTS.md).

## Objective and provenance

The four-event case demonstrates why a statement, cabinet position, legislative adoption and legal entry into force should not be collapsed into a single measure of policy change. Armenia did not join the EU when the domestic law launching the process became effective.

| Event time | Interpretation | Source |
|---|---|---|
| 2025-01-09 | Cabinet positive opinion on draft | [Government decision N 24-L](https://arlis.am/hy/acts/201889), [PM office](https://www.primeminister.am/en/press-release/item/2025/01/09/Nikol-Pashinyan-meeting-09-01/) |
| 2025-03-13 | PM interview / statement | [Official transcript](https://www.primeminister.am/en/interviews-and-press-conferences/item/2025/03/13/Nikol-Pashinyan-Interview/) |
| 2025-03-26 | Adoption | [ARLIS law HO-70-N](https://www.arlis.am/hy/acts/205203) |
| 2025-04-17 | Entry into force | [ARLIS act metadata](https://www.arlis.am/hy/acts/205203/print/act_changes) |

The original four records are retained verbatim in `data/events.json`, including the original supplementary Armenpress link for January. The primary-source links above independently establish provenance.

## Architecture

```mermaid
flowchart LR
  A[Curated historical replay] --> B[Python Kafka producer]
  P[Official PM listings] --> C[Periodic source poller]
  C --> B
  B --> K[Kafka single-partition topic]
  K --> S[Spark Structured Streaming]
  S --> V[Validate & compare event time]
  V --> M[TF-IDF + logistic regression]
  M --> D[(SQLite transaction)]
  D --> J[Atomic JSON snapshot]
  J --> H[Local dashboard or GitHub Pages]
  S --> Q[(Spark checkpoint)]
```

- **Replay:** deterministic five records/four unique events; send April first, then March 13, March 26, January 9, then April again. The integration experiment adds one deliberately invalid record and a separate restart test.
- **Live:** official English PM listings are polled every 600 seconds by default. Published links and visible titles are the content; URL dates are provisional. No full-text scraping or legal-status inference. A first poll backfills current listings; subsequent polls detect newly seen URLs, not necessarily newly published events. Robots restrictions are respected; source failures are not represented as a successful poll.
- **Hosted:** GitHub Actions at 03:35 UTC (schedule best-effort) runs ephemeral Kafka and Spark, preserves SQLite state via a successful workflow artifact, and publishes observed JSON snapshots through the existing Pages workflow. The live website is static; it never runs Kafka or Spark. For always-on local streaming keep the two processes running.

## Prerequisites and repository structure

Python 3.11, Java 17, Docker Engine with Compose v2, Internet access to Maven Central and the official source for live mode. Tested CI dependencies: Kafka 3.9.0, PySpark 3.5.3, kafka-python 2.2.15, scikit-learn 1.5.2. `psl/pipeline.py` configures the Spark Kafka connector matching Spark 3.5.3, uses a 500-offset microbatch cap, a five-second trigger and available-now for bounded tests.

| Path | Purpose |
|---|---|
| `psl/replay.py` | Kafka producer, four historical records, deliberate duplicate |
| `psl/poll.py` | Continuous source discovery and persistent acknowledged-URL ledger |
| `psl/pipeline.py` | Spark ingestion, validation, classifier, SQLite, JSON |
| `psl/experiment.py` | Automated end-to-end replay, recovery, optional live polling |
| `data/events.json`, `data/publication_labels.json` | Curated replay and 28 labelled headlines |
| `collect.py`, `publication_model.py`, `stream_publications.py` | Existing allowlisted discovery and classifier |
| `tests/test_psl_streaming.py` | Sink, offset recovery, polling and model tests |
| `site/streaming.*` | Dedicated refreshable front end |
| `.github/workflows/psl-streaming.yml` | Integration and daily refresh |
| `psl-report/` | Editable report and recorded evidence |

## Quick start (fresh controlled demo)

From the repository root with a **fresh** Kafka broker and empty replay runtime directory (do not delete a valuable existing volume):

```sh
python -m venv .venv
source .venv/bin/activate                  # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-psl.txt
docker compose up -d
python -m psl.experiment --root runtime --epoch local-broker-1
cp site/streaming.{html,css,js} runtime/dashboard/
python -m http.server 8000 --directory runtime/dashboard
```

Open http://localhost:8000/streaming.html. The first experiment asserts six consumed records (five valid + one invalid), four persisted unique records, one duplicate, three strictly late records, one invalid. The restart adds one valid duplicate and reuses the Spark checkpoint: seven consumed and four unique, two duplicates. Counts exclude physical offset retries that have already committed. The initial result and restart result have different JSON files. An existing replay topic will invalidate this exact fixture; use a fresh isolated broker/volume for a second controlled run. The dashboard can be viewed without downloading the broader platform.

To include actual official source polling in the bounded run, use `python -m psl.experiment --root runtime --epoch local-broker-1 --live` **instead** of the first command. Two polls may find no new documents; check the recorded source statuses and ACK counts, not a fictional live feed.

## Continuous mode (three terminals, same repo and venv)

Terminal A — consumer:

```sh
mkdir -p runtime/dashboard/data
cp site/streaming.{html,css,js} runtime/dashboard/
python -m psl.pipeline live --db runtime/live.sqlite --checkpoint runtime/live-checkpoint --output runtime/dashboard/data/live.json --stream-id local-broker-1
```

Terminal B — producer:

```sh
python -m psl.poll --db runtime/sent.sqlite --output runtime/dashboard/data/poll-second.json --interval 600
```

Terminal C — dashboard:

```sh
python -m http.server 8000 --directory runtime/dashboard
```

`--bootstrap localhost:9092` is default for both clients; change it together if needed. The producer waits for Kafka and explicitly creates a one-partition, replication-factor-one topic. Ctrl+C stops the processes. Poller supports SIGINT/SIGTERM. Keep the two SQLite files, broker data and checkpoint across ordinary restarts; preserve the same stream ID. If the broker is replaced, use a new epoch ID and new checkpoint; never reuse an old checkpoint on a new broker. The scheduled job follows that rule and restores only successfully uploaded SQLite state. Artifact retention is 90 days; a longer outage or expired artifact causes a fresh backfill.

Inspect Kafka and SQLite:

```sh
docker compose exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic psl-policy-replay
docker compose exec kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic psl-policy-replay --from-beginning --max-messages 6
python -c "import sqlite3; c=sqlite3.connect('runtime/replay.sqlite'); print(c.execute('SELECT outcome, count(*) FROM messages GROUP BY outcome').fetchall()); print(c.execute('SELECT event_id,event_date,prediction FROM events ORDER BY event_date').fetchall())"
python -m unittest discover -s tests -p test_psl_streaming.py -v
docker compose stop
```

Stop the HTTP server and producer/consumer first. `docker compose down -v` destroys the broker volume; only do so for a disposable controlled run, not ongoing ingestion.

## Event schema and semantics

JSON fields: stable `event_id`, ISO date `event_date`, `kind` (replay/live), `title`, HTTPS `source`, `date_basis`; curated replay additionally has `category`. Live identities are SHA-256 of canonical official URL, prefixed with `pub-`. Kafka supplies partition, offset and broker/message timestamp; processing timestamp is recorded at SQLite handling. One publication can describe multiple events, and multiple publications can refer to the same event; URL identity is not event co-reference. No invented event times within a day.

For each topic, a valid record is late when its event date is strictly earlier than the highest previously observed valid date, evaluated in offset order. Late records are retained; no watermark drops historical backfills. The original optional native Spark 30-day window experiment remains separate (`stream.py --windows`). Unbounded state is avoided in Spark by using the durable SQLite event/date index; database growth and maintenance are explicit tradeoffs.

The sink atomically inserts event and message identities in one transaction. `(broker epoch, topic, partition, offset)` is a transport identity; `event_id` is logical identity. Same ID / differing payload is a conflict, not a silent overwrite. Invalid records have bounded reason and are not published as events. The Spark foreachBatch callback can retry; already committed offsets are ignored, and atomic JSON replacement can be repeated after a failure. The producer records a URL as sent only after broker acknowledgement; a crash between ACK and ledger commit can cause resending. This is **at-least-once processing with idempotent application writes**, not end-to-end exactly-once. A single broker is not highly available.

## Model and evaluation

The existing TF-IDF word unigram/bigram + balanced logistic regression model is applied to titles inside Spark's microbatch callback, including novel publications. The curated category and predicted genre are separate. GroupKFold splits 28 labelled observations by related-document group; first valid held-out fold has 21 training / 7 evaluation examples, and no overlapping groups. The most-frequent training class is the baseline. The report includes precision/recall/F1 and confusion matrix from the actual run. Small, imbalanced evaluation cannot establish generalisation; probabilities are uncalibrated. No causal inference or personal accountability scores.

## Troubleshooting

- Kafka connection refused: `docker compose logs kafka`, confirm 9092, wait for broker.
- Missing Kafka data source: confirm Maven access and Java 17; connector version is set by the pipeline.
- No live data: inspect `poll-second.json`; unavailable, empty/unparsed, zero ACK and repeated URLs are distinct states. A first poll is backfill. Do not invent a record.
- Checkpoint mismatch: keep stable broker epoch for normal restart. Fresh broker requires fresh checkpoint plus new epoch.
- SQLite lock: one sink process per mode/database; do not run two consumers on one DB.
- Dashboard missing: start HTTP server in `runtime/dashboard`, not a file:// URL; for Pages check Actions artifacts.
- CI snapshots are published after successful pipeline workflow and subsequent Pages build. Daily scheduling is best effort; check timestamps.

## Assignment and submission

Registered Group 6 confirmed in project registration sheet. Moodle guest access confirms course and teacher, but the official assignment attachment requires authenticated access. Prior notes indicate Kafka replay, Spark Structured Streaming, streaming ML, auto-updating dashboard, shared GitHub repository, README and PDF, individual contribution branches and deadline 10 January 2027 at 23:59; **verify the attachment and precise submission mechanism before submitting**. Group members must verify their own contributions and university AI-assistance rules. No submission is claimed. This repository does not fabricate authorship or teammate commits.

### Frozen verification evidence (20 December 2026)

- [Integration run 50615322373](https://github.com/HHAK1/policy-event-tracker/actions/runs/50615322373): success; initial replay 6 consumed / 4 unique / 1 duplicate / 3 late / 1 invalid; restart 7 / 4 / 2 / 3 / 1.
- Real official-source ingestion: 18 links acknowledged, 18 unique stored, second poll 18 already sent and zero repeat acknowledgements, no errors. Latest observed publication URL date was 18 December 2026; this was a backfill, not proof of new publication during the test.
- [Machine-readable evidence](psl-report/evidence/ci-experiment.json), [selected CI log](psl-report/evidence/ci-log-excerpt.txt), [independent ML evaluation](psl-report/evidence/local-model.json).
- [Python regression run](https://github.com/HHAK1/policy-event-tracker/actions/runs/50615322358), [website preview](https://github.com/HHAK1/policy-event-tracker/actions/runs/50615322370), [Pages deployment](https://github.com/HHAK1/policy-event-tracker/actions/runs/50615322362): success. The deployed dashboard snapshot and both existing Autonomy and Political Economy sections were inspected in the browser.
