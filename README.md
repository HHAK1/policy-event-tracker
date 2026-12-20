## Armenia Policy Watch · Unified platform

[Open the main dashboard](https://hhak1.github.io/policy-event-tracker/) · [Source archive](https://hhak1.github.io/policy-event-tracker/archive.html). The atlas is the canonical homepage; the former atlas URL redirects with language and section intact. Duplicate release landing panels have been removed. Unique research workspaces are linked by function under Research, and earlier releases remain reproducible through the Git history.

## PSL Data Lakes & Streaming submission

[Course project README](PSL_STREAMING.md) · [Academic report](report.pdf) · [Streaming dashboard](https://hhak1.github.io/policy-event-tracker/streaming.html). The isolated Kafka/Spark course project preserves the wider research platform below.

## V21 · Political Atlas

[Interactive political atlas](https://hhak1.github.io/policy-event-tracker/?lang=en) · [Research protocol](V21_RESEARCH.md). Electoral-register graph for four parliamentary elections; 45 entity/party rules, resliceable source-linked co-mentions, stance matrix, evidence replay, and matched-candidate full-text retrieval experiment.

## V20 · Political profiles and documentary accountability

[Explore the live V20 research](https://hhak1.github.io/policy-event-tracker/accountability.html?lang=en) · [Methods and measured results](V20_RESEARCH.md). 23 actor profiles, 22 documentary cases, a retrospective evidence-availability replay, bilingual name-match diagnostics on the full frozen archive, and a 49-query-per-language known-family retrieval experiment. No personal performance or honesty score.

# Armenia Policy Watch · Policy Event Tracker V19

PSL M2 Data Streaming prototype: distinguish political statements, institutional actions and legal milestones.

- [Research dataset](data/research_events.json): 44 curated events, 41 distinct source URLs, nine cases, October 2022–December 2026.
- [Research guide V5](RESEARCH_V5.md): enriched evidence metadata and native Spark windows.
- [Quickstart](QUICKSTART.md): original four-event demonstration.

Run `python research.py` for the enriched replay without Kafka or Spark. For candidate discovery, run `python collect.py --source pm --pages 10` or `python collect.py --source both --pages 5`. The PM collector traverses press releases, interviews and statements; collection is broad and may include unrelated domestic publications. Candidates remain separate and unreviewed. Live archive collection still requires an internet-connected runtime test.

Run `python -m unittest discover -s tests -v` after installing the UI requirements. The GitHub Actions workflow runs the local unit suite. Kafka/Spark and the small publication-type ML integration have been tested in GitHub Actions; the political evidence task has not yet been independently validated. The project is a purposive pilot, not a representative geopolitical index. Armenia's domestic accession-process law does not mean EU membership.

- [Evidence register](EVIDENCE_REGISTER.md): eight documentary case studies, dated targets and source evidence; bilingual [website](https://hhak1.github.io/policy-event-tracker/evidence.html).
- [Independent pair review](PAIR_REVIEW.md): 60 candidate pairs; independent annotations are still needed.


- [Controlled multilingual NLP experiment](CONTROLLED_NLP.md): two tasks, hypothetical bilingual data, scenario-held-out evaluation and [interactive results](https://hhak1.github.io/policy-event-tracker/nlp.html).

- [Corpus dependence audit](CORPUS_AUDIT.md): 60 pairs share 20 URLs in 18 heuristic source families, all connected; [temporal split diagnostics](https://hhak1.github.io/policy-event-tracker/audit.html).

- [Expanded speech corpus](SPEECH_INVENTORY.md): 216 retained from 240 selected document families, 3,380 paragraph locators, source extraction metadata and independent coding sheets; [corpus explorer](https://hhak1.github.io/policy-event-tracker/speech.html).

### V13: original-source statement annotation

[Statement research workspace](https://hhak1.github.io/policy-event-tracker/statements.html) · [Blinded annotation](https://hhak1.github.io/policy-event-tracker/statement-review.html) · [Protocol](STATEMENT_WORKBENCH.md).

The development-only pilot separates draft propositions, stance, speech acts, conditions and deadlines. Independent coding exports can be compared using the agreement CLI; AI-assisted drafts are never treated as independent human labels. The post-2023 reserve remains excluded.

### V14: Armenian-language political discourse and ML

[Armenian research lab](https://hhak1.github.io/policy-event-tracker/armenian-research.html) · [Codebook and model card](ARMENIAN_ML.md). A source-anchored 49-statement development pilot, actual original-language text experiments, four held-out split regimes, a target-only leakage diagnostic, fixed blinded review sheet and 525 unfilled discovery slots. This is exploratory draft-label replication, not validated accuracy. V13 remains intact; 2024+ evaluation reserve remains untouched.

## V16 research release
[Open the fiscal and crossed-context dashboard](https://hhak1.github.io/policy-event-tracker/fiscal-research.html?lang=en) · [Methods and measured results](V16_RESEARCH.md). 36 source-transcribed fiscal values, 13 documentary cases, and 76 controlled source/hypothesis examples; inspect model predictions and download an independent annotation template. Run `python fiscal_replay.py --db fiscal-demo.db` for the deterministic idempotent approval-date replay (not a Kafka/Spark execution).

## V17 evidence observatory
[Live Evidence Observatory](https://hhak1.github.io/policy-event-tracker/observatory.html?lang=en) · [Research notes and protocol](V17_RESEARCH.md). 18 narrow source-backed cases, 53 distinct source URLs across cases, 36 actual documentary retrieval records, source-date cutoff histories, legal wage values, reconciled official 2021 election turnout and an actual-case metadata retrieval experiment. The constructed language diagnostics are separated from documentary conclusions. All previous research workspaces remain available.

## V18 corpus atlas
[Explore the live Atlas](https://hhak1.github.io/policy-event-tracker/atlas.html?lang=en) · [Methodology and measured results](V18_RESEARCH.md). 10,937 actual archive editions, 6,190 language-neutral URL families, 20 bilingual lexical entity rules, 10 topic rules, interactive co-mention networks, longitudinal counts and denominator-aware rates, source drill-down and two language-specific unsupervised TF-IDF + NMF experiments. No full-text or causal relationship inference; all documentary case research remains available.

## V19 discourse lab
[Explore the live Discourse Lab](https://hhak1.github.io/policy-event-tracker/discourse.html?lang=en) · [Research protocol and measured results](V19_RESEARCH.md). 96 new pre-2024 families sampled, 81 retained article bodies, 1,300 paragraphs and 805 entity–sentence contexts. Bilingual cue/abstention diagnostics are linked to original source locators, not inferred stances. The chronological publication-genre experiment uses actual archive section labels and a genre-word masking control. A label-hidden review sheet is available for independent coding.

### Political observatory (public dashboard)

The root website is an evidence-led workspace with a common annual time window, two selectable actor/party comparison cards, election snapshots, draggable co-mention networks, statement-target balance, documentary replay and national socioeconomic indicators. Election results are shown as of the selected end year, while documentary outcomes use only evidence available by the end-year cutoff. The WDI charts use current data vintages by observation year (not historical releases).

Scorecards report transparent denominators: completed commitments / coded commitments (including unresolved commitments), supported claims / resolved claims, and aligned/refined/candidate-reversal counts among scope-comparable statement pairs. These are selected documentary samples, not comprehensive career ratings. Joint and institutional outcomes remain explicitly attributed to all documented actors; party outcomes are not inferred from leaders. Official-source mention shares describe visibility, not independent media tone. The independent media stance collection and human review remain separate future research.

The scheduled Pages workflow checks official PM and presidential listing pages daily (04:19 UTC), retains deduplicated recent metadata across builds via an artifact checkpoint, rebuilds the public graph, and requests WDI indicators. It keeps existing records and the last valid series on per-source refresh failures. The historical corpus and frozen ML/statement benchmarks remain unchanged. The website reports attempted refresh, retained new URLs, and successful listings; this is scheduled batch ingestion, not an always-on Kafka service. Run `python refresh_observatory.py dist/data/publications.json dist/data --offline` to test without external requests. For historical series the fallback values are from WDI DataBank's published rounded table and linked unemployment reproduction; each series links to the original indicator and retains null values. Sources and more detailed methods remain in the website's Research workspace.

The daily refresh also samples the published political/English Azatutyun RSS feeds and NEWS.am Armenian RSS feed (source/date/title metadata only), carrying accepted URLs forward. The Connections workspace compares exact headline mentions by outlet with links to the sampled publications. No target-level outlet sentiment is published until the text has been coded and validated.

### Leadership record and policy trajectories

The main overview now compares whole calendar years under Kocharyan (1999–2007), Sargsyan (2009–2017) and Pashinyan (2019 onward). Transition years 2008 and 2018 are not assigned to a single leader. A transparent weighted pairwise score compares mean annual real GDP growth, annualized unemployment reduction and annualized life-expectancy gain. A metric is admitted only when all eligible periods have at least three observations; the comparison score is undefined when only one period is eligible. Equal weights are the default, with user-adjustable weights; the displayed raw measures remain separate. This is a relative period-outcome index, not a causal estimate or an overall political-quality rating.

The bilingual policy record contains source-linked reviewed positions on specific issues, plus a non-comparable legal milestone. The stability rate measures the fraction of unchanged adjacent comparable observations by the same actor within the same issue and selected years. Counts, source links and explicit directions are displayed; the earlier statement matrix and commitment/claim ledger remain accessible. The humanitarian aggregate is shown only when its whole 2020–2023 period is selected, and the 2020–2023 security outcomes are documented separately. The Ajapnyak milestone tracker compares the published target with the subsequent documented project stage; the time gap is not a forecast of the actual completion date. Armstat annual goods exports by destination, including re-exports, are taken from the 2026 Statistical Yearbook (2023–2025).

The expanded passage experiment is independent of the stance ledger: a frozen stratified 168-edition, bilingual packet with 53 known-source queries, same retained candidate set for lexical and multilingual E5 methods. The run is not an end-to-end stance/contradiction classifier. Review candidate passages before adding any new political-direction codes. Run `python -m unittest discover -s tests -p test_website_leadership.py -v` for the index/validation tests.

Expanded experiment result (2026-12-19, [run 50477164234](https://github.com/HHAK1/policy-event-tracker/actions/runs/50477164234)): 159 / 168 editions retained (79 English, 80 Armenian), 3,061 paragraphs and 3,315 non-overlapping chunks. All 53 known-source queries per language were eligible. Character TF-IDF body retrieval reached Hit@5 47/53 English and 45/53 Armenian (MRR 0.695 / 0.627), against 18/53 in both languages for character title retrieval. Multilingual E5 body retrieval reached 36/53 and 35/53 (MRR 0.597 / 0.522). The complete validated audit and ranked source/paragraph locators are stored compressed in version control; the site verifies the packet, decompresses and publishes the JSON. These are source retrieval metrics, not general stance classification accuracy.

### Comparative socioeconomic outcomes

The administration comparison uses an official World Bank WDI bulk panel, covering 28 indicators, Armenia, all 14 other former Soviet republics, and the world aggregate (1998–2025). The original snapshot is compressed in `data/macro_panel.json.gz`; its retrieval method, date, and checksum are preserved. Run `python macro_panel.py <output.json>` to refresh and `python macro_panel.py verify <output.json>` to validate it. A monthly GitHub Actions job refreshes the panel and Pages publishes the latest verified artifact, retaining the archived snapshot as fallback.

Each annual oriented outcome is benchmarked against the same year's contemporaneous peer median (minimum 8 peers); no crisis years are removed. Nearby and global benchmarks are sensitivity checks. The index includes only indicators with at least three paired annual observations and 60% coverage in **each** eligible tenure. Nine measures form five equally weighted domains by default: income/productivity, employment, health, poverty and price stability. Scores are continuous: 50 + 50 tanh(mean paired gap / fixed native-unit scale); 50 denotes parity, not a grade. Users can inspect each indicator's raw value, matched gap and score, and alter domain weights. The chart preserves missingness. Contextual indicators, including aggregate GDP, trade, investment, migration and debt, remain visible without imposing an arbitrary welfare direction. 2008 and 2018 are transition years excluded from tenure summaries; the source data and annual chart retain them.

The regional comparison describes national outcomes, not a causal estimate of an individual leader's performance. Reviewed policy transitions, fiscal evidence, project delivery and legal milestones remain distinct and source-linked. National poverty rates are not combined across changing definitions; international poverty uses the harmonized WDI series. Source: https://databankfiles.worldbank.org/public/ddpext_download/WDI_CSV.zip

### Recurring-resolution voting decomposition

The [UN votes workspace](https://hhak1.github.io/policy-event-tracker/?lang=en#un-votes) now separates the raw relative voting-gap change into within-recurring-title, recurring-title mix, and unmatched-coverage components. Using the frozen UN roll-call data, Armenia's Russia-minus-France gap declined by 17.73 pp between 2008–17 and 2022–25; the within-family component is -5.04 pp across 89 recurring titles, while coverage differences account for a substantial residual. Compare country pairs and periods, inspect matched coverage, and drill down to actual ballots. This is a descriptive common-support decomposition, not an estimate of causal or ideological change. See [method and exact results](UN_AGENDA_RESEARCH.md).

### Geopolitical multiplex

[Geopolitics workspace](https://hhak1.github.io/policy-event-tracker/?lang=en#geopolitics) compares three distinct annual layers across 23 focal partner countries: Armenian-reported UN Comtrade merchandise imports/exports (18 years, 4,811 records), UN roll-call agreement (Cohen κ with at least 20 shared cast votes) and official headline country-name visibility. Interactive network, common-observation rank correlation, top-quintile overlap, scatterplot, baseline-change table, partner history and source drill-down. A separate 11-document milestone register keeps organizations and treaty stages distinct from quantitative edges. No composite diplomatic score or causal claims. [Methods and reproducible results](GEOPOLITICAL_RESEARCH.md).

[Regime Lab](https://hhak1.github.io/policy-event-tracker/?lang=en#regimes) compares descriptive single-change-point fits for stable trade and voting panels; 117-country annual greedy modularity communities use 3 edge/agenda specifications. A 22-title recurring-resolution subset provides an explicit sensitivity experiment; adjusted Rand and Armenia peer Jaccard expose unstable group assignments. Full candidate dates, peer histories, community heatmap, and source records are inspectable. [Protocol, findings and limitations](GEOPOLITICAL_REGIMES.md).

### Theory-led political economy and mechanism research

- [Political economy protocol](POLITICAL_ECONOMY.md): Hirschman-inspired exposure, fixed-agenda discordance, exact composition/vote decomposition, synthetic comparison diagnostics and causal design register.
- [Mechanism Lab protocol](GEOPOLITICAL_FORECAST.md): held-out ballot and edge forecasts, graph-null comparisons, latent preference model and directional panel screen.
- [Live Political Economy Lab](https://hhak1.github.io/policy-event-tracker/?lang=en#political-economy) · [Mechanism Lab](https://hhak1.github.io/policy-event-tracker/?lang=en#forecast).

- [Product-level trade dependence protocol](SECTOR_TRADE.md) · [Trade Dependence Lab](https://hhak1.github.io/policy-event-tracker/?lang=en#sector-trade): HS commodity composition decomposition, product–partner network and explicitly conditional replacement scenarios.
