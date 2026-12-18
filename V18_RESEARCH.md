# V18 — Corpus Atlas: from cases to archive-scale exploration

[Live atlas](https://hhak1.github.io/policy-event-tracker/atlas.html?lang=en) · [Armenian atlas](https://hhak1.github.io/policy-event-tracker/atlas.html?lang=hy)

## Research population and scope
V18 uses the same frozen archive collection as the publication explorer, GitHub Actions run [49716329485](https://github.com/HHAK1/policy-event-tracker/actions/runs/49716329485). The input is the prepared corpus's original archive listing anchor (truncated to 400 characters), not 10,937 full texts, independent news stories, verified speech transcripts, or complete coverage. Dates are inferred from URLs; assignment to a politician is never inferred from office or era.

| Unit | Observed count |
|---|---:|
| Publication/edition URLs | 10,937 |
| Armenian editions | 6,088 |
| English editions | 4,849 |
| Prime minister site editions | 5,152 |
| President site editions | 5,785 |
| Language-neutral URL families | 6,190 |
| Families with both editions | 4,747 |
| Families with one edition | 1,443 |

Range 2008-04-09 to 2026-12-15. The fingerprint of the ordered input fields (excluding VADER scores) is 8be2efea62354c82400b0f8d966dfbf22c2bfd9d50f71ed02d316dfa0d1046e5. The denominator is the number of matching logical URL families. The language-neutral path matching is a conservative deduplication proxy: other translated or repeated material with different paths can remain. No population inference; the collection's coverage varies substantially by time/office/type/language.

## Network and longitudinal estimands
20 specified entities (12 named people, 8 institutions), 10 multi-label topics. The complete bilingual lexical dictionary is versioned in [corpus_atlas.py](corpus_atlas.py). The rules use word boundaries, selected inflection-aware Armenian patterns and case-aware EU/UN acronyms; the ordinary Armenian verb եմ must not be interpreted as the EU. Common surnames require given name; alias omissions and false positives remain possible. V18 does not measure precision/recall without independent review. Two people had zero dictionary matches; this is not evidence that they never appear in the full texts.

For a filter selected family set F, take the union of the tags of its selected editions. Count each family once for every entity/topic present and once per unordered pair, even when both editions mention it. A pair means names appear in the same **family**, possibly in different language editions. The source panel shows each edition's individual tags. A co-mention is not a meeting, agreement, political alliance, influence, or stance. We do not infer speaker attribution from named mentions.

- Node frequency = n(A), fraction = n(A)/N.
- Edge weight = n(A∩B); lift = N n(A∩B)/(n(A)n(B)). Lift is descriptive relative to an independence baseline inside the same archive slice; it is not political closeness or a statistically significant causal effect. Counts below 5 are marked sparse.
- Annual shares use all eligible families in each year as denominator; no missing-year interpolation. The period comparison uses focal-entity families in each period as denominator and reports raw numerators and percentage-point differences.
- Topic bar comparisons use the focus-entity subset vs all eligible families. Multi-label shares do not sum to 100%. Topic frequencies depend on dictionary coverage, anchor truncation and official publication habits.

Observed all-corpus results: 4,575 families have at least one lexical entity/topic tag; 47 nonzero pair edges, 1,170 Pashinyan-tagged families. Examples: Pashinyan–Macron 34 (lift 3.997), Pashinyan–Putin 29 (lift 1.534), Pashinyan–Charles Michel 11 (lift 3.880). Compare source office and time slices before interpreting these counts. Example in PM archive, May 8 2018–Dec 31 2022: 5 Macron and 11 Putin co-mentions among 422 Pashinyan-tagged families; 2023–Dec 15 2026: 29 Macron and 18 Putin among 742. These are descriptive archive observations, not evidence of changing loyalty, preference or foreign policy effort. The two slices have different durations and different collection coverage.

## Exploratory machine learning
A separate TF-IDF + nonnegative matrix factorization (NMF) model fits each language on all available anchors. Features: token unigram/bigram, min_df=5, max_df=.60, cap 16,000 features, sublinear TF, explicit English and Armenian stopwords, normalized UTF-8. Eight components fixed for balanced display, not optimized or claimed as the true number of topics. Deterministic sorted URL input, two initializations (NNDSVDar, seed 42; random, seed 43), coordinate descent, 400 iteration cap, tolerance .0005. Each nonzero row is assigned to its largest component after compensating component scale (L2 norm), otherwise unassigned. Representatives selected by component activation from assigned actual editions. Per-language models are not cross-language aligned. Top-ten term stability uses Jaccard overlap and optimal one-to-one matching (Hungarian algorithm), not accuracy.

| Language | Editions | Assigned | Top-ten term stability | Relative reconstruction error | Both converged |
|---|---:|---:|---:|---:|---:|
| English | 4,849 | 4,848 | .791667 | .956915 | yes |
| Armenian | 6,088 | 6,087 | .758117 | .958123 | yes |

Local versions scikit-learn 1.8.0, NumPy 2.3.5, SciPy 1.17.0. Actual groups recover recurring official language: diplomatic credentials, visits, interviews, security councils, named leaders and ceremonial publication templates. High relative error shows that eight lexical factors capture only a small fraction of TF-IDF variation; large-scale unsupervised discovery is not a verified policy classifier. No politics labels or performance scores were fitted, and no new stance labels, reserve evaluations, truthfulness judgments, synthetic political cases or individual sentiment scores were introduced. The 2024+ corpus is included in this separate descriptive archive analysis; the independently reviewed stance evaluation reserve remains untouched for supervised stance learning.

## Release and verification
The site's corpus analysis is built from the pinned archive shards, not a hard-coded count. The website preview and Pages workflows prepare the full archive, run both NMF initializations per language, compile the interactive network data and verify fingerprint, per-edition joins, family counts, computed edges, topic coverage and all representative source URLs. Model convergence/stability output is stored and shown, not claimed as validated predictive ability.

Reproduce from the previously downloaded publications.jsonl archive:

    pip install -r requirements-atlas.txt
    python build_site.py
    python prepare_corpus.py /path/to/archived/shards dist/data
    OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python corpus_atlas.py dist/data/publications.json dist/data/corpus-atlas.json
    python corpus_atlas.py dist/data/publications.json dist/data/corpus-atlas.json --verify
    python -m unittest discover -s tests -p 'test_website*.py'
    python -m http.server 8000 --directory dist

Open atlas.html. CI retains V17 and previous research pages. This is a static archive, not live ingest. If preparing the corpus separately without VADER, the old headline sentiment chart is unavailable; production still computes English VADER as before. No new Kafka/Spark execution is claimed.

Next: manually audit name/topic detection using stratified bilingual source samples; collect full text with timestamp and permissions; design source-balanced comparison windows; entity linking and speech attribution; verified claim-outcome histories; expanded public-facing design review. Do not rank honesty or political effectiveness from co-mentions.
