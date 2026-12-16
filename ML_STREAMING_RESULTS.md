# Verified ML streaming experiment — 16 December 2026

Run: https://github.com/HHAK1/policy-event-tracker/actions/runs/49771507485
Commit: d8f86b025b474334d35eb99e8b6aa9cedb3cdefb
Artifact: https://github.com/HHAK1/policy-event-tracker/actions/runs/49771507485/artifacts/16985966051

TF-IDF and logistic regression trained on 21 labelled English headlines; seven group-held-out records (CSTO, Germany, Russia) were replayed via Kafka into Spark microbatches. Nine messages included one repeat and one invalid record. Seven unique predictions persisted. Five were correct (accuracy 0.7143, macro F1 0.60); contact recall was zero (one contact example). Confusion matrix in order agreement, contact, statement: [[1,0,0],[0,0,1],[0,1,4]].

The engineering test passed. The sample is very small, single-annotator, and not representative. Maximum predicted probability is uncalibrated. The model predicts publication genre/category, not political stance, legal status or truthfulness. The result does not imply reliable performance on a broader corpus. Training occurs before Spark starts; inference occurs in foreachBatch on the driver, suitable only for this small pilot.
