# Political communication: longitudinal measurement design

## Concepts and literature
- Grimmer & Stewart (2013), Political Analysis, DOI 10.1093/pan/mps028: automated political text methods require task-specific validation.
- Bestvater & Monroe (2023), Political Analysis, DOI 10.1017/pan.2022.10: sentiment and target-specific stance are distinct.
- Burnham (2025), Political Science Research and Methods, DOI 10.1017/psrm.2024.35: supervised classification, NLI and in-context learning for stance detection.
- Haselmayer & Jenny (2017), Quality & Quantity, DOI 10.1007/s11135-016-0412-4: domain-specific political sentiment coding.
- Thomson et al. (2017), AJPS, DOI 10.1111/ajps.12313: comparative pledge fulfillment methods.

## Unit and schema
Separate original document, speaker, publication institution, speech date, source publication date, language, quoted passage and attribution evidence. Headline mentions do not establish authorship or beliefs. A proposition record identifies a specific target and policy dimension, modality, conditions, time horizon and text span. Label expressed stance as support, oppose, conditional, mixed, no stance or unclear, using a defined proposition, not global sentiment. Preserve separate subjective tone and stance labels.

A temporal comparison requires matched target, proposition, scope, conditions and attribution. Annotate repeated, qualified, revised, incompatible, or not comparable with both sources and rationale. Keep forecasts separate from factual claims. For a testable commitment specify agent, action, authority, condition, deadline and observable criterion before searching for outcomes. Code documented completion, partial completion, not yet due, not documented, changed/withdrawn, or indeterminate; non-observation does not prove nonfulfillment. For factual claims compare dated sources and label supported, contradicted, disputed or insufficient evidence; intent is not inferred.

## Validation
Sample independently across periods, sources and languages; double-code and adjudicate without revealing the desired conclusion. Hold out groups and later dates; separate near-duplicate translations. Evaluate majority, TF-IDF and multilingual models with macro F1, per-class recall, confusion matrix, agreement and calibration; abstain where unreliable. For pair retrieval measure recall@k before evaluating relation labels. Report sample counts, coverage and uncertainty. No aggregate ranking of individuals. Use identical protocols across figures. Full speeches are needed before stance or promise models can be validated.

## Current implementation
The public figure explorer is an initial descriptive view of manually attributed historical summaries. Related records are case-level context only, not verified links or individual performance measures. Existing 28 English headline labels train a small publication-type classifier, unrelated to stance or honesty. The ML streaming experiment trains on group-disjoint data, replays a held-out fold via Kafka, scores microbatches in Spark and persists idempotent predictions with model provenance. Maximum class probability is uncalibrated. It is an engineering and pilot validation experiment, not evidence of population-level accuracy.
