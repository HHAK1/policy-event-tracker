# V19 — Discourse Lab: from listing anchors to article-body evidence

[Live Discourse Lab](https://hhak1.github.io/policy-event-tracker/discourse.html?lang=en) · [Armenian interface](https://hhak1.github.io/policy-event-tracker/discourse.html?lang=hy)

## 1. New actual-source collection

V18's 10,937 URL entries and 6,190 language-neutral URL families mostly contain official listing anchors (up to 400 characters after preparation), not article bodies. V19 samples new documents from the same frozen archive, excluding all 292 earlier speech-review/inventory URL families and all 2024+ records. The previously reserved stance evaluation material remains untouched. Sampling seed 19001; 96 families (48 per office, 24 per office with and 24 without a named-entity match in the anchor). Remaining period/language/publication-type buckets are rotated; this is a balanced discovery sample, not probability-representative. 4,183 eligible families. The packet and selection replay are versioned.

The actual retrieval ran in [GitHub Actions 50381847752](https://github.com/HHAK1/policy-event-tracker/actions/runs/50381847752), artifact 17264936152, commit 2a2da542fbe9182e4e0609ea55434be9ecb75035. The artifact digest and three file hashes are stored in data/discourse_provenance.json. The build revalidates the frozen artifact files, compiles the report from per-office records and reproduces the packet from the prepared archive. Public results include only original URL, inferred date, selector, retained-body hash, counts, matched dictionary IDs and locators, not copied article body. Extraction uses the explicit .news-text container only, retaining distinct whitespace-normalized paragraphs of 20+ characters, minimum 200 total characters. These are article-body extraction candidates, not verified complete speeches or speaker-attributed statements. Retrieval checks robots policy, uses at least two seconds between requests per office, and stops on 403 or 429. URL-family redirect validation is conservative; edition language is taken from the archive and not independently language-detected. Dates are inferred from paths.

| Actual outcome | Count |
|---|---:|
| Selected URL families | 96 |
| Article bodies extracted | 81 |
| No valid article container/length | 11 |
| HTTP 403 (presidency) | 1 |
| Subsequent requests withheld | 3 |
| Exact body hash exclusions | 0 |
| Previously unused retained families | 81 |
| Retained paragraphs | 1,300 |
| Rule-split sentences | 2,794 |
| Entity–sentence contexts | 805 |

43 prime minister and 38 president documents retained; 39 English and 42 Armenian. The presidency job stopped after the 403; no retry or access workaround. There are sampling, selection, and missing-data differences across institutions; the results are not comparable approval/stance estimates. Previous V13–V18 results have not been overwritten.

## 2. Listing anchor vs body — paired discovery diagnostic

V19 expands V18's 20 entity rules with 14 further named-person/country rules (34 total). Both listing and body are matched by the same dictionary, including Armenian inflection rules, exact named-person aliases and case-sensitive EU/UN acronyms. The Iran rule distinguishes Armenian capitalized country mentions from lowercase colloquial forms. Names may be ambiguous, omitted or misspelled; geographic names do not establish attribution to governments. Rule detection is not independently validated NER.

| Scope | English | Armenian | Total |
|---|---:|---:|---:|
| Anchor entity–document pairs | 20 | 30 | 50 |
| Body entity–document pairs | 86 | 107 | 193 |
| Matched in both | 13 | 22 | 35 |
| Body-only matches | 73 | 85 | 158 |
| Anchor-only matches | 7 | 8 | 15 |

The body has 3.86 times as many distinct entity–document matches as the anchor within these retained documents. 158 body-only pairs are new discovery leads; 15 anchor-only pairs may reflect names in headlines omitted from retained paragraphs or extraction/dictionary limitations. The overlap is 35/50, not measured recall or precision. The no-anchor-entity stratum (40 retained) alone has 84 body-only pairs. Topic-document matches: 30 anchor, 203 body, 30 shared. Counts are multi-label pairs, not different people or independent observations.

## 3. Evaluative-language cues, not stance or sentiment about a person

For each retained paragraph, punctuation-based sentence splitting creates source-relative 1-indexed paragraph and sentence locators. For each distinct entity present in a sentence, fixed bilingual positive and critical cue patterns are matched at most 12 intervening words away. If a cue has more than one eligible neighboring entity or a negation cue within five tokens of the evaluative phrase, its state is ambiguous/withheld. Otherwise one or both cue types are reported; if there is no nearby cue, no cue detected. No-cue does not mean neutral. Positive and critical refer to word categories, not an opinion about the neighboring entity. Even when a nearby cue is unambiguous by these rules it may refer to a third party or quotation. Speaker attribution, sarcasm, complex negation, coreference and semantic scope are not established. Sentence splitting can be imperfect, particularly punctuation/abbreviations and language-specific conventions.

| Observed state | Contexts |
|---|---:|
| No nearby cue detected | 727 |
| Positive lexical cue | 25 |
| Critical lexical cue | 15 |
| Mixed cues | 1 |
| Ambiguous / withheld | 37 |

These are 805 entity–sentence instances, not 805 unique sentences, opinions or events. 41 contexts have cues not withheld, 37 withheld, 727 no cue. Public dashboard shows source URLs, locator ordinals, body hash prefix and cue rule IDs; open original to check. A 96-row label-hidden review template rotates language/state strata, with deterministic source-locator identifiers, leaving source status, speaker, entity correctness, proposition, target and stance blank. It is not representative and not independently annotated; no review scores have been invented. Independent reviewers should be kept separate from the public model output to limit priming.

## 4. Actual chronological publication-genre benchmark

Observed archive section labels are the targets: statements/messages vs interviews/press conferences. Exclude press releases and 2024+ entries. Independently within language, normalized duplicate anchor text or URL family retains earliest dated observation. No URL slugs, offices or dates are model features. Train <=2019, validation 2020–21 and temporal test 2022–23. No tuning on test. The fixed classifiers are majority, word TF-IDF and character TF-IDF (3–5 ngrams), both logistic regression C=2 and balanced class weights; character masked model removes listed obvious genre words before fitting and testing (English interview, speech, address, question and related forms; Armenian equivalent stems). Exact deduplication does not guarantee all near-duplicate or formulaic titles eliminated.

| Language | Train | Validation | Test | Excluded duplicate anchors |
|---|---:|---:|---:|---:|
| English | 657 | 230 | 152 | 7 |
| Armenian | 680 | 240 | 138 | 22 |

Macro F1 (validation / temporal test):

| Model | English | Armenian |
|---|---:|---:|
| Majority baseline | .404 / .467 | .398 / .477 |
| Word TF-IDF | .667 / .905 | .665 / .909 |
| Character TF-IDF | .645 / .919 | .701 / .951 |
| Character TF-IDF with genre cues masked | .484 / .761 | .530 / .776 |

The masking drop suggests a shortcut dependence; it does not establish semantic comprehension even in the masked model. The future test set has only 19 English and 12 Armenian interview records and a distinct period composition; scores should not be generalized to all sources. This is classification of actual section metadata, not human-validated speech-act, sentiment, promise or stance classification. Earlier and test genre sets are temporally disjoint within each language; some content near-duplicates and office templates may remain. The same chronological partitions and independent languages are reused solely for this genre probe; no 2024+ stance reserve material participates. Source-linked misclassified entries and confusion matrices are published.

## 5. Reproduction and safeguards

    pip install -r requirements-atlas.txt
    python build_site.py
    python prepare_corpus.py /path/to/archived/shards dist/data
    python discourse_validation.py data dist/data/publications.json
    python genre_benchmark.py dist/data/publications.json dist/data/genre-benchmark.json
    python genre_benchmark.py dist/data/publications.json dist/data/genre-benchmark.json --verify
    python -m unittest discover -s tests -p 'test_website*.py'
    python -m http.server 8000 --directory dist

Pages builds frozen report and review CSV from measured source outputs, reruns the full-archive genre probe (pinned scikit-learn versions), verifies packet identity and model counts/metrics, checks JavaScript, and retains V18 and all older research pages. A future step is to acquire consent/permissions where appropriate, conduct blinded human entity/target/stance review and quantify agreement before training a stance classifier. No new Kafka/Spark execution claimed, no live scraping during Pages deployment. No source body or hypothetical political cases published.
