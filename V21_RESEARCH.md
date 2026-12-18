# V21 · Political Atlas

A new interactive, bilingual research dashboard, built from the frozen official-publication snapshot and curated source registers. It combines distinct measurements instead of compressing them into an arbitrary personal score.

## Electoral register
All lists receiving seats at the 2017, 2018, 2021 and 2026 parliamentary elections are shown, together with selected non-represented lists. Vote counts and published shares are transcribed from the ODIHR final reports (2017, 2021), Armenian National Assembly archive (2018), and PACE final observation report (2026). Final seat allocations include statutory additional seats; 2018 and 2026 allocations are checked against IPU Parline. Turnout is the published rate. Vote percentages retain source precision. Seat percentages = 100 × list seats / all allocated seats. Gap = seat share − published vote share (percentage points). Not a causal or normative score. Source URLs are in the data register. Documented leadership, faction, alliance composition and affiliation edges are specific to the election; missing links are not inferred.

## Temporal political network
45 bilingual lexical entity rules (34 previously defined people, institutions and countries, plus 11 party/alliance names) applied to the first 400 characters of archived listing titles. Same normalization and language-neutral URL families as V18–20. Select office, edition and year interval. A node count is the number of families containing its tag in at least one selected edition; an edge counts families where both tags appear in the same edition. A pair appearing in both translations counts once. An edge is not a political alliance; lift is joint share / product of marginal shares in the selected families (descriptive). Display top-N nodes and up to 65 strongest edges, with full filtered tables and source links. Visual layout is algorithmic and draggable, not a measure of ideological distance. Visibility charts report mention families divided by all selected families per year.

## Statements and outcomes
Reuses V20's source-linked provisional coding and case-specific verification. Matrix displays counts, not continuous stance scores. Dates are publication dates. Only explicit coded positions (support, oppose, conditional, no stance) appear. Scope-screened comparisons maintain original interpretation notes and links. Outcome panels count case assessments; cases with multiple actors appear for each actor. Evidence replay uses recorded source availability dates and excludes future evidence. Statutory wage change is nominal, not causally attributed to a political figure. The fiscal panel uses the previously transcribed 2018–2020 Ministry of Finance annual execution reports (original plan, revised plan and actual revenue); its forecast comparison preserves category and baseline distinctions in the existing fiscal audit.

## Matched full-text retrieval experiment
Frozen data/semantic_packet.json selects 23 known source families from previous provisional paraphrases and 22 new paired distractor families matched on year, office, and section when possible (90 requested editions). No independently judged relevance labels. Use an identical same-language retained candidate set for five methods, comparing word and character TF-IDF on anchors, character TF-IDF on article body chunks, and pinned multilingual E5-small on anchors and body chunks. Body score is maximum chunk similarity; chunks are non-overlapping within source paragraphs. Known-source rank is the retrieval target. Hit@k and reciprocal rank are recomputed by verify_report. Source text stays in runner memory; only URL, SHA256, acquisition and retrieval metadata/locators are exported. No new model training. The frozen report is published only after verification.

### Completed run and results

[GitHub Actions run 50409049164](https://github.com/HHAK1/policy-event-tracker/actions/runs/50409049164), artifact 17277535388. Artifact ZIP SHA-256: `a37b80e4c6dfc6119190ec1737403da75d15deb6c38e49b93f306439af18a2d4`. Frozen report SHA-256: `500a0163542b78d09278e5b1bda571bbb82e4d92e45a7bf94edb71ab178b066e`.

82 of 90 requested editions retained (40 English, 42 Armenian); seven fetch errors and one article-container miss. 1,483 retained paragraphs split into 1,609 chunks. Eligible query denominators are 46/49 EN and 44/49 HY.

| Method | English Hit@5 | English MRR | Armenian Hit@5 | Armenian MRR |
|---|---:|---:|---:|---:|
| Anchor word TF-IDF | 17/46 | .284 | 11/44 | .226 |
| Anchor char TF-IDF | 16/46 | .320 | 18/44 | .316 |
| Body char TF-IDF | 44/46 | .820 | 42/44 | .763 |
| Anchor E5-small | 14/46 | .290 | 9/44 | .191 |
| Body E5-small | 39/46 | .691 | 34/44 | .642 |

Within this matched source recovery task, body char TF-IDF is the strongest tested model in both languages. Model comparison uses only identical candidate sets and the same eligible queries; the easier candidate pool is distinct from the full archive benchmark. The blinded review CSV samples the union of each method's top-three candidates with model identity, scores, ranks and known-source flag withheld. Independent review fields are blank.

## Reproduce
```sh
python build_site.py
python prepare_corpus.py corpus-shards dist/data
python accountability.py dist/data/publications.json dist/data
python political_graph.py dist/data/publications.json dist/data
python political_graph.py dist/data/publications.json dist/data --verify
python -m unittest discover -s tests -p 'test_website*.py'
```
Official archive inputs are the frozen workflow artifact from run 49716329485. Pages and preview CI independently run verification. The separate semantic-v21 workflow performs acquisition and model inference. See previous V20 documentation for the archive-wide known-source benchmark.
