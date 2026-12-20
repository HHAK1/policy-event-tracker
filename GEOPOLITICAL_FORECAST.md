# Geopolitical Mechanism Lab — predictive research protocol

The lab asks whether lagged voting-network structure, trade and official communication contain information beyond resolution-title memory, not whether one country caused another's vote.

## Data and temporal setup
- United Nations General Assembly [record 4060887](https://digitallibrary.un.org/record/4060887), frozen source and exact vote record IDs. 1,404 Armenia Y/N/A votes in 2010–2025 (885 through 2020, 519 in 2021–25); non-cast is excluded. Validation 2018–20 (train 591, validation 294). Revised historical sources, not point-in-time release vintages.
- Target resolution title and symbol/agenda metadata assumed known. No current-year vote label or peer vote enters features. Four previous calendar years' titles form the word/character TF-IDF vocabulary. Exact-title, similarity-weighted nearest retrieval and prior-year own-vote features. The supervised estimator fits exclusively on pre-cutoff years; features update after each prior year has been observed.
- Lagged signed nominal Cohen κ graph; ≥20 shared ballots, eligible peers cast ≥80% of prior-year ballots. Positive/negative separately normalized; positive two-hop aggregation excludes Armenia from intermediates. Uniform fallback if weight mass zero. Feature graph aggregation is fixed, not a fitted GNN. See [Kipf & Welling](https://doi.org/10.48550/arXiv.1609.02907) for a related graph-learning motivation.
- Trade at t−2: Armenia-reported import + export values only where both flows observed, normalized among graph peers; coverage and missing peer count included, missing is not actual zero flow. Official English PM/president headlines from available archive 2008–25 (4,241 URL-family-deduplicated date/office/title/source rows), use t−1 similarity only, uneven archive coverage. No full article or stance inferred. Frozen snapshot source hash retained.
- Logistic and histogram gradient-boosted classifiers; class-probabilities order Y,N,A, fixed label macro-F1 and Brier. Identical sample for ablations. Null: 32 deterministic annual permutations of country labels on graph weights, refit same classifier, compare holdout. This is a comparator distribution, not an inferential randomization test. No causal claims. Models designed/explored on this archive; test is chronological, not an untouched independent replication.

## Ballot results — 2021–25
| Model | Log loss | Interpretation |
|---|---:|---|
| Previous own prior | 0.629832 | marginal class prior |
| Exact-title | 0.259714 | strongest accuracy 94.2% |
| Historical lexical retrieval | 0.253067 | strong baseline |
| Logistic text | 0.303395 | linear baseline |
| Logistic graph | 0.323190 | graph harms in this model |
| Boosted text | 0.257681 | nonlinear baseline |
| Boosted uniform peer | 0.293308 | aggregation without topology |
| Boosted graph | 0.212907 | real signed network |
| Boosted graph+trade | 0.210043 | lagged economic layer |
| Boosted graph+trade+headline | 0.203903 | 20.9% lower loss vs boosted text |

Full model accuracy 93.06%, macro-F1 0.8786, Brier 0.1087; observed 391 Y, 8 N, 120 A. Confusion rows actual Y/N/A = [372,0,19], [1,7,0], [14,2,104]. 32 shuffled boosted graph benchmark median loss 0.291677; real graph outperformed all, while logistic graph beat 25/32 but lost to logistic text. Novel titles (no normalized exact title in earlier retained years): n=157; boosted text 0.48559, boosted graph 0.41465, graph+trade 0.39955, full 0.41143. Headline similarity improves overall log loss but not novel titles. Real-world new agenda shifts and only eight No votes limit generalization. No contemporaneous voting forecast is being published.

## Edge forecast
Forecast next-year pairwise Armenian voting κ from lagged values, own history and third-party graph (excluding ARM), valid 815 heldout country-year dyads 2021–25. Persistence RMSE .0870, own history ridge .0745, ridge with graph .0764, boosted graph .0773. Graph structure does not improve the simpler own-history model; include negative result.

## Dynamic preference model
Inspired by agenda-adjusted dynamic state preferences, [Bailey et al.](https://doi.org/10.1177/0022002715595700), but a different nominal multinomial two-dimensional factorization rather than their ordinal ideal point. Select 28 recurring exact titles and 166 eligible countries from training-only 2008–2020. State vector x[t,c], fixed learned item loadings, L2 state/item and temporal difference penalties, two deterministic optimization starts. Forecast using previous-year state; compare 25% weighted prior graph peer diffusion; update states after year observed without refit of items. Map is descriptive post-observation, training-only PCA rotation in arbitrary units: not a named ideological axis. Train 58,586 votes; holdout 19,341 votes, ARM 121 votes. All-country loss: exact-title memory .1501, dynamic factor .2116, graph-diffused .2198. ARM memory .0607, 100% accuracy on this narrow recurring-title sample; latent .3676, graph .3881. No superiority of latent graph model.

## Directional panel screen
22 fixed partner rows ×16 years =352, lagged first changes, partner and year FE and own lag. Two-way cluster covariance (country/year; finite-cluster adjustment), compare broad and fixed matched agenda, trade→vote and reverse. Holm corrects four main tests. Matched trade→vote beta .2426 in 0.1 κ units per 10pp trade share change; +.0243 κ per +10pp, CI [.0041,.0444], unadjusted p=.0215, Holm p=.0861. Broad +.0054 κ, p=.7847. Reverse direction not significant. Matched pre-2022 subset p=.3723; leave-RUS-out covariance nonpositive so no valid CI; lead placebo p=.8246 not verification of exogeneity. These are exploratory associations, not causal effects: common shocks, policy endogeneity, compositional shares, short panel, network dependence, missing dynamics and agenda all threaten identification. See [Manski](https://doi.org/10.2307/2298123), [Shalizi & Thomas](https://doi.org/10.1177/0049124111404820), and [Political Economy protocol](POLITICAL_ECONOMY.md).

## Reproduce
```bash
python geopolitical_forecast.py --verify
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python geopolitical_forecast.py --recompute
python geopolitical_latent.py --verify
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python geopolitical_latent.py
```
The archived headline snapshot is already in data/geopolitical_headlines.json.gz. Regeneration uses deterministic compressed sources and recorded source hashes. --recompute checks key scores within tolerance across compatible versions. No private API key or paid model needed.
