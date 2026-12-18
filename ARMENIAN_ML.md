# Armenia Policy Watch V14: original-language discourse pilot

## Research question and design

Can a model distinguish policy-target stance from speech act in Armenian political communication, under source-, speaker-, target- and time-separated evaluation? This is a feasibility pilot, not a population estimate or a political performance assessment. The V12 inventory is the frozen sampling frame, and the 2024+ publication-date reserve is untouched. V13 remains separately available.

V14 identifies 49 statements in 23 selected pre-2024 Armenian official publications, with four speakers. Selection is purposive and includes criticism, conditions, predictions, commitments, and historical assertions. Source institutions are not proxies for speaker identity. Each item has a short text anchor, neutral fixed proposition, a provisional stance and speech act, source URL, confirmed or unknown speech date, scope, bilingual **paraphrases**, and stated deadline if explicit. The original source contexts used as ML inputs were retrieved via web-source reading, all anchors uniquely matched to a returned source line. The line number and normalized-context SHA-256 are in the results. The source-line method is not the same extraction as V12's frozen paragraph snapshot; the original webpage is authoritative. The repository does not publish raw passages, model weights, or the private source-unit cache.

### Annotation
- The target is a fixed proposition; it is not the same as the expressed paraphrase. Support, oppose, conditional, mixed, no_stance, unclear are directed **toward that proposition**. A descriptive assertion may have no stance. Conditional requires an explicit prerequisite or constraint. Oppose does not imply personal hostility.
- Act is separate: factual_claim, forecast, commitment, normative_position, other, unclear. A prediction or pledge cannot establish fulfillment; a factual claim is attributed, not independently established. Statements can be ambiguous and conditions sometimes require context beyond the anchor.
- Independent reviewers receive the same source, anchor and bilingual target, without labels. Use separate copies of the blinded CSV. Review observations by actual date, speaker and scope; independently record why a label was selected and flag uncertain/unavailable/changed source cases. The CSV evaluator requires distinct pseudonyms, matching fixed items, and reviews from both; only jointly verified sources enter stance/act agreement. Identity is not authenticated. No human labels have been obtained yet.
- Discovery queue: 175 retained development source documents × three possible annotation slots = 525 planned slots, not collected statements. Reviewers should independently identify distinct eligible propositions, leave unused slots blank, record exact anchors and avoid duplicate propositions. Agreement on discovery requires aligning passages before coding; the fixed-item agreement script applies only to the 49 anchored items.

## Model card: classical baseline
The original-language source unit is an anchor-containing web-source line, from which a deterministic function takes the anchored sentence and adjoining sentence(s). Inputs (not published): NFC-normalized whitespace; for the target-conditioned stance models, the neutral Armenian target is prepended. No generated summaries, dates, source IDs, actor fields, or existing labels are fed to the classifiers; named speakers may occur naturally in the original passages. Text hashes and source IDs determine grouping, not features.

Models: majority, word/character TF-IDF and logistic regression (C=1, fixed seed 42, feature limit 6000, word 1–2 and character 3–5 n-grams), target-only character TF-IDF as a shortcut diagnostic, and exploratory inverse-frequency class-balanced character variants added after inspecting the initial baseline. No hyperparameter search, calibration, or transformer fine-tuning. The balanced follow-up is explicitly exploratory, not a new independent test.

Four evaluations:
1. Leave one document group out. Source family and exact normalized-context hash are grouped, so identical contexts cannot leak across folds.
2. Leave one speaker out, also excluding any source family or exact-context duplicate shared with the test group.
3. Leave one target out, also excluding every test document group from training. This checks whether target vocabulary shortcuts generalize.
4. Earlier-than-2023 train / 2023 development-only test, with cross-boundary duplicate/document groups excluded. This does **not** touch the 2024+ reserve.

Fit TF-IDF and classifier only on training examples per fold. Predictions, full fold manifest, class support, precision, recall, macro-F1 and confusion matrices are exported; macro-F1 averages reference classes present in a test regime. A class absent in training is reported, not silently removed. Exact-context grouping does not detect paraphrased or semantic near-duplicates. The sample is too small, imbalanced and purposive, and labels share one AI-assisted coding process. Scores measure draft-label replication, not validated real-world accuracy, political truthfulness or consistency. Target-only success is a warning of target-label association.

Reproduce using a local source-unit file with rows {source, anchor, text, locator, source_mode}; source text must be acquired under source-site rules and retained privately:
```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python armenian_ml.py benchmark data/armenian_statement_pilot.json dist/data/speech_inventory.json private-source-units.json results.json
```
Reported context hashes enable verification; exact replication of historic web lines depends on access to those source versions. A new re-fetch that changes the text is a different experiment.

## Frozen multilingual transformer probe
`armenian_transformer.py` checks robots policy, uses polite host-specific retrieval delay and only accepts a source if its article selector and normalized document SHA-256 match the frozen V12 inventory. It locates unique anchors, discards changed or missing passages, and requires at least 15 matched statements from six documents. It runs the classical models on the same matched subset, then a pinned multilingual E5-small encoder and logistic regression head (no fine-tuning). The encoder never trains on labels; heads are fitted separately inside each split. The workflow stores retrieval diagnostics, matched classical metrics and encoder results as artifacts, without raw text. Different coverage or segmentation means scores are not directly comparable to the web-source-line experiment. If the run produces no verified result, report failure explicitly rather than substituting synthetic results.

## Human agreement
```bash
python armenian_ml.py agreement armenian_review_packet.json reviewer-a.csv reviewer-b.csv agreement.json
```
Review provenance and adjudication are needed before any actual operational classifier. A changed position, inaccurate factual claim and deliberate deception must remain distinct. Compare claims against independent institutional evidence; never infer malicious intent from a model label.
