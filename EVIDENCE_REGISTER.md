# Evidence register V9 — claims and commitments

## Unit of analysis and pilot design

Each row is a narrowly scoped proposition or undertaking and its observation interval. Eight purposively selected cases illustrate three factual claims and five commitments, 2016–2025. All are documentary examples coded by one researcher during preparation; no independent annotation, causal attribution, ranking, representative rate, or validated ML truth label is claimed. The 60 candidate statement pairs in the V8 independent review workspace remain a separate sample and are not silently labelled here.

The original source is linked with an exact document locator and document date; text is paraphrased in English and Armenian. Actor associations are for discovery. A joint undertaking is attributed to the parties collectively, and an institutional programme to the government; the presence of a person's name in the filter is not a finding of individual responsibility. Each case's cutoff is an explicit historical observation boundary, not a claim about the current state of a policy. Some reports were published after the event and those dates remain distinct. The programme case records the stated policy and the prime minister's own account of the change, not independent evidence of every participation activity, treaty withdrawal, or a legal judgment.

## Coding

- Factual claims: the claim is supported/contradicted only when an explicitly relevant counterparty, mediator, or authoritative legal source corroborates/contradicts the exact proposition. Same-side repetition is not enough. Conflicting documentary evidence is reported as conflicting; lack of evidence is insufficient, not false. A counterparty is not necessarily a neutral observer.
- Commitments: isolate the concrete target, conditions, stated deadline, and authority. Progress is distinct from completion. The register records explicit documentary completion or reported departure, without inferring personal intent. A deadline comparison is based on the dated completion event, not publication date or another legal stage. If the event date is not reported, timing remains unresolved. The deadline-passed status means that completion is not documented in this bounded record, not that the promise was broken.
- Evidence items are manually coded as corroboration, contradiction, progress, outstanding, target completion, reported departure or context. The source role distinguishes mediator/counterparty, implementing institution, same party, and legal authority. For formal joint acts, a dated implementing institution's official announcement is documentary evidence; this is not an independent audit.
- Evidence after the cutoff is not used. Prior rules may be relevant to a later legal claim. The tool rejects duplicated source URLs and invalid chronology; a target completion must be reported retrospectively after the promise. Context is not used to calculate results. Where completion and contrary categories coexist, return conflicting evidence rather than resolve it algorithmically.

## Reproduce

```bash
python evidence_register.py --input data/evidence_register.json --output evidence_compiled.json
python -m unittest discover -s tests -p test_website_evidence.py -v
python build_site.py
```

The public website renders the compiled JSON including a SHA-256 digest of the canonical input. There is no live claim-checking model or automatic publication of model findings. The build always exports this as a separate curated documentary snapshot, even when the ordinary event archive is filtered against a SQLite streaming database. This avoids implying that claim evidence arrived through Kafka.

## Next research stage

Preserve the atomic proposition and operational completion criterion before searching for counterevidence. Independently annotate source role, attribution, proposition match, conditionality and date certainty. Record disagreements, adjudication and difficult negative examples; hold out entire document clusters and use a temporal test set. Only then benchmark a lexical baseline and a multilingual premise–hypothesis model for relation extraction. Report class-wise precision/recall, macro F1, abstention coverage, calibration and source-based error analysis. The 8 cases are codebook examples, not an ML benchmark. Do not treat documentary support as knowledge of deceptive intent.
