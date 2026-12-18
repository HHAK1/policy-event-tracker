# Statement annotation: V13 development pilot

## Design

The expanded V12 source inventory is the sampling frame. V13 purposively identifies short anchors in English official publications dated before 2024. The examples span three Armenian political figures, distinct policy targets, and several speech-act types. The drafts are AI-assisted readings of official source pages, not independent human annotations, adjudicated ground truth, a random sample, or ML predictions. The 2024+ reserve is not used in this exercise. Publication-date partitioning is provisional for future temporal evaluation: source-family overlap and actual speech dates require further verification.

Each item stores a stable ID derived from original URL and anchor, its parent source family, publication date, original extraction fingerprint and selector. The anchor is a short excerpt checked against the official page; its position within the frozen extracted document has not been reverified. The hash refers to the previous inventory extraction, not the current web copy. The proposition is a paraphrase; speech dates are recorded only when the official page identifies the event, otherwise unknown. A publication date is not a substitute for an event date.

## Codebook and annotation
1. Open the blinded packet without viewing the draft sheet. Read enough surrounding original text to establish context. Do not copy entire transcripts.
2. Record source status (verified, unavailable, changed, unclear). Verification means the anchor and context are found, not that any assertion is true.
3. Identify the speaker, actual date and date basis. Use an unknown date if necessary. Specify a narrow policy target and a paraphrased proposition. Include scope, authority, preconditions, and any relevant changes in context.
4. Stance: support, oppose, conditional (explicit prerequisite), mixed, no_stance (descriptive assertion without a stance), unclear. Code against the actual proposition, not the speaker's emotional tone or assumed allegiance.
5. Speech act: factual_claim, forecast, commitment, normative_position, other, unclear. A reported national objective may be a commitment without being a personal pledge. Record an explicit deadline at its original precision (year or full date), not an invented deadline.
6. Explain the decision in review notes; use uncertainty labels where necessary. Save independently and export JSON. Different reviewer pseudonyms are required but cannot authenticate reviewer identities.
7. Compare common labels before adjudication. Source status agreement includes all overlapping annotations; stance and speech act agreement use only jointly verified sources. Raw agreement and Cohen's kappa are reported alongside category confusion and sample size. Undefined kappa is null, not zero. Free-text equivalence of proposition/target requires qualitative adjudication.
8. For longitudinal pairs, same draft speaker and precise target are screening criteria only. Review exact referent, scope, dates and conditions before assigning consistency, qualified change or incompatibility. Independently validate a factual claim against authoritative evidence, and assess commitments through the evidence register. Neither a changed stance nor an unfulfilled promise proves deception.

Two reviewers export using distinct pseudonyms. Download the matching packet from the site and execute:

```bash
python statement_workbench.py statement_review_packet.json reviewer-a.json reviewer-b.json agreement.json
```

No independent human labels or model accuracy have been obtained yet. The pilot is English-only; expansion to Armenian originals must include fluent independent annotation and translation-equivalence checks. No change to Kafka/Spark streaming architecture; this is a separate curated research layer.
