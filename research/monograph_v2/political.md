# Study IX: international political networks, agenda composition and institutional power

## Why this belongs in the book

The broader political economy project started as a source-linked political event and news tracker. It has produced graph-science experiments, diplomatic voting metrics, change-point diagnostics, predictive tests and parliamentary coalition calculations. The initial master manuscript summarized some of these in its political-association chapter, but the results deserve a distinct paper. Commercial networks, publication visibility, issue-specific voting alignment and actual institutional authority are different objects. A useful political framework should validate each separately before testing whether economic constraints influence decisions.

Bailey, Strezhnev and Voeten (2017) propose a dynamic ideal-point measurement approach based on UN voting. Our descriptive nominal agreement and recurring-title analysis has a different aim: transparent contrasts under changes in recorded agenda and cast participation. A fixed title may have changing text; a common issue sample can be select and an observed vote need not reveal the preference that would emerge in a different bargaining situation. The political graph measures public communications or roll calls, not secret intentions.

## Recurring agenda and decomposition

Using only jointly cast ballots, define the relative agreement with comparator A versus B as the difference between indicators that Armenia votes the same as A and as B. Partition ballots into exact normalized recurring-title families supported in both periods; let $w_f$ denote weights within matched support and $g_f$ the family score. The full gap change is the sum of a symmetric within-family voting component, a changing recurring-frequency component, and the change in the difference between full and matched coverage. This is exact conditional on the title and participation rules and does not identify a causal preference shift.

| Russia relative to France | Full gap change | Within title | Matched mix | Outside coverage |
|:--|--:|--:|--:|--:|
| 2008–17 to 2018–21 | -4.90 pp | -1.22 | +4.39 | -8.06 |
| 2018–21 to 2022–25 | -12.83 pp | -3.18 | +1.26 | -10.91 |
| 2008–17 to 2022–25 | -17.73 pp | -5.04 | +1.17 | -13.86 |

The full last contrast narrows from +18.88 to +1.15 percentage points, but the recurring-title gap remains +18.80 pp at the end of the matched comparison. Matched coverage drops from 73.60% to 53.67%. The large outside-coverage term is not a pure agenda effect: it also reflects cast participation and unmatched support. The apparent alignment change therefore cannot simply be interpreted as a causally induced ideological shift. Equal-family weighting gives -5.02 pp, supporting the description of the within-title change only. Source: UN_AGENDA_RESEARCH.md, frozen UN v6 extract.

## Graph topology and regime diagnostics

The regime lab selects 117 countries with adequate cast coverage on the broad and 22 recurring-title samples over 2008–25. The graph is weighted by positive nominal Cohen kappa, calculated on pairwise common ballots. Greedy modularity is a partition heuristic, not a significance test. Thresholds, isolates and fixed coverage affect the result.

| 2025 construction | Communities | Modularity | Armenia's other group members |
|:--|--:|--:|--:|
| Broad, positive kappa | 4 | .4643 | 49 |
| Broad, kappa above .15 | 5 | .4891 | 47 |
| 22 recurring titles | 11 | .4557 | 53 |

Broad/strict Armenia peer overlap is 95.92%; broad/recurring overlap is only .99%, although the global adjusted Rand index is .7840. A globally stable partition can conceal instability at the focal country. The trade-composition and voting-segment diagnostics likewise depend on window. In the main four-year minimum two-mean fit, trade selects 2022 (58.93% in-sample fit improvement), broad voting 2012 (22.80%) and recurring voting 2012 (45.06%); removing 2025 shifts the trade candidate to 2020. These are fitted candidates, not p-values or confirmed regime breaks. Source: GEOPOLITICAL_REGIMES.md.

## Out-of-time forecasting: positive and negative graph results

The forecast lab uses 1,404 observed Armenia yes/no/abstain ballots in 2010–25, of which 519 are in 2021–25. Features use lagged votes, historic titles, lagged trade and headline similarity; no current-year peer vote or target label enters the feature set. The test period is chronological but was explored during model development. Revised data vintages mean this is not a verified historical real-time forecast.

| Ballot prediction model | 2021–25 log loss |
|:--|--:|
| Previous own prior | .629832 |
| Exact-title history | .259714 |
| Historical lexical retrieval | .253067 |
| Logistic text | .303395 |
| Logistic graph | .323190 |
| Boosted text | .257681 |
| Boosted uniform peer | .293308 |
| Boosted graph | .212907 |
| Boosted graph and trade | .210043 |
| Boosted graph, trade and headlines | .203903 |

Full model accuracy is 93.06%, macro-F1 .8786 and Brier .1087, with only eight observed No votes. The stronger exact-title accuracy of 94.2% is a reminder that probabilistic calibration and classification accuracy measure different things. On 157 novel titles, the graph+trade model achieves .39955 loss compared with .48559 for boosted text; adding headlines worsens the novel-title loss to .41143. For edge forecasts of Armenian pairwise voting kappa (815 held-out dyads), own-history ridge RMSE .0745 beats the graph ridge .0764 and boosted graph .0773. For narrow recurring-title latent preferences, Armenia's exact-title baseline (.0607 loss) strongly beats dynamic factor (.3676) and graph diffusion (.3881). This mix of outcomes rejects the blanket assumption that graph complexity guarantees predictive advantage.

The 22-partner directional panel finds a matched-agenda trade-to-vote association of +.0243 kappa per 10 percentage points of trade share (unadjusted p=.0215, Holm p=.0861); broad agenda p=.7847. Pre-2022 matched p=.3723 and leave-Russia-out covariance invalid. This is not established causal leverage, especially given simultaneous economic and political shocks. A credible mechanism study needs independently dated changes in economic outside options, issue-specific bargaining evidence, comparison cases and allowance for interference. Source: GEOPOLITICAL_FORECAST.md.

## Publication visibility, retrieval and actual voting power

The headline projection experiment uses a stratified, fractional co-mention graph; its frozen full graph has 31 vertices, three communities, modularity about .152. The centrality of the dominant officeholder in the office's own publications is a publication process artifact as much as a relational signal. Sargsyan's full graph betweenness is approximately .848; Pashinyan's in 2022–25 is approximately .992. Source coverage and entity naming rules influence these measures. An edge is not an alliance. Foreign node-profile Jensen-Shannon distance from 2018–21 to 2022–25 is .313; a small pair-incidence sample in 2018–21 makes topology comparisons unreliable. Source: GRAPH_RESEARCH.md.

A different kind of graph problem has a precise institutional game: the 2026 archived seat register contains 64 Civil Contract, 29 Strong Armenia and 12 Armenia Alliance seats, totaling 105. At the specified quota of 70 (two-thirds), the minimal winning coalitions are Civil Contract plus either smaller list. Under cohesive parties and equiprobable subsets/permutations, exact normalized Banzhaf indices are 60%, 20%, 20%; Shapley-Shubik 66.7%, 16.7%, 16.7%. Although seat shares differ sharply for the smaller lists, their pivotal power is equal in this specific game. At absolute-majority or three-fifths quotas Civil Contract is the sole decisive player. Quorum, votes-cast rules and issue-specific constitutional thresholds matter; this is a scenario from an archived register, not actual observed discipline or a new legal assessment. Source: GRAPH_RESEARCH.md; cited constitutional provisions.

The multilingual evidence tracker provides a methodological contribution relevant to institutional research. A matched full-text known-source retrieval experiment retained 82/90 requested editions and tested 46 eligible English and 44 Armenian paraphrase queries. Body character TF-IDF achieved Hit@5 44/46 (English) and 42/44 (Armenian) versus 39/46 and 34/44 for body E5-small. MRR was .820 and .763 versus .691 and .642. This measures known-source recovery in a matched packet, not independently labeled broad relevance or a general superiority of sparse retrieval. The independent review fields remain unfilled. Source: V21_RESEARCH.md, archived workflow artifact. It is an evidence-management tool for verifying policy promises, legal dates and source provenance, not a validated measure of political performance.

## 2024–25 composition sensitivity beyond the main BACI window

The project also has updated Armenia-reported UN Comtrade annual evidence. It is a different panel, reporting source and unit of analysis from the harmonized BACI 2012–23 complexity series; it cannot be concatenated without source reconciliation. It nevertheless adds an important example: in 2024 Russia supplied 54.99% of gross imports, but 23.80% when HS71 is removed. Russia received 23.99% of gross exports, compared to 54.73% without HS71. In 2025 the corresponding rates were 36.74/22.69% and 34.97/50.34%. Chapter 71 in 2024 changed the direction of the aggregate reading on imports versus exports. The exact midpoint decomposition attributes 14.54 percentage points of the 19.89 pp 2023–24 import share increase to product mix, while exports' -17.21 pp change comprises -11.70 mix and -5.51 within groups. These are not domestic-origin measures. They demonstrate that observed political dependency is sensitive to what merchandise is counted and why. Source: SECTOR_TRADE.md.

For Paper IX, the main contribution is not to predict political choices from trade totals. It is to distinguish three measurable layers, with three validation strategies: political visibility against source and entity coverage, alignment against matched agenda and holdout behavior, and formal power against actual institutional rules and observed votes. Later, with independently recorded bargaining episodes, we can ask whether outside-option changes affect specific feasible policy decisions. This is a challenging causal design; prediction and formal coalition power do not answer it. The political network paper can stand as a methodology and measurement study even if the causal application fails.

\newpage

# Integrated execution and publication gates

## The next work, in a feasible order

| Priority | Work package | Available now | Next new input | Completion gate |
|:--|:--|:--|:--|:--|
| 1 | Paper II measurement | Fixed scores, overlap, decomposition, thresholds | Independent origin/VA validation, source revisions | Complete clean-checkout replay; compare origin-aware benchmark |
| 2 | Paper III legal design | GSP schedules and dated candidate restriction pilots | Original legal headings, CN8/HS revision bridge, monthly quantity and reporting | Correct treatment scope; direct effect and preregistered placebos |
| 3 | Paper IV domestic response | UNIDO, industrial indices, matched panels | Verified real outcome series, employment/establishment universe | Report common sample, independent outcomes, power and pretrend sensitivity |
| 4 | Paper V persistence | Annual link cohorts, entry/exit accounting | Comparable later years, actual opportunity reversal | Separate cohort selection from causal retention; explicit censoring |
| 5 | Paper VI supplier graph | Trade and product networks, topology benchmarks | Authorized, pre-shock buyer–supplier or input-output records | Validate edges; benchmark against non-graph models; separate direct/indirect |
| 6 | Paper VII institutional conversion | External legal settings and qualitative mechanism candidates | Verified reform rule or partner-approved pilot | Freeze assignment, outcomes and comparison before evaluation |
| 7 | Paper VIII robust frontier | Existing capacity and flow experiments | Independent VA ranges, essential demand, bottleneck and adjustment costs | Backtest feasibility; disclose value weights and uncertainty |
| 8 | Paper IX political layers | Vote, retrieval, network and coalition evidence | Independent parliamentary votes, documented bargaining episodes | Validate source coverage; distinct predictive and institutional hypotheses |
| 9 | Paper X industrial policy | Existing sector cases and additionality bounds | Field access, programme costs, counterfactual or randomized design | Incremental net local benefits, not gross post-policy revenue |
| 10 | Paper I synthesis | The master monograph and all study protocols | Results from the above independent tests | Follow evidence strength; reconcile shared samples and avoid duplicate claims |

Immediate computational work can proceed with the first two derived-data exercises, comparative historical trade and the current source audits. Data acquisition in parallel is needed for firm-level origin, quantities, official activity mapping, real manufacturing activity, firm survival and supplier records. The project already possesses a considerable retrospective archive; obtaining different measurements matters more than simply adding more observations of the same gross trade outcome. Data-provider permission and confidentiality govern access and redistribution even when outputs may be published. The replication package should retain source references, checksums and scripts rather than credentials or restricted raw files.

The next version of this book should add a one-page study contract per completed analysis: population, treatment/exposure, outcome, horizon, estimand, comparison, identifying assumptions, pre-specified tests, sample coverage, uncertainty, source vintage and exact commit. Use a register for all departures from the contract. A research project can fail an estimator but succeed in revealing an important measurement problem. If the data are insufficient, end at the last defensible rung of the claim ladder. The policy implications are provisional until an independent validation of local capacity and cost is obtained.

