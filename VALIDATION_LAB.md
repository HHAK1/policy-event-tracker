# Armenia Policy Watch V15 — scoped evidence, longitudinal analysis, model falsification

## Scope and estimands

The development pilot contains 49 provisional Armenian statements from 23 official documents by four speakers. It is purposive and AI-assisted, with zero independent human annotations. It neither samples the population of political utterances nor establishes speaker honesty, effectiveness, electoral views, or intent. Publication dates substitute for event dates only when explicitly noted. The 41 retained 2024+ reserve documents were not used here.

### Position ledger
All 13 eligible pairs from the pilot are enumerated by same actor, same target ID, distinct document family and publication date. This is a candidate generation rule, not proposition equivalence. Human-readable AI-assisted screening distinguishes same scoped position, elaboration, different scope, different speech act and unresolved/reversal candidates. Two pairs align within their narrow scope, two elaborate the earlier position, three differ in scope, and six differ in speech act. No reversal is asserted. These counts cannot estimate a politician's consistency. The queue contains 7 factual claims, 10 commitments, 1 forecast; 3 have directly linked documentary cases. The evidence register now contains 11 cases. For the teacher pay case the budget decision and government report are documented, but payroll evidence is absent. The effective date is not the decision date.

### Matched encoder result
Run [50291677966](https://github.com/HHAK1/policy-event-tracker/actions/runs/50291677966), artifact 17224955713. 48/49 matched exact extracted-document hashes and unique anchors (one missing/ambiguous anchor). Frozen multilingual-e5-small, revision 614241f622f53c4eeff9890bdc4f31cfecc418b3, max length 256, logistic regression C=1. Matched classical results use the same source contexts and folds. Macro-F1 (document / speaker / target / 2023) for balanced E5: .527/.247/.349/.555, balanced character TF-IDF .426/.257/.255/.512. The 2023 subset is n=12, the other regimes n=48. Unbalanced E5 predicts the majority class. No model selection on the reserve. Reports include prediction-level records; scores are recalculated at build time with a tight floating-point tolerance for Python minor-version variation in summation.

### Contrast challenge
19 scoped normative anchors from development data, 38 constructed Armenian hypotheses. Positive and logically negated formulations use the same underlying source context. These are **not historical quotes**, and expected labels are derived from provisional judgments, not independent gold. Excludes claims, commitments, conditional/unclear/mixed stances, weak or underspecified interpretations. Group by original document family or duplicate context hash before expansion; also hold out speaker and target ID, removing overlapping document groups from training as needed. Each held-out context appears with both variants. Classical/encoder classifiers use fixed C=1. Text-only and constant controls cannot distinguish paired hypotheses. A zero-shot multilingual NLI cross-encoder (mDeBERTa-v3-base-mnli-xnli, revision 704310ca0bb8eb15bca150fc1e11083cd423dd02) maps entailment to support, contradiction to oppose, neutral to abstain. This is an experimental inference proxy, not a validated stance model; Armenian was not among the 15 XNLI fine-tuning languages. It is not trained on the folds, so its predictions repeat across split labels.

Run [50340945268](https://github.com/HHAK1/policy-event-tracker/actions/runs/50340945268), artifact 17245389231; 19/19 exact original contexts also matched V14 encoder source fingerprints. NLI predicted 36/38 hypotheses correctly, abstained on two, and passed both variants for 17/19 source pairs. Target-only passed 14/19, joint character TF-IDF 13/19, E5 joint 10/19, E5 interaction 14/19 (target held out). Pair success, not example accuracy, is the main diagnostic. No raw passages are republished.

**Post-hoc orientation diagnostic:** 14 original affirmative propositions are supported, 5 opposed; the binary examples are balanced only because we negate each target. Target-only succeeds on all 14 affirmative-support pairs and zero of five affirmative-oppose pairs. Equal weighting of the two orientation groups gives 50% balanced pair accuracy for target-only and 86.4% for NLI (13/14, 4/5). This metric was added after inspecting the run, not preregistered. The apparent performance of lexical and embedding classifiers is contaminated by this construction shortcut. The next dataset must balance original orientation within source/target strata and add semantically related non-entailing propositions, neutral/conditional cases, blinded human judgments, and a genuinely held-out model selection protocol. No operational claims from this tiny sample.

## Reproduction
```bash
python build_site.py --output preview
python -m unittest discover -s tests -p 'test_website*.py' -v
python contrast_lab.py data/armenian_statement_pilot.json preview/data/speech_inventory.json data/stance_contrast_spec.json contrast-results --neural
```
The GitHub workflow pins the Python ML stack and model revisions. Source retrieval respects host policies and rejects changed extraction fingerprints. Full predictions are retained in the repository (data/matched_encoder_audit.json and data/stance_contrast_results.json); the site recalculates metrics and validates group splits. Artifact import revalidates the original full reports. The site includes a blinded CSV with no draft labels or predictions for independent challenge coding. Independent reviewers must be given the CSV without first viewing the public expected labels. Review all original contexts for negation correctness, speaker attribution and pragmatic equivalence.

## Methodological anchors
- Grimmer & Stewart (2013), Text as Data, Political Analysis. https://doi.org/10.1093/pan/mps028
- Gardner et al. (2020), Evaluating Models' Local Decision Boundaries via Contrast Sets. https://aclanthology.org/2020.findings-emnlp.117/
- Thomson et al. (2017), The Fulfillment of Parties' Election Pledges. https://doi.org/10.1111/ajps.12313
- Model card: https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-mnli-xnli
