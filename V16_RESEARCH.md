# V16 · Fiscal evidence and context falsification

## Research questions and scope
1. Does a statement-conditioned model use the source context, or merely recognize polarity cues in a proposition?
2. Can a political forecast be audited without choosing a favorable accounting baseline after the fact?
3. Can documentary observations be replayed idempotently and queried against a historical report-approval cutoff?

This is a selected, development-stage research release, not a population survey, representative dataset, calibrated system, causal performance evaluation or honesty score. No independent reviewer has supplied gold labels. The 2024+ holdout reserve remains unused. Source retrieval is verified by context hash; the labels and mismatch controls are AI-assisted constructions.

## Experiment
Starting from the 19 V15 matched contrasts, cross each original affirmative/negative proposition with the matched passage and a topic-mismatched passage. The mismatched source is a one-to-one permutation of the 19 source anchors, excluding the same family and target. Original and control sources appear equally often. The 76 examples contain 19 provisional support, 19 oppose and 38 insufficient-context targets. Insufficient context is not political neutrality. Each four-way block requires all four predictions to be correct. An input-only deterministic shortcut cannot pass a block. This is a falsification test rather than a naturalistic benchmark.

Training split is performed by document family, speaker or target of the original anchor. Purge training blocks sharing **either** original or control source family/hash with the test block(s), also exclude held-out speaker/target from either training premise. Across 17 document, 4 speaker and 15 target folds, all 19 blocks are tested once under each regime. The smallest training fold has 13, 6, 9 blocks respectively. This controls exact source overlap, not every semantic or pretrained-model overlap. Fixed hyperparameters are not tuned on this challenge.

Char TF-IDF + balanced logistic regression; frozen E5-small interacting embeddings + balanced logistic regression; two zero-shot multilingual NLI models (mDeBERTa and multilingual-MiniLMv2). Exact model revisions are in code/results and package versions in the workflow. Zero-shot outputs map entailment, contradiction, neutral to support, oppose, insufficient context **only within this constructed task**. Truncate source context at 512 tokens, retaining the hypothesis. E5 inputs limited to 256 tokens. All 19 passages were re-retrieved and hashes matched the V15 artifact. No raw full passages are redistributed. Source anchors and links are retained for independent review.

## Actual run
[GitHub Actions 50345938086](https://github.com/HHAK1/policy-event-tracker/actions/runs/50345938086), launch commit c2221a013c110840eae9cb64035cc7665c06677e. The verified frozen artifact is cross_context_results.json (compacted without changing values). The website recomputes metrics, verifies fold membership, all predictions and source hashes, and requires complete common coverage.

| Method | Evaluation | Macro-F1 | Original pairs | Control pairs | Full blocks |
|---|---|---:|---:|---:|---:|
| mDeBERTa | zero-shot | .899 | 17/19 | 13/19 | 12/19 |
| MiniLMv2 | zero-shot | .631 | 9/19 | 10/19 | 5/19 |
| Joint char | document holdout | .447 | 9/19 | 7/19 | 2/19 |
| Joint char | speaker holdout | .462 | 10/19 | 7/19 | 3/19 |
| Joint char | target holdout | .489 | 10/19 | 7/19 | 3/19 |
| E5 interaction | document holdout | .367 | 14/19 | 0/19 | 0/19 |
| E5 interaction | speaker holdout | .327 | 14/19 | 0/19 | 0/19 |
| E5 interaction | target holdout | .385 | 14/19 | 1/19 | 1/19 |
| Target only | every holdout | .327 | 14/19 | 0/19 | 0/19 |

mDeBERTa got 68/76 examples correct, but produced six false positions on 38 provisional insufficient-context examples (15.8%). MiniLMv2 got 49/76 correct. Marginal example accuracy fails to express four-way block robustness. The selected sample is small and paired; no independent-sample significance test or population confidence interval is claimed. Zero-shot vs tiny supervised development folds are different protocols, not a controlled comparison of model architecture alone. Model confidence threshold explorer is descriptive, not calibrated; downstream stance automation is not ready. Pretraining overlap, domain transfer, translation, passage truncation and construction artifacts remain risks.

## Fiscal dataset
Official nominal Armenian state budget revenue reports (three years, four categories, three plan/execution vintages). Input values are exact decimal strings in thousand AMD; categories reconcile to totals within 0.2 thousand AMD. Amounts in dashboard displayed in billion AMD. The ARLIS source PDFs and Ministry approval references are in fiscal_revenue_vintages.json. They are annual execution reports, not a release-by-release revision history. The approval date is used as documentary cutoff, not a claim about the date of the first budget decision/publication.

2019: tax/duty original plan AMD 1401.8756006bn; revised 1488.6812585bn; actual 1464.3157574bn. Actual minus original +62.4401568bn, actual minus revised −24.3655011bn. Total revenue actual minus original +69.0257945bn; minus revised −43.6087586bn. 2020 taxes/duties: −217.0472837bn against original, +4.3631093bn against revised (not causal attribution).

[Pashinyan's 8 May 2019 statement](https://www.primeminister.am/hy/interviews-and-press-conferences/item/2019/05/08/Nikol-Pashinyan-Press-Conference/) forecasts an extra AMD 62bn of budget revenue by year-end. [His subsequent 5 June 2020 clarification](https://www.primeminister.am/en/statements-and-messages/item/2020/06/05/Nikol-Pashinyan-Speech/) specifies the tax-receipt interpretation. Narrow tax/duty increment fits rounding to nearest billion against original plan; broad total-revenue interpretation does not. Retrospective clarification is not an independent adjudication or verification of the VAT debt claim. The revised-plan comparisons are descriptive alternatives, not the forecast's baseline. No intent or causal credit inferred.

Two further documentary cases: Sargsyan's 2017 election-quality objective is linked to OSCE/ODIHR observation of mixed outcomes; Pashinyan's expression of readiness for a 2020 EAEU Council meeting in Armenia is linked to documented hosting on 9 Oct 2020. A readiness statement is not a unilateral guarantee. Documentary register now contains 13 selected cases, five linked to 18 pilot research leads; one additional lead has a separate fiscal audit.

## Streaming connection
Run `python fiscal_replay.py --db fiscal-demo.db` from repository root. Actual local replay shuffled 40 messages (36 unique + 4 duplicates) and persisted 36 immutable observations across seven-message micro-batches in SQLite. Historical approval-date cutoffs 2019-01-01, 2019-12-31, 2020-12-31 and 2021-12-31 return 0, 12, 24 and 36 observations. A conflicting payload for the same stable provenance ID is rejected atomically; revisions must be separately identified. This is a deterministic replay test, not a Kafka or Spark integration test; existing course pipeline is unchanged. GitHub Pages hosts a static snapshot, not an always-on broker.

## Reproduce / independently annotate
- `python build_site.py`; `python -m http.server 8000 --directory dist`; open research-v16.html.
- `python -m unittest discover -s tests -p 'test_website*.py'`.
- Run context-challenge.yml in Actions for source retrieval and neural evaluation.
- Download data/cross_context_review.csv from the site. Reviewers see hash-derived IDs, original anchors, source links and hypotheses but not predictions, expected labels or construction roles. Use distinct reviewers; adjudicate scope, insufficient evidence, and uncertain statements; assess agreement before releasing labels. The public design/results allow re-identification: keep reviewers blind to them until submission. The 2024+ reserve should remain closed until the protocol is frozen.

Methodological inspiration: [Gururangan et al. (2018), Annotation Artifacts in Natural Language Inference Data](https://aclanthology.org/N18-2017/); [Gardner et al. (2020), Evaluating Models' Local Decision Boundaries via Contrast Sets](https://aclanthology.org/2020.findings-emnlp.117/). These results do not establish state-of-the-art performance.
