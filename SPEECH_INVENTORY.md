# V12 — Expanded source inventory and independent coding protocol

## Frozen discovery frame

The original historical publication collection is GitHub Actions run 49716329485,
artifact 16965636409. It contains 10,937 discovered publication URLs. After
restricting the archive to statements/messages and interviews/press conferences,
2,549 distinct URLs (1,312 heuristic same-host/path language families) remain.

The selection is deterministic (seed 12001), with 120 documents per source
institution selected through round-robin strata of period, language and section.
Source-family IDs normalize the language segment and path case, preserving the
official host. Only one URL per family is selected. We exclude families in the
frozen 60-pair pool and in the previous 60-document E5 index audit
(run 49817497826, artifact 17009303634); 52 distinct known prior URL families are
excluded from sampling. This is a purposive stratified collection, not a random
sample of all Armenian political discourse. Government publication is itself a
selection process; opposition and uncaptured historical archives remain absent.

## Extraction

Two separate jobs collect at most 120 documents each from the official PM or
President archive, one sequential worker per host. The scraper checks robots
policy, waits at least two seconds or the specified crawl delay, stops a host
after HTTP 403/429 or failure to establish its robots policy, and extracts
paragraphs only from recognized article containers. Failed sources are reported,
not silently replaced. The result retains only source locators, extraction
timestamps, paragraph counts, selector and normalized-text SHA-256 (no full
transcripts). Exact text hashes are deduplicated across selected documents and
against hashes in the earlier frozen pair pool. This does not certify near
duplicates or different translations with different slugs. The corpus preserves
URL-based publication dates as metadata, not necessarily event or speech dates.

Candidate documents have not been attributed to individual speakers or assigned
stance, claim, or promise labels. Multi-speaker interviews require reading the
original and verifying attribution. A successful extraction is neither a source
accuracy verdict nor a human-verified political statement.

## Academic annotation

Download the blank development coding CSV from the speech corpus page. A separate reserve coding CSV must be held out of model development and kept separate from development annotations. Each reviewer
takes their own copy. A row is a starting point for one relevant substantive
passage; duplicate the row with a new paragraph locator if multiple distinct
propositions need review. The paragraph locator is 1-based among normalized
unique paragraphs of at least 60 characters extracted from the recorded
container, rather than a line number in the rendered page. The source hash
identifies the acquired version but the website does not recheck it live.

- Check source status: verified, unavailable, changed, unclear.
- Identify the actual speaker, verified actual speech date (if available), and
  concrete policy target. A publisher is not necessarily a speaker.
- Paraphrase a specific proposition and record its applicable conditions,
  temporal scope, and surrounding context. Avoid copying transcripts.
- Code stance toward that target: support, oppose, conditional, mixed,
  no_stance, unclear.
- Code speech act: factual_claim, forecast, commitment, normative_position,
  other, unclear. A factual claim is not automatically true.
- Record evidence locator(s) and reviewer rationale; preserve disagreements.
- Independently complete the existing 60-pair packet using the established
  longitudinal codebook. Do not copy model predictions or discuss labels
  before independent review. An LLM's generated labels are not independent
  human annotations.

For subsequent pair construction, require two passages with the same verified
speaker and comparable policy target; retain a prespecified layer of negative
or ambiguous pairs for annotation, instead of selecting only strong apparent
contradictions. The proposed cutoff is **2024-01-01 on publication dates**,
selected before any human labels; earlier newly selected documents are
development candidates and the later documents are reserved for evaluation.
Do not train or tune on the reserve. Before locking a final evaluation, check
actual speech dates, semantic/translation duplicates, observable class coverage,
and selection-induced dependence. A final held-out pair sample is not yet
constructed; no inference on political position changes or model accuracy
is made from this inventory.

## Reproduce

```bash
python speech_inventory.py select publications.jsonl data/pair_review_pool.json data/speech_prior_sources.json data/speech_inventory_packet.json
python speech_inventory.py retrieve data/speech_inventory_packet.json pm extraction/pm.json
python speech_inventory.py retrieve data/speech_inventory_packet.json president extraction/president.json
python speech_inventory.py summarize data/speech_inventory_packet.json data/pair_review_pool.json inventory-results.json extraction/*.json
python build_site.py
```

The public snapshot will be computed from the exact available per-host extraction reports (any pending source count is displayed separately)
and verified against the selection packet before publication. Keep the results
separate from Kafka's curated streaming demonstration.

## Executed extraction (18 December 2026)

[GitHub Actions run 50281070981](https://github.com/HHAK1/policy-event-tracker/actions/runs/50281070981)
completed successfully; combined artifact 17221010924 was retrieved and recomputed
locally against the frozen selection. Of 240 selected source families, 216
yielded qualifying article text (104 PM, 112 President). All 24 failures were
no qualifying article container. The final candidate index contains 216 unique
exact-text hashes and 3,380 normalized paragraph locators (no exact-hash
exclusions). Armenian/English counts are 107/109, respectively. Within the
proposed date split, 175 documents are development candidates and 41 reserve
candidates. Neither speaker identity nor any political stance has been
independently verified. The extraction metadata is not the full original text.
