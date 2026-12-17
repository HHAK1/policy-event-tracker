# Controlled bilingual NLP diagnostic (V10)

The benchmark contains 192 distinct language-specific rows: 12 fictional policy scenarios, two tasks, four labels per task, two language versions per label. These are researcher-authored hypothetical examples, not real quotations, not independently annotated or representative political speech. Eight scenarios train the classifiers; four wholly held-out scenarios test them. Both language versions, both tasks, and every contrast in the same scenario belong to the same split. This guards against direct translation and topic leakage, but does not prevent shared stylistic cues across authored scenarios. The labels are constructed, not independently adjudicated.

Tasks:
- Speech act: factual assertion (not necessarily true), commitment, forecast, opinion or value judgment. The sentence is the input.
- Stance: support, oppose, conditional support, no expressed stance, **toward an explicit policy proposal**. The target and sentence are input. These labels do not measure personal ideology or emotional sentiment.

Training regimes: bilingual (64 rows per task), English-only (32 rows per task). Test set: 16 English + 16 Armenian examples per task. The held-out scenarios concern water billing, solar panels, agricultural irrigation and school-zone speed limits. No tuning on this fixed holdout. Balanced classes make the single-class majority accuracy 25% with macro-F1 0.10. Report all four class precision/recall/F1 and confusion counts; a difference of a single correct prediction changes accuracy by 6.25 percentage points. No confidence intervals are claimed from four groups.

Models: fixed majority baseline; word and character TF-IDF logistic regression (C=1, no test vocabulary fitting); multilingual E5-small frozen embeddings with the same logistic-regression head. E5 is pinned to revision 614241f622f53c4eeff9890bdc4f31cfecc418b3. The embedding uses a passage prefix, normalized embeddings and no encoder fine-tuning. The baseline uses neither external training examples nor this benchmark's test labels during fitting. E5 has external pretraining, so this is not a controlled comparison of pretraining data. English-only refers to classifier supervision, not model pretraining.

Reproduce:
```bash
pip install numpy==2.3.5 scikit-learn==1.8.0
python controlled_nlp.py --output nlp-results.json
# Optional neural embedding experiment, see .github/workflows/controlled-nlp.yml
python controlled_nlp.py --embeddings --output nlp-results.json
python -m unittest discover -s tests -p test_controlled_nlp.py -v
```

The checked-in results snapshot must pass dependency-free verification against the dataset hash, exact predictions, sample counts and independently recomputed confusion matrices and metrics during site build. The experiment workflow uploads the neural results for verification before publication. Neither this diagnostic nor the evidence register supplies real political ground truth. Future work: obtain independent speech-act and target-stance coding on original texts; design out-of-distribution temporal tests; benchmark source retrieval and qualified temporal evidence relations; calibrate abstention and do independent adjudication. Avoid individual honesty scores and do not infer deceptive intent.


## Executed experiment

The completed neural experiment is [GitHub Actions run 50179758196](https://github.com/HHAK1/policy-event-tracker/actions/runs/50179758196), artifact 17172464862. The checked-in snapshot was retrieved from that artifact and revalidated locally. It contains 32 metric rows and 512 held-out predictions across model, training regime, task and language combinations. Each metric row is calculated from 16 examples, not 512 independent examples.

With English-only classifier training, Armenian speech-act accuracy was 11/16 (68.75%, macro-F1 0.5889) for E5 and 4/16 (25%, macro-F1 0.10) for lexical baselines. Armenian stance accuracy was 9/16 (56.25%, macro-F1 0.4833) versus 4/16 (25%). On bilingual training the word TF-IDF baseline outperformed E5 for Armenian speech acts (macro-F1 0.8071 vs 0.7111), while E5 was better on the other three task/language macro-F1 comparisons against word TF-IDF. These are exploratory controlled diagnostic results, not statistically established superiority, calibrated confidence or political-speech accuracy.
