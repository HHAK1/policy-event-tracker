# Geopolitical Regime Lab — exploratory network change, 2008–2025

[Interactive release](https://hhak1.github.io/policy-event-tracker/?lang=en#regimes) · [Underlying geopolitical multiplex](GEOPOLITICAL_RESEARCH.md) · [UN voting protocol](UN_VOTE_RESEARCH.md)

## Research question

Do changes in Armenia's trade exposures coincide with changes in its observed
UN voting relationships? Can we distinguish meaningful-looking changes from
sensitivity to resolution mix and network construction? These are descriptive
research designs, not structural-break hypothesis tests, alliance estimates or
causal attribution.

### Source, common samples and denominators

- **UN General Assembly recorded decisions:** the Dag Hammarskjöld Library's
  [version 6 dataset](https://digitallibrary.un.org/record/4060887), retained in
  `data/un_votes.json.gz`. Calendar years 2008–2025; 2026 excluded as incomplete.
  The vote categories are yes, no and abstain. Non-votes and absent members are
  excluded pairwise, never treated as abstentions.
- **Stable ballot subset:** normalize resolution *titles* by Unicode NFKC,
  casefold and whitespace; require a title to appear exactly once in **every**
  year 2008–2025. This yields 22 titles × 18 years = 396 observed resolutions.
  It avoids altering the title mix, and every title is equally represented.
  It does not guarantee text/institutional context is unchanged, and
  disproportionately covers recurring topics such as disarmament and Middle East.
  It is not representative of the whole UN agenda. The website links every
  selected title-year ballot to its UN record.
- **117-country stable network cohort:** cast at least 80% of ballots in
  every one of the 18 calendar years **in each** of the broad and recurring
  samples. This is a retrospective, survival/coverage-selected set, not all UN
  members, and unsuitable for real-time forecasts. Country codes outside this
  cohort are shown as excluded, not disaligned. Community comparisons use exactly
  the same nodes in every year and mode.
- **Trade:** Armenia-reported [UN Comtrade](https://comtrade.un.org/en/api-docs)
  HS TOTAL exports plus imports in current USD, 2008–2025. Among the 23 a priori
  focal partners in the multiplex, 22 have both reported flow rows for every
  year. Azerbaijan is omitted as a standalone feature because missing is not
  zero. Each share uses the World total, then the residual 1 − sum of these 22
  shares is grouped as "all other trade." The 23 components sum to one; the
  residual is not a country and can contain trade with omitted partners. This
  is merchandise turnover, including re-exports, not national value added or
  dependence on supply chains.
- **Voting change-point panel:** all 23 focal partner pairs happen to have
  defined Armenia-to-partner κ across all years in both designs. These are
  separate from the network cohort, because this panel requires pairwise
  eligibility rather than 80% participation across all years. The two voting
  screens use exactly the same 23 partners and the same κ units.

## 1. Community experiment

For two countries i,j, among common cast ballots n, calculate nominal Cohen κ:

`κ = (p_obs − p_exp) / (1 − p_exp)`, where `p_exp = Σ_v p_iv p_jv`.
Margins are calculated on the same pairwise complete ballots; undefined if
chance agreement equals 1. Require n ≥ 20 for the all-ballot experiment and
n ≥ 15 for the small recurring-title experiment. All three graph designs omit
nonpositive and undefined weights; the stricter variant additionally omits
weights ≤ 0.15. Retained weights are original positive κ, not threshold-subtracted.
Isolates remain nodes. A lack of a positive edge is not evidence of hostility.

Optimize weighted Newman–Girvan modularity by deterministic greedy
agglomeration from singleton groups. With weighted adjacency W, weighted
degree d, and total S = Σ_i d_i, the modularity of a partition g is

`Q = Σ_ij (W_ij/S − d_i d_j/S²) I[g_i = g_j]`.

Each iteration merges the two groups with the largest positive modularity
gain. Ties use fixed lexicographic country-code order; stop when no positive
gain remains. This is a local greedy heuristic, not a proof of globally
optimal modularity; community sizes/identifiers are not directly comparable
across years. No modularity significance test. All graph community labels
are recomputed per year and construction, never fixed by political geography.

Compare partitions with adjusted Rand index (ARI), a label-invariant
pair-counting measure corrected for chance. For Armenia's own community
compare other-member sets via Jaccard overlap = intersection/union
(empty/empty is defined as 1). Do not use global ARI alone: an individual
country can switch communities even when most nodes do not.

### Illustrative 2025 result

| Graph design | Groups | Q | Armenia's other group members |
|---|---:|---:|---:|
| All ballots, κ > 0 | 4 | 0.4643 | 49 |
| All ballots, κ > .15 | 5 | 0.4891 | 47 |
| 22 recurring titles, κ > 0 | 11 | 0.4557 | 53 |

Broad/strict Armenia peer overlap = 95.92%; broad/recurring peer overlap =
0.99% (one shared peer out of 101). Yet broad/recurring global ARI = 0.7840.
The broad partition places Armenia with France and the US but not Russia;
the recurring-title partition does not reproduce that same peer group. This
is a warning about individual-node cluster instability and agenda selection,
not evidence of an actual alliance switch. The small fixed-title agenda is a
sensitivity contrast, not the "correct" classification.

## 2. Temporal change experiment

Let x_t be the vector of trade shares or country-pair κ for year t; for voting
the broad and recurring panels use the same countries. No rescaling by each
feature's variance: equal κ units are compared directly; trade shares are in
the same fraction units. There is no cross-layer composite.

For each eligible candidate year τ, compute its two-mean residual sum of
squares, `SSE(τ) = Σ_{t<τ} ||x_t − μ_pre||² + Σ_{t≥τ} ||x_t − μ_post||²`.
Compare with the one-mean SSE; fit improvement is `1 − SSE(τ)/SSE_null`.
Select the largest improvement (earliest on numerical tie). τ marks the
first year of the second segment. Main specification requires four years on
each side. Sensitivity uses minima of 3 and 5, omits the unusually large 2025
roll-call year (minimum 4), and separately restricts to 2014–2025 (minimum 3).
These are in-sample descriptive candidates. Any split reduces in-sample
error; the improvement is not a p-value. Serial correlation, endogenous
agenda, multiple candidates, and short panels prevent inference from this
procedure. The underlying data may be revised.

Adjacent-year movement for trade = ½ Σ_c |share_t,c − share_(t−1),c|
(total variation); for voting = sqrt(mean_c(Δκ²)), in raw κ units. The two
metrics are dimensionally different. Full annual values, candidate fits,
pre/post means, and every feature delta are downloadable.

### Results (descriptive, rounded)

| Specification | Trade | All ballots | Recurring titles |
|---|---:|---:|---:|
| Minimum 3 | 2022 | 2011 | 2011 |
| Minimum 4 | 2022 | 2012 | 2012 |
| Minimum 5 | 2021 | 2021 | 2013 |
| Omit 2025, min 4 | 2020 | 2012 | 2012 |
| 2014–2025, min 3 | 2022 | 2021 | 2023 |

Main fit improvements: trade 58.93%, all-ballot κ 22.80%, recurring κ
45.06%. The trade estimate shifts to 2020 without 2025, so 2022 is **not**
a robust exact break date. The vote screens both locate an early split near
the left edge of the sample, but wider min-5 windows disagree and no
causal explanation is identified. The truncated post-2014 window produces
different voting dates across agendas. The strongest adjacent trade movement
is 2024→2025 (total variation 13.15%); the strongest voting movement is
2010→2011 in both screens (RMS Δκ 0.105 and 0.173). These are not country
health, diplomatic success, or political quality scores.

The main trade segment fit shows Russia 25.37% (2008–2021 mean) → 37.77%
(2022–2025 mean), UAE 1.49% → 10.78%. Underlying trade shifts may include
price changes, trade diversion, re-exports and changing flows. Do not equate
them to policy intent. The UI lists all 23 trade categories, and all 23 voting
partners with changes in κ rather than a hand-picked narrative.

## Literature and boundary

- Clauset, Newman & Moore (2004), *Finding community structure in very large
  networks*, Physical Review E, DOI [10.1103/PhysRevE.70.066111](https://doi.org/10.1103/PhysRevE.70.066111).
  Our implementation is a simple deterministic dense greedy modularity
  agglomeration inspired by the objective, not their scalable heap algorithm.
- Bailey, Strezhnev & Voeten (2017), *Estimating Dynamic State Preferences
  from United Nations Voting Data*, JCR, DOI
  [10.1177/0022002715595700](https://doi.org/10.1177/0022002715595700).
  Their dynamic ordinal model addresses agenda variation. We do not implement
  or claim their latent ideal-point estimator.
- Bai & Perron (1998), *Estimating and Testing Linear Models with Multiple
  Structural Changes*, Econometrica 66(1), 47–78,
  [paper](https://www.columbia.edu/~jb3064/papers/1998_Estimating_and_testing_linear_models_with_multiple_structural_changes.pdf).
  Motivates objective candidate-date search; our one-split vector-mean screen
  is not their formal multiple-break model or test.

## Reproduction

```bash
pip install numpy
python geopolitical_regimes.py
python geopolitical_regimes.py --verify
python -m unittest discover -s tests -p test_website_geopolitical_regimes.py -v
python build_site.py
```

The frozen gzip stores exact input file SHA-256 hashes, every annual community
partition, valid-pair / edge counts, all Armenia-to-cohort kappas and shared
ballot denominators, title-year record IDs, change candidate scores, and both
complete annual partner panels. If source inputs change, build validation
rejects stale output until regenerated. No external API or paid runtime.
