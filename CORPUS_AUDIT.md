# V11 — Real-statement corpus audit and proposed research sequence

The frozen annotation packet has 60 pairs, balanced across five topics and two languages. This does **not** make observations independent or representative. Of 120 source references, only 20 distinct URLs appear; one heuristic source family is referenced 15 times. Grouping by document ID, exact document hash and same official host/path after removing the leading language segment gives 18 families, two of which contain multiple URLs. This is a conservative metadata proxy, not a validated translation aligner; different slugs, paraphrase or duplicate text may remain undetected.

Treat each pair as an undirected edge joining two source families. All 60 pairs form one connected component. Therefore an exhaustive partition into two nonempty pair sets with no shared known source families cannot exist. Random splits or topic splits could leak documents. The audit uses no outcome labels or similarity scores and does not change the original annotation packet.

Illustrative temporal cutoffs (publication dates) assign whole families to train if all family dates precede the cutoff and test if all are on or after it. A pair belongs to a split only if both sources belong to it; every remaining pair is excluded. No cutoff is selected as a final benchmark or optimized on outcome labels.

| Cutoff | Train | Test | Excluded |
|---|---:|---:|---:|
| 2018-05-08 | 5 | 27 | 28 |
| 2020-09-27 | 5 | 27 | 28 |
| 2023-09-19 | 27 | 2 | 31 |
| 2024-01-01 | 48 | 0 | 12 |
| 2025-01-01 | 55 | 0 | 5 |

No shared known source families in these retained splits. This is not sufficient to guarantee independence; actual speech dates, translated equivalents, syndicated source text and overlapping actors must be checked before evaluation. No real-statement labels are yet available, so no class support or model accuracy is reported.

## Next steps

1. **Annotation pilot:** independently verify 60 candidate pairs using the existing review workspace. Reviewers agree on a codebook using separate practice examples, annotate independently, export JSON, compute agreement and adjudicate without altering original reviews. Do not treat agreement as proof of truth.
2. **Corpus expansion:** inventory unique source documents (not pair counts) by actor, policy target and historical period. Collect original texts, verified speaker, actual speech date, publication date, source URL, language and text hash; identify translation and near-duplicate clusters. Prefer new, previously unseen document families, including underrepresented periods and actors. Avoid duplicate pair inflation and retrieval-only selection. Proposed exploratory target: 200 distinct document families and at least 100 independently double-coded candidate pairs, contingent on source coverage and reviewer resources; not existing data or a statistically powered design.
3. **Fixed evaluation:** reserve a later-period document-family-disjoint test set before training and model selection. Choose and document the cutoff without inspecting test-label outcomes; keep an additional validation set for development, explicitly exclude crossing pairs. Inspect class coverage and unresolved labels, and recruit more data if too sparse. Do not infer independence from document-family separation alone.
4. **Models:** compare majority baseline, word/character TF-IDF and frozen multilingual embeddings on adjudicated speech-act, target stance and qualified pair relationships. Report per-class precision/recall, macro-F1, error analysis, abstention and number of document families. Estimate uncertainty using appropriate clustered designs only when enough clusters exist.
5. **Figure timelines:** attach dated propositions and qualified changes to cited passages. Record a commitment's deadline, authority and independently documented outcome. A claim being contradicted by evidence is not proof of intent to deceive.
6. **Streaming:** keep the existing Kafka replay and Spark deduplication integration separate from corpus annotation; ingest unreviewed publications as candidates, then publish only verified analytic snapshots.

Reproduce with:
```bash
python corpus_audit.py --output corpus-audit.json
python -m unittest discover -s tests -p test_website_corpus_audit.py -v
python build_site.py
```

The website recomputes the audit from the validated packet on every build; the JSON includes exact split and exclusion IDs for inspection. No human annotation data is uploaded or inferred.
