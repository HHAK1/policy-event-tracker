# Strategic autonomy under constrained economic interdependence
## An evidence-based network feasibility experiment and causal research agenda

**Research question:** Can a small, geopolitically constrained state expand its feasible foreign-policy choices without sacrificing economic resilience? This release identifies a narrower, measurable necessary condition: whether the observed product–supplier network admits a different sourcing allocation that limits severe product-specific exposure, given explicit bounds on possible changes. It does not estimate an effect of EU orientation, Russian policy, or any government decision; it is not a welfare or general equilibrium model.

### 1. Theory and competing mechanisms

- **Hirschman (1945)**, [National Power and the Structure of Foreign Trade](https://doi.org/10.1525/9780520378179): dependence can become political leverage when exit is costly and asymmetry favors the other partner. An observed import share is sensitivity, not bargaining leverage.
- **Keohane and Nye (1977), Power and Interdependence**: distinguish initial sensitivity from vulnerability after adaptation. High concentration may be relatively harmless when substitutes are available; low aggregate exposure may conceal essential-product bottlenecks.
- **Farrell and Newman (2019)**, [Weaponized Interdependence](https://doi.org/10.1162/ISEC_a_00351): positions in global networks can enable asymmetric coercion. An Armenia-only product–country bipartite graph cannot identify upstream transit control, full network centrality or foreign capacity. It quantifies local edge structure only.
- **Ahn and Tan (2025)**, [Supply Chain Diversification and Resilience](https://doi.org/10.5089/9798229011419.001), IMF working paper: multisector general equilibrium trade with adjustment rigidities implies an efficiency–resilience trade-off and potential benefits of targeted diversification depending on shock likelihood. Our narrower partial-equilibrium *accounting optimization* explicitly does not estimate their welfare quantities.
- **Bonadio, Huo, Levchenko and Pandalai-Nayar (2021)**, [Global Supply Chains in the Pandemic](https://www.nber.org/papers/w27224): supply chains transmit shocks, but purely domestic sourcing does not necessarily increase resilience. Do not equate any geographical alignment with resilience.
- **Acemoglu et al. (2012)**, [The Network Origins of Aggregate Fluctuations](https://doi.org/10.3982/ECTA9623): intersectoral asymmetry can propagate disturbances. We cannot estimate these cascades until Armenian input–output and upstream supply information is linked.

**Proposed theoretical extension:** economic autonomy is a vector of *feasible substitutions under relevant shocks*, not trade independence or geopolitical distance. For a state with preferred policy p and feasible political set W, consider a partner-contingent cost of policy divergence: potential expected restriction probability times welfare loss after adaptation. The latter depends on available alternatives, adjustment constraints, time and the domestic distribution of losses, not solely gross bilateral trade. The optimization below addresses only part of the feasible substitution component, an accounting proxy. There is no estimated utility, threat probability, retaliatory conduct, strategic preference, elasticity, domestic political constraint or welfare-loss function.

Competing implications:
1. **Bottleneck hypothesis:** there exists a locally dominant essential-product dependency with scarce alternatives; reducing aggregate partner share may not relax this binding constraint.
2. **Replacement-of-dependence hypothesis:** a programme focused on decoupling from one partner may instead increase vulnerability to a different supplier. This is a possibility, not inevitable.
3. **Feasible diversification hypothesis:** where the observed network has several feasible alternative edges, a partner-neutral allocation can lower worst-product exposure at relatively little switching. Whether the adjustment is worthwhile requires real costs and shock likelihoods.
4. **Rival mechanisms:** product-mix shifts, exchange rates, re-exports, relative prices, comparative advantage, security shocks or firm relationships jointly determine observed trade; these can yield the same patterns with no change in strategic policy freedom.

### 2. Data, denominator and scope

Reuses the validated UN Comtrade frozen [sector-trade snapshot](SECTOR_TRADE.md) (72 retained queries, 2019–2025 aggregate, detailed 2021–2025). No newly invented trade values. Imports only. Each year-product has world value and country records. Define d_p as the sum of disclosed positive named-country import values, b_pj as the recorded value (zero *in the modeled network* for a prior-only candidate). The model conditions on d_p, not the world denominator. Coverage d_p/world is explicitly displayed. Unclassified/territorial/missing mass is outside the experiment; no claim it is zero.

Four declared alternate baskets: detailed food/energy/fertilizer/medication (HS1001, 2711, 31, 3004); industrial (84, 85, 87); seven chapters excluding 71 (10, 27, 30, 31, 84, 85, 87); or those seven plus 71. Each basket is internally non-overlapping, not a census of critical goods, not a validated social criticality ranking. Cars, machinery, and electrical machinery form the industrial sample rather than all industry. HS4 and HS2 categories can contain non-substitutable items. No physical quantities, unit costs, domestic output, route capacity, contract terms or stock values.

Candidate links:
- Current: only positive named records in the snapshot year t.
- Historical: union of positive named records in 2021…t. Historical-only arms permit hypothetical reactivation, not a claim that the current trade value is actually zero.
- Set h_pj to the current value or maximum recorded current-USD value through t, as appropriate; set u_pj = min(d_p, m h_pj) for assumed multiplier m≥1. **This is a numerical scenario envelope of observed values, not estimated physical or economic supply capacity.** The optimization is contemporaneous retrospective with full-year data for t; it is not a real-time forecast. No later year enters the envelope.

### 3. Constrained minimax network allocation

Choose new gross named-country import values x_pj and a common maximum share z. For budget B in currency units:

```
min z
subject to Σ_j x_pj = d_p                                      for each p
           0 ≤ x_pj ≤ u_pj                                  for each (p,j)
           x_pj ≤ z d_p                                     for monitored lanes
           Σ_p Σ_j max(0, b_pj − x_pj) ≤ B
```

All-partner ("neutral") monitors every lane; Russia-only monitors only RUS lanes. The latter is not aggregate Russia-share minimization; it minimizes maximum within-product Russian share. Budget B is a maximum nominal value switched, i.e. half L1 distance when product totals are fixed. It is not a fiscal budget, physical throughput, opportunity cost, or efficiency loss. Solutions may leave budget unused. All products have equal status in the worst-product objective; this intentionally prevents a small-dollar but near-monopoly product from being hidden. This is a modeling choice, not a calibrated welfare weight.

**Proposition (feasibility and optimality):** for a trial ceiling z define c_pj(z)=min(u_pj,z d_p) on monitored lanes and u_pj otherwise. A feasible allocation exists under B iff (i) Σ_j c_pj(z)≥d_p for every p, and (ii) Σ_p Σ_j max(0,b_pj−c_pj(z))≤B. Necessity follows from adding upper bounds and recognizing that every baseline amount above its ceiling must be shifted. Sufficiency follows by truncating each baseline edge at its ceiling, then filling the released mass on spare edges of the same product. Condition (i) ensures enough headroom; construction switches precisely the amount in (ii). The set of feasible z is an interval, so monotone bisection locates the global optimum (60 iterations, numerical tolerances 1e-12 share and 1e-8 USD). The displayed solution distributes released mass proportionally to spare headroom, one deterministic minimum-switch representative among possible optima. Other optimal allocations may differ in basket-weighted loss and Russian share.

There is a structural floor, even with arbitrarily large switch budget: the least z satisfying all capacity inequalities. The lab also inverses this condition to report the smallest **value-envelope multiplier** m achieving a chosen ceiling, if finite on these observed edges. It need not be physically or commercially achievable.

### 4. Sensitivity vs hypothetical vulnerability

For q fraction of a single supplying state's redesigned product flow disrupted and other lanes independently allowed to expand by k of their redesigned flow, the unreplaced share of d_p is

```
g(s; q,k) = max(0, q s − k (1−s)),  s = x_pj/d_p.
```

The adaptation rule is a separate short-run scenario; k is not inferred and the post-shock expansion is not additionally bounded by the ex-ante scenario envelope. For common q,k the function is nondecreasing in s, hence the all-lanes minimax z minimizes the worst product-specific g. If g=0 on an interval, concentration reduction gives a tie. The same-country shock across the basket uses Σ_p d_p g(s_pj;q,k); report worst partner over all observed and reactivated named lanes and the actual Russian basket share. **Basket-dollar loss is not optimized**. No common-cause multi-country shock, shared supplier capacity, costs, input-output links or cascading harm are modeled; gross nominal trade is not welfare. Disruption scenarios do not assert likelihood, intent, or conduct by any state.

### 5. Empirical illustration: 2024

Common assumptions: historical candidate links through 2024, envelope multiplier 3, 10% maximum switching, full hypothetical single-partner interruption, other lanes can expand 25% of reallocated values.

| Basket & design | Worst product gap | Worst basket gap | Gross value switched |
|---|---:|---:|---:|
| Industry (named $3.203bn), baseline | 37.99% | 18.61% | 0 |
| Industry, partner-neutral | 18.86% | 12.20% | $320.34m |
| Industry, Russia-only | 39.98% | 19.59% | $192.29m |
| Selected essentials (named $799.58m), baseline | 99.95% | 66.03% | 0 |
| Selected essentials, partner-neutral | 92.67% | 65.47% | $3.53m |

The industrial optimization can shift the worst exposure down; focusing on Russia alone instead increases the measured worst vulnerability under this particular deterministic redistribution. This is a constructive counterexample to "less trade with Russia necessarily implies greater resilience", not a prediction that a real policy would do so. The industrial baseline's Russian share is only 6.00%; the Russia-only objective can reach zero while leaving large non-Russian concentrations.

Essential goods' basket-neutral optimum is constrained by wheat: among disclosed lanes its 2024 dominant share is 99.96%, and under the 3× historical value envelope even the unrestricted budget optimum is 94.14%. The 50% universal supplier-share target would require a 25.58× multiplier of historical reported value across these observed links, even with unrestricted swapping. This is not a required increase in physical production, costs or an estimate of potential trade with unobserved suppliers. Aggregate cereals (HS10) would disguise wheat-specific constraints. The choice of 3×, 10%, 25%, and 50% is a transparent illustrative scenario, not estimated preferences or policy values.

### 6. Chronological diagnostic and validation

For each year t=2021…2024 build the prior-only candidate network and value envelope from data through t, then evaluate observed t+1 named-country flows in the same basket. Decompose the value not covered under that prior envelope into (a) flow on links with no prior record and (b) excess above m h on known links. These terms are disjoint and normalized by t+1 named flow. This is a chronological retrospective diagnostic of whether the prior observed network/value envelope covers later monetary patterns. It is **not** a capacity forecast; revisions, prices, reporting changes and growth alter this test. Four splits and no statistical confidence intervals. At 3× history, industrial known-lane exceedance fell from 20.16% of 2022 observed named value to 0.09% in 2025; the 2022 episode is important evidence against treating the envelope as a verified feasibility limit. Essential-basket exceedance was 1.19%, 0.05%, 0.09%, 1.07% for 2022–25. The rare observed new-link mass does not exclude future trade entry.

Tests: independent SciPy HiGHS linear programs for six real model specifications, analytic two-edge fixture, all snapshot years / baskets / lane modes / budgets, monotonicity, conservation, equity caps, numerical optimality, chronological leakage and rendered UI controls. No model selection/tuning on the subsequent outcome data; the scenario controls permit sensitivity analysis. This is a transparent analytical benchmark, not an ML model.

### 7. From accounting to a causal research program

**Main estimand (not identified here):** effect of an externally caused supply interruption on real product availability, price or firm production under differential pre-shock network redundancy. A second estimand is the effect of such interruptions on a defined subsequent foreign-policy choice, not on undifferentiated "pro-West" rhetoric.

Time-indexed causal structure: predetermined network/capacity → shock exposure → real import quantity, relative cost, inventories and domestic production → domestic distributional pressures → foreign policy; policy also shapes future sourcing, while conflict, geography, institutions, sanctions, migration and preferences confound both sourcing and policy. Do not control for post-shock quantities when estimating the total effect of the shock on policy. Do not infer coercion from correlation or assume a political crisis is exogenous.

Design:
1. Collect quantity/price/HS6 consistent reporter-partner-month trade, mirror data, transport links, transit throughput/inventories, firm input use, procurement prices and domestic production; harmonize nomenclature and attach report time. Add regional fiscal and firm output outcomes and policy legal implementation dates independent of news frequency.
2. Define shock set before analysis (e.g. exporter-specific disruptions plausibly unrelated to Armenian policy); construct predetermined exposure Z_it = Σ_pj w_ipj,pre · shock_pjt, excluding the focal country from foreign supply shock computation. Compare equal product-year and country-year conditions in an appropriately large country/region/firm panel. Shock exogeneity, exclusion, differential trends and spillovers must be justified, not presumed. See [Borusyak, Hull and Jaravel (2022)](https://doi.org/10.1093/restud/rdab030).
3. Test if alternative capacity or network redundancy measured before the shock moderates real prices/quantity/output. Heterogeneity is identified only with common support and credible assignment, and the country/firm network may imply interference. Shock-level inference and pretrends/placebo products; report weakest assumptions and sensitivity. A reduced-form causal quantity effect is separate from any diplomatic effect.
4. Reuse earlier ML extraction to classify time-stamped policy proposals/adoptions/implementation and retrieve contradictory statements with evidence. Validate human coding, multilingual parity, temporal holdout, abstention and label leakage. Use graph learning for pre-shock prediction and DML nuisance functions only once the causal identification design is justified. Prediction, feature importance, clustering and graph attention cannot establish an effect. Existing chronological ML results (see [GEOPOLITICAL_FORECAST.md](GEOPOLITICAL_FORECAST.md)) remain reported; no new classifier is falsely claimed here.
5. Link micro evidence to a structural general equilibrium resilience–efficiency frontier when bilateral costs, elasticities, sector production linkages and shock distributions become available. Evaluate trade, value added, price, fiscal and security-related outcomes separately; neither a country alignment score nor the above accounting gap is an index of sovereignty. Distinguish observed, proposed, simulated and causally identified findings in every chart.

### Reproduce

```bash
node tests/test_autonomy.cjs
node tests/test_autonomy_ui.cjs
python -m unittest discover -s tests -p test_website_autonomy.py
python build_site.py
```

The live page uses the existing frozen sector-trade JSON and versioned scripts. The algorithm is deterministic and does not transmit slider selections or use external runtime inference.
