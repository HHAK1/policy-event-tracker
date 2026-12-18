# Armenia Policy Watch V17 — Evidence Observatory

## Scientific scope

The observatory publishes selected documented statements, institutional targets and outcomes. It is not representative and does not infer deception, intent, ideology, responsibility or causal performance of political figures. Case coding, source paraphrases and the relevance proxy are single-researcher / AI-assisted and not independently adjudicated. No hypothetical cases are counted as documentary evidence. The 2024+ reserve for independent Armenian speech-model evaluation is unchanged; dated documentary cases from later years are separate from that reserve.

## Five new cases

| Case | Anchor | Outcome or limit |
|---|---|---|
| Serzh Sargsyan's conditional premiership position | [2014-04-10 presidential statement](https://www.president.am/en/press-release/item/2014/04/10/President-Serzh-Sargsyan-meeting-Commission-on-Constitutional-reforms/) | [2018-04-17 appointment decree NH-263-A](https://president.am/en/decrees/item/4498/) documents departure after parliamentary reform; not intent at time of statement. |
| June 2021 early election | [2021-03-18 announcement](https://www.primeminister.am/en/press-release/item/2021/03/18/Nikol-Pashinyan-Gagik-Tsarukyan/) | [2021-05-10 decree](https://www.president.am/en/decrees/item/5249/) and [Constitutional Court decision](https://www.arlis.am/hy/acts/154581/print/act) record the date. [ODIHR observation](https://odihr.osce.org/odihr/elections/490364) supplies separate quality context. |
| Scheduled April 2020 referendum | [2020-02-09 presidential announcement](https://www.president.am/en/press-release/item/2020/02/09/Announcement-/) | [Venice Commission CDL-AD(2020)016](https://docs-venice.coe.int/api/Document?pdffile=CDL-AD%282020%29016-e#page=7) §23 records postponement due to COVID emergency. This was an assigned scheduling function, not personal pledge. |
| 68,000 AMD minimum wage | [2019-06-27 cabinet proposal](https://www.primeminister.am/en/press-release/item/2019/06/27/Cabinet-meeting/) | [HO-223-N](https://arlis.am/hy/acts/136979), Articles 1 and 3, 2020-01-01 commencement. |
| 75,000 AMD minimum wage | [2022-11-15 deputy minister's proposal](https://old.parliament.am/news.php?NewsID=17661&cat_id=2&day=15&lang=arm&month=11&view=print&year=2022) | [HO-501-N](https://www.arlis.am/en/acts/172110), Articles 1 and 5, relevant provisions 2023-01-01 commencement. |

Cases span procedural, economic, legal and diplomatic commitments. The earlier 13-case register remains intact. The commitment category includes institutional targets/proposals, not just personal promises, and is labeled accordingly. Evidence notes preserve source/date/role and narrowly scoped criteria. The five new cases are not silently inserted into the independently unreviewed 49-statement speech ML dataset.

## Two clocks, and legal effect

Each case has a statement date, anchor-document date, historical observation cutoff, and each evidence record has a document date and optionally an event/effective date. A historical display is capped at the case's own cutoff. For ordinary evidence both dates must be no later than cutoff; unknown event dates are not imputed. An operative legal source with explicit prospective effective date can be shown at publication as **pending legal effect**, then counts toward statutory completion at the effective date. It does not prove implementation/compliance. Prior source dates are coded historical dates, not authenticated ingestion timestamps or comprehensive real-time availability. Final interpretive notes are hidden in interim views.

## Actual-source retrieval audit

36 unique evidence URLs from 18 cases. The query is the case's English statement paraphrase. Candidate features are source publisher, hand-coded source locator(s), and URL path; no evidence summary/outcome label or full source passage is used. Non-context links become the relevance proxy. A URL may be relevant to other cases; unlinked does not mean irrelevant. Shared URLs are deduplicated and a conflicting coded date uses the latest conservatively. Fixed unsupervised BM25 (k1=1.2, b=.75), cosine character trigram TF-IDF (smooth IDF), and descending source date; deterministic URL hash tie breaker. IDF recomputed over eligible documents. 18 queries are evaluated twice, against their own case cutoff and against common 2026-12-18 archive cutoff. These dates are retrospective and not a prospective retrieval test. No neural or synthetic data is used for this experiment.

| Protocol | Ranker | Mean Recall@3 | Mean Recall@5 | MRR |
|---|---|---:|---:|---:|
| Case cutoff | BM25 | .556 | .611 | .514 |
| Case cutoff | char TF-IDF | .472 | .611 | .466 |
| Case cutoff | recency | .778 | .861 | .742 |
| Shared cutoff | BM25 | .472 | .556 | .519 |
| Shared cutoff | char TF-IDF | .472 | .528 | .442 |
| Shared cutoff | recency | .083 | .139 | .146 |

The strong case-specific recency performance is partly induced by the outcome-aware choice of a case's end date. The common-cutoff contrast exposes this bias. Neither experiment establishes general evidence search accuracy. BM25 is useful as a simple baseline, but ranking only curated metadata is a constrained task. Relevance is provisional, small n, potentially dependent across cases. No causal inference or significance tests. All ranks, source URLs, dates, candidate counts and query metrics are exported in observatory.json.

## Actual political-economic and election measurements

2020 statutory nominal wage floor: 55,000 -> 68,000 AMD (+23.6364%). 2023: 68,000 -> 75,000 (+10.2941%). The legal amendments specify the dates, not realized salary or purchasing power. V16 official annual revenue comparisons remain separated by original vs revised plan.

[Central Electoral Commission official 2021 voting results, p. 1](https://res.elections.am/images/doc/reg20.06.21v_en.pdf#page=1): 2,595,512 registered electors; 1,281,997 voting participants; 49.3928% turnout. The 11 geographic rows and separate electronic-vote row reconcile exactly to both national counts. Publication date not coded; election date known. Electronic voting included in total, not a geographical region. Participation is not preference, individual political affiliation, or a causal judgment.

## Website, safeguards and reproducibility

The bilingual Observatory compares source-backed case histories with actual quantitative series, source-coverage graphs, the new real-case retrieval experiment, and original-source stance-pilot metrics. The constructed V15–V16 contrast hypotheses and earlier hypothetical multilingual experiment remain explicitly separated as research diagnostics, not political evidence. No actor rankings. Coverage counts refer to distinct datasets and are not additive.

Run `python build_site.py` and `python -m http.server 8000 --directory dist`. Open observatory.html. The build revalidates the older frozen artifacts, compiles all case histories, computes the actual-case retrieval benchmark, checks CEC totals, replays the fiscal dataset in a clean temporary SQLite database (40 input messages including 4 repeats, 36 unique records, 0/12/24/36 at four approval-date cutoffs), and exports data/observatory.json. `python -m unittest discover -s tests -p 'test_website*.py'` tests no future evidence, legal dates, actual metadata pool/ranks, counts, source hashes and pages. This is a static GitHub Pages snapshot; V16's SQLite replay is unchanged and no new live Kafka/Spark execution is claimed. Existing repository histories and experimental pages are preserved.

Next: independent bilingual labels, broader preregistered case sampling, actual source full-text retrieval with frozen publication timestamps and source-disjoint evaluation. Do not rank political actors from this selected register.
