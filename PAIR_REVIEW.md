# Longitudinal political-statement annotation (v1)

## Frozen sample and limits

The packet in `data/pair_review_pool.json` contains 60 same-language candidate pairs (30 Armenian, 30 English), extracted from the E5 experiment [run 49817497826](https://github.com/HHAK1/policy-event-tracker/actions/runs/49817497826), artifact 17009303634. It contains original-source links, extraction selectors, paragraph indices, source publication dates, language, topic, and document text fingerprints. It excludes similarity scores, model ranks, article text, and model-generated labels. The packet SHA-256 binds reviews to the exact metadata and provenance. Selection is based on one semantic retrieval method, not random sampling. Translation editions may overlap, and documents and politicians recur. This pilot cannot estimate prevalence, deception, fulfillment rates, or compare the performance of politicians.

The earlier date is a source publication date, **not automatically a speech date**. Human reviewers open each original source, locate the normalized unique paragraph (at least 60 characters; extraction order in the specified article container), and read its surrounding context. A fingerprint identifies the document version used in extraction; the browser does not automatically recheck the remote fingerprint. If the paragraph cannot be found, mark changed/unclear. Reviewers must check who actually spoke, including quotations and interviewer questions.

## Independent protocol

1. Open [the review workspace](https://hhak1.github.io/policy-event-tracker/review.html) on separate browser profiles/devices. Use distinct pseudonyms. The interface varies pair order by reviewer ID. Neither model scores nor other reviewers' labels are displayed; the original experiment is public, so reviewers should avoid its ranked output during coding. This is score-blinded annotation, not a fully double-blind experiment.
2. First agree on definitions using a separate practice set, not these evaluation pairs. For verified passages, enter speaker (same canonical spelling), actual speech date if known, proposition paraphrase, stance toward that proposition, speech act and context. If attribution is uncertain, select unclear; if source inaccessible, select unavailable. Missing speech date is allowed but prevents a comparable longitudinal conclusion.
3. Independently code comparability and relationship. A comparable relation requires two verified sources, the same actor, proposition and comparable scope/conditions, and chronologically ordered actual speech dates. Scope includes time horizon, target, geographic reference and relevant conditions. A qualified change can concern new qualifications on the same underlying proposition, while changed scope may make a pair not comparable. Mark unresolved comparability as insufficient evidence. Record rationale with relevant source locators, not long verbatim text.
4. Save reviews and export JSON. Local storage is device-specific and may be cleared; export backups regularly. Do not send annotations to the website: it has no upload or backend. Exchange exports only after independent coding is finished.
5. Calculate agreement, inspect disagreements, then adjudicate separately. Don't overwrite independent labels. Unreviewed means missing, not neutral or insufficient evidence.

| Dimension | Codes / interpretation |
|---|---|
| Source | verified, unavailable, changed, unclear |
| Stance | support, oppose, conditional, mixed, no_stance, unclear — towards a narrowly defined proposition, not the emotional tone |
| Speech act | factual_claim, forecast, commitment, normative_position, other, unclear |
| Gates | yes/no/unclear on same actor, proposition and scope |
| consistent | comparable political positions remain compatible across dates |
| position_shift | comparable political position substantively changes; no inference about motive |
| qualified_change | change in conditions or qualifications while underlying proposition and scope are comparable |
| incompatible_claims | two factual assertions cannot both hold under the same applicable conditions — does not decide which is false |
| not_comparable | sources verified, at least one comparability gate explicitly fails |
| insufficient_evidence | unresolved attribution, chronology, context or insufficient evidence |

A forecast that fails is not automatically false when stated; a promise is not a forecast or a claim. A commitment outcome needs separately identified commitment, deadline or evaluation cutoff, actor's authority and independent evidence of implementation or nonimplementation. The present packet does not assess promise completion or deceptive intent.

## Reproduce the packet

Download and extract the original run artifact, then:

```bash
python pair_review.py pack pair_reviewer_a.csv passage_reviewer_a.csv data/pair_review_pool.json --run-id 49817497826 --artifact-id 17009303634
python pair_review.py evaluate data/pair_review_pool.json apw-review-a.json apw-review-b.json agreement.json
```

The evaluator validates packet identity, unique reviewer IDs, labels, required evidence fields and comparison gates. It cannot certify that reviewers genuinely read sources. It reports paired coverage by language, raw agreement, Cohen's kappa with full confusion matrices, and disagreement IDs; missing labels are excluded, insufficient-evidence and not-comparable labels are included in relation agreement. It separately reports relation agreement conditional on both reviewers marking a pair comparable (selection-conditioned; not a substitute for overall agreement). Stance/act agreement only uses two verified sources for the corresponding passage. Kappa is null when all ratings use a single category or no pairs are coded. An independent reviewer ID is not proof of actual independence.

The 60 pairs are dependent by source/document/topic; do not use naive iid intervals or random pair splits. Before model training, identify translation/near-duplicate groups and reserve a document-disjoint temporal holdout. Use adjudicated labels, report macro F1 and per-class precision/recall, compare lexical baselines, and analyze errors by language and period. No performance claim until independent labels and held-out predictions exist.
