# Political graph science: from headline co-occurrence to structural and legislative power

## Research questions

1. Which pairs of names occur together more often than expected once the structure of the publication archive is taken into account?
2. Which nodes connect the observed publication agenda, and how does its international attention profile change between periods?
3. Which parliamentary parties are pivotal under different decision thresholds, even when their seat shares differ greatly?

These are three distinct objects. An official headline association is neither an alliance nor a vote. The network is an observation of official communication, not of all Armenian society. Neither the association test nor the structural descriptors are personal accountability penalties.

## Data and frozen local run

The local reproducible snapshot has 6,190 publication families, 10,937 language editions and 45 explicit entity rules; 1,001 primary editions have at least two matched names. The latest local snapshot covers 2008–2026. A URL family is counted once; the Armenian edition is preferred where present, and English is used otherwise. Requiring names in the same edition avoids artificial edges created by merging translations. The bilingual audit uses the paired subset and reports the count in each language and in both, not agreement on a semantic interpretation. The website recomputes from the latest retained archive on each publication workflow. Counts can change after the next ingestion.

The predeclared windows are 2008–12 (early sparse archive), 2013–17, 2018–21, 2022–25, 2026 (partial), plus the complete archive. No window is selected according to its p-values. Office/language composition and archive coverage are displayed. The source archive is not a probability sample.

## Method 1: fractional projection and a stratified test

Let the bipartite incidence matrix B have a row for each primary publication family and a column for each registered entity. A family with k ≥ 2 names contributes 1 / choose(k, 2) to each unordered pair of its names. Thus a six-name headline does not contribute fifteen times as much network weight as a two-name headline. The observed pair count O_ij is the number of primary editions containing both entities. The fractional weight is used for descriptive graph topology, but integer counts are used for inference.

The null model conditions on strata defined by year, publishing office, URL publication category, primary-edition language, and number of entity names. Singleton and zero-name headlines cannot contribute pairs. For stratum s with N_s multi-name families and entity margins a_s, b_s, the pair overlap X_s follows Hypergeometric(N_s,a_s,b_s) under the pair-wise exchangeable-placement null. The expected total is sum_s a_s b_s / N_s. Convolve the exact per-stratum distributions to obtain the one-sided probability Pr(sum_s X_s ≥ O_ij). A stratum where the overlap is forced contributes no apparent association. This is a pair-wise conditional reference, not a simultaneous uniform fixed-degree randomization of the entire bipartite matrix; dependencies between labels and repeated publishing patterns can remain. Strong conditioning can reduce power.

For 45 entities, every 990 unordered pair enters each of six windows (5,940 tests in the frozen run), including absent pairs. Benjamini–Yekutieli adjusted q-values control false discovery rate under arbitrary test dependence **provided the individual null p-values are valid**. The prespecified exploratory threshold is q_BY ≤ 0.10, observed support ≥ 3 and observed > expected. BH values are retained in the data for comparison, but do not determine the backbone. No inference of truth, intent, or political cooperation is made. The inference is conditional on the specified archive model rather than a random sample of all politics.

### Frozen-snapshot interpretation

The 132 observed pairs in the full interval reduce to one supported edge: Putin–Russia (59 co-mentions against approximately 37.23 expected, ~1.58×). The 2013–17 subset contains the same supported pair; the other windows have no supported edges. This is mostly a name–country relationship and demonstrates why a dense projected graph must not be called a network of political alliances. In particular Sargsyan–Russia has 187 observed primary-family co-mentions against approximately 186.91 expected. High raw volume is very different from unusual association. At most eight source records per edge are retained in the result for fast evidence inspection.

## Method 2: topology and temporal comparisons

The descriptive network retains edges with ≥ 3 families. Its weights are fractional co-mention mass, and edge lengths are 1 / weight. Weighted betweenness uses Brandes' shortest-path algorithm, normalized over all pairs of other nodes, with disconnected pairs contributing zero. Greedy modularity maximization starts with singleton communities and merges the pair with the largest positive change in weighted Newman–Girvan modularity Q. Ties are deterministic; this is a heuristic local optimum, not identification of ideological factions.

k-core depth is obtained by repeatedly removing a current lowest-degree vertex, storing the running maximum degree at removal. A cut vertex increases the number of connected components after deletion. The weighted participation coefficient is 1 − sum_c (s_ic / s_i)^2, where s_ic is the node's strength toward community c. These are geometric descriptors, not legal or political influence. Inspect communities and edges rather than treating centrality as a policymaker rating.

Frozen run: the descriptive full graph has 31 vertices, 3 detected communities, Q ≈ 0.152, and Sargsyan has the largest weighted betweenness (≈0.848); for 2022–25 Pashinyan has the largest (≈0.992). The dominant officeholder's name frequently appears in the source office's own headlines. This is a strong reason to separate publication visibility from authority and actual actor relations.

For international attention, normalize total country/institution mentions across entity categories in each window and compute square-root Jensen–Shannon divergence in base 2 (distance 0 to 1). The 2018–21 to 2022–25 node-profile distance is ~0.313; the 2022–25 to partial 2026 distance is ~0.199. These distances are descriptive, with publication composition and name-rule coverage affecting them. A separate pair-topology distance uses the distribution of co-mention incidences between foreign entities; suppress it unless both windows have at least 30 incidences. This avoids ranking shifts from a handful of pairs. For example, 2013–17 has 222 incidences, but 2018–21 has only 19.

## Method 3: exact parliamentary voting power

The voting game is a weighted monotone threshold function on election-certified seat totals. Include only lists with positive seats. For selected quota q and coalition S, v(S)=1 when sum of seats in S ≥ q, and zero otherwise. Enumerate all subsets. A minimal winning coalition is winning but becomes losing upon removal of any member. A party is a veto player if every winning coalition includes it.

* Normalized Banzhaf index: count subsets of the other parties for which adding party i changes v from 0 to 1, then divide by the sum of all party swing counts.
* Shapley–Shubik index: for each swing subset of size s among n players, weight it by s!(n−s−1)!/n!, i.e., probability of being pivotal in a uniformly random party permutation.
* Seat share is displayed separately. Party voting is assumed cohesive, with no claims about coalition likelihood, party discipline or individual MP behavior. The game is a post-election seat snapshot, not current individual voting alignment. Ordinary bills under Constitution Art. 103 have attendance and votes-cast requirements; an absolute-majority quota is a scenario. The three-fifths and two-thirds thresholds apply only to specified decisions. See Arts. 103, 202, [official English Constitution](https://www.moj.am/storage/files/pages/pg_8457176429632_Constitution_ENG_FINAL.pdf).

### Verified puzzle from the 2026 seat register

At an absolute-majority or three-fifths quota (53 or 63 of 105 seats), the 64-seat Civil Contract list is the sole decisive party under these assumptions. At two-thirds (70), neither the 29-seat Strong Armenia list nor the 12-seat Armenia Alliance list wins without Civil Contract, but **either** can make Civil Contract's coalition winning. Both smaller lists therefore have Banzhaf power 20% each and Shapley–Shubik power 16.7% each; Civil Contract has 60% and 66.7% respectively. Both minimal winning combinations are shown. This is a genuine distinction between share of seats and combinatorial voting power. In the 2018 register My Step's 88 of 132 seats reaches two-thirds alone. In the 2017 register, Republican Party's 58 seats cannot do so without another grouping; the minimal combinations at quota 70 are RPA + Tsarukyan Alliance and RPA + Yelk + ARF.

## Reproduction

```bash
pip install -r requirements-atlas.txt
python graph_research.py dist/data/live-political-map.json dist/data/graph-research.json
python graph_research.py dist/data/live-political-map.json dist/data/graph-research.json --verify
node tests/test_graph_research.cjs
python -m unittest discover -s tests -p test_website_graph_research.py
```

The Python output includes the input archive fingerprint, fixed windows, every nonzero edge, exact p-values, adjusted q-values, support, descriptive metrics, bilingual counts, original URLs, international change data, and the election register. All zero-count tests are included in adjustment but omitted from the displayed edge list. GitHub Pages and the preview workflow rebuild and replay-verify the output after refresh. Browser coalition calculations use integer seat totals and exhaustively enumerate the small games.

## Literature and next research

- Tumminello et al. (2011), *Statistically validated networks in bipartite complex systems*, PLOS ONE, [DOI 10.1371/journal.pone.0017994](https://doi.org/10.1371/journal.pone.0017994).
- Neal (2014), *The backbone of bipartite projections*, Social Networks, [DOI 10.1016/j.socnet.2014.06.001](https://doi.org/10.1016/j.socnet.2014.06.001).
- Neal et al. (2021), *Comparing alternatives to the fixed degree sequence model for extracting the backbone of bipartite projections*, Scientific Reports, [article](https://www.nature.com/articles/s41598-021-03238-3).
- Brandes (2001), *A faster algorithm for betweenness centrality*, Journal of Mathematical Sociology, [DOI 10.1080/0022250X.2001.9990249](https://doi.org/10.1080/0022250X.2001.9990249).
- Shapley and Shubik (1954), *A method for evaluating the distribution of power in a committee system*, APSR, [article](https://www.cambridge.org/core/journals/american-political-science-review/article/abs/method-for-evaluating-the-distribution-of-power-in-a-committee-system/5C4948A19BD4138D855EDA0536496BCE).

Next: independent news and parliamentary roll-call votes to construct a multiplex typed network; same-source deduplication and validated NER/stance with reviewed labels; compare exact pair-wise reference to a full fixed-degree Curveball null; evaluate stability using source-family bootstrap and predeclared holdout periods; assess coalition power against actual ballots. Do not combine weak headline edges with signed stance or institutional relations.
