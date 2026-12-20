# Political economy of strategic autonomy: a theory-led research protocol

**Research question:** when does economic exposure constrain the policy choices of a small state, and when are diplomatic and economic realignment independent? Armenia is the focal case, not an assumed example of either dependence or autonomy. An increase in trade, a change in parliamentary composition, a foreign-policy vote, and an executed reform are different events. This study deliberately does not combine them into a national "health", loyalty or political-virtue score.

## 1. Theory and mechanisms

The framework is a synthesis and a set of testable extensions, not an assertion that any cited researcher has studied these exact Armenian observations.

| Tradition and reference | Mechanism | Operational implication and rival |
|---|---|---|
| Albert Hirschman (1945), [National Power and the Structure of Foreign Trade](https://doi.org/10.1525/9780520378179) | A valuable trade relationship can create unequal opportunity costs of exit. Concentration makes a state potentially exposed, but a costly alternative is what creates influence. | Measure imports and exports separately; distinguish partner concentration, substitutability and reciprocal dependence. Rival: comparative advantage/re-exports change trade shares without diplomatic concession. |
| Robert Keohane & Joseph Nye (1977), [Power and Interdependence](https://welcometorel.wordpress.com/wp-content/uploads/2008/09/power-and-interdependence-robert-leohane-e-joseph-nye.pdf) | Sensitivity to an external shock differs from vulnerability after policy adaptation. | Gross trade disruption measures initial exposure only; true vulnerability requires product-level alternatives, financing, capacity, time and costs. |
| Henry Farrell & Abraham Newman (2019), [Weaponized Interdependence](https://doi.org/10.1162/ISEC_a_00351) | Control over central positions in certain global networks may give states information or denial power. | A complete directed sectoral network could estimate bottlenecks, flows and alternatives. Armenia-reported bilateral totals form a star, not a global network: betweenness on that star cannot identify an actual chokepoint. |
| Joanne Gowa & Edward Mansfield (1993), [Power Politics and International Trade](https://www.cambridge.org/core/journals/american-political-science-review/article/abs/power-politics-and-international-trade/B5C498A482F081DEF06F6287E80AA7D6) | Security relationships may shape commercial relations; security externalities affect openness. | Reverse direction is substantive, not just a nuisance. Estimate both lagged trade→vote and vote→trade; shared security shocks may drive both. |
| David Lake (2012), [Regional hierarchy](https://www.cambridge.org/core/books/abs/globalising-the-regional-regionalising-the-global/regional-hierarchy-authority-and-local-international-order/6739AEF9808BF36859F60ABB1E144150) | Political authority can arise through an exchange of order/security and acceptance of constraints. | Treaty and operational implementation are separate from rhetoric and aggregate trade. Do not equate UN agreement with a security guarantee. |
| Robert Putnam (1988), [Diplomacy and domestic politics](https://doi.org/10.1017/S0020818300027697) | Leaders bargain externally while satisfying domestic coalitions capable of approving agreements. | Encode actors, office, ratification rules, votes, organized interests and affected groups; test whether the same external exposure has different consequences under different domestic constraints. |
| George Tsebelis (2002), [Veto Players](https://prod.lsa.umich.edu/content/ii-directory/ii/en/people/all/t/tsebelis/Veto-Players-How-Political-Institutions-Work.html) | More veto players, or greater divergence among them, may limit the set of feasible changes. | Map legislatively necessary approval, not every speaker's centrality. Track proposal, adoption, effective date, execution and observable outcomes as separate transitions. |
| Daron Acemoglu & James Robinson (2008), [Persistence of Power, Elites, and Institutions](https://doi.org/10.1257/aer.98.1.267) | Formal political power can change while informal power persists or adapts. | Compare changes in formal offices with ownership, procurement concentration and lobbying relationships only where legally public and evidenced. Current public datasets do not measure informal control. |
| North, Wallis & Weingast (2009), [Violence and Social Orders](https://politicalscience.stanford.edu/publications/violence-and-social-orders-conceptual-framework-interpreting-recorded-human-history) | Access to rents, organizations, and political order interact. | Measure entry barriers, competitive tendering and contestability. Avoid ideological classification of Armenia from unsupported proxy variables. |
| Timothy Besley & Torsten Persson (2009), [Origins of State Capacity](https://doi.org/10.1257/aer.99.4.1218) | Fiscal and legal capacity are stocks of past investment, often complementary; policy choices depend on them. | Distinguish revenue/growth from capacity; measure tax compliance, administrative execution, legal enforcement and service accessibility. Budget expenditure does not equal delivery. |
| Bailey, Strezhnev & Voeten (2017), [Estimating Dynamic State Preferences from UN Voting Data](https://doi.org/10.1177/0022002715595700) | Agenda and issue comparability matter when interpreting voting movement. | Use fixed exact-title repeated families, explicit shared-cast denominator, nominal Y/N/A, separate broad agenda sensitivity; no claim that a vote similarity score is sovereignty or ideology. |
| Manski (1993), [Reflection problem](https://doi.org/10.2307/2298123); Shalizi & Thomas (2011), [Homophily and contagion](https://doi.org/10.1177/0049124111404820) | Shared preferences, environment, tie selection and influence generate similar observed network patterns. | Chronological graph forecasting and label permutations can test information content, not isolate peer influence. |

### 1.1 A minimal formal model

Let the government's chosen policy vector be a_t (e.g. positions on specific issues, not a single West–East axis). Let p_t be the unconstrained preferred policy; b_jt partner j's preferred policy. For a stylized convex static problem,

    minimize over a ∈ W_t :
        (1/2)||a - p_t||² + (1/2) Σ_j λ_jt ||a - b_jt||² + (γ/2)||a - a_(t−1)||².

W_t is the domestic feasible set (institutions, coalition and ratification constraints); γ is policy adjustment friction. λ_jt is the marginal cost of diplomatic divergence arising from the expected loss of a partner's cooperation. In the unconstrained scalar version, a* = (p + Σ λ_j b_j + γ a_prev)/(1 + Σ λ_j + γ), with ∂a*/∂λ_j = (b_j−a*)/(1+Σλ+γ). A positive λ can therefore lead to convergence toward j. It can also be small even under high trade exposure if substitution is cheap, partner dependence is reciprocal, or sanctions are implausible. If W_t binds, the smooth response may disappear or change direction. Identification of λ requires external cost/policy variation, not simply fitting a regression to votes.

A candidate measurement system for λ would incorporate: expected restriction probability; gross flow; replacement elasticity/cost; fiscal/financial buffers; security alternatives; and the distribution of domestic gains and losses. These are separate variables, with uncertainty. No λ, p or W is estimated in the release. The equation is a theoretical benchmark, not a fitted simulator.

### 1.2 Causal graph and feedback

Use a time-expanded directed acyclic graph: pre-existing preferences, geography, institutional capacity, security and global shocks affect economic exposure E_t, bargaining incentives B_t, domestic ratification set W_t and policy P_t. E_t can affect B_t then P_(t+1); P_t can affect E_(t+1). Changes in UN agenda A_t determine measured vote distance D_t even with unchanged preferences. Official communication C_t can reflect incentives, agenda and policy; it is not automatically a confounder or mediator. Legal implementation L_(t+1) depends on P_t, W_t and capacity; realized outcome O_(t+2) has additional shocks.

Do not condition on a post-treatment mediator such as trade after a foreign-policy change when targeting the total effect of that change. A lagged variable is not automatically exogenous. Strong claims require the treatment, outcome, population, exposure mapping and estimand to be specified separately.

## 2. Measurement implemented in this release

Sources: the existing [UN General Assembly roll-call snapshot](https://digitallibrary.un.org/record/4060887), [UN Comtrade](https://comtrade.un.org/en/api-docs) Armenia-reported total merchandise imports and exports, and World Bank WDI constant-PPP [real GDP per capita](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD). No new source has been silently imputed. Frozen hashes and filed source links are retained in the output.

### 2.1 Export market dependence and import sourcing concentration

For f ∈ {imports, exports}, s_jt^f = partner j current USD reported merchandise flow / reported world total. Separate exposure matters: an import supplier restriction and an export-market restriction are different mechanisms.

- Top counterpart and partner shares are reported, not causal leverage. Country coverage is the sum of disclosed UN-country shares. Non-UN territories, unspecified records and partner reporting gaps are in the residual.
- HHI = Σ s_j² for disclosed UN countries; conditional accounting bounds are [HHI, HHI + (1−Σs_j)²], assuming the residual consists of distinct additional counterparties, not revisions to recorded flows. Lower endpoint permits arbitrarily diffuse remaining shares. The interval is not a statistical confidence interval. Concentration of countries is not concentration of goods.
- Gross-flow stress exercise: a hypothetical q fraction disruption of a known bilateral flow implies q·s_j share of the historical world flow and q·value USD before substitution. It is not expected loss, probability, GDP exposure, sanctions forecast, value-added or welfare cost. Flows can include re-exports; current USD changes can reflect price effects.

### 2.2 Economic–diplomatic discordance (not "risk")

Find exact normalized titles occurring once in every year 2008–2025 (22). For every country pair ARM–j, keep only the subset for which both countries cast Y, N or A **every year**; require ≥15 titles. Thus each pair's issue sample is constant in time; samples may differ by pair. Nonvoting is never counted as abstention. For each flow separately keep partners with a reported observation every year. Result: 97 import partners and 55 export partners. Retrospective balanced sample uses full-period availability; it is a descriptive design, not a pre-2008 forecast.

d_jt = fraction of that pair's fixed titles on which Armenia and j cast different nominal votes (Y≠A≠N). It is bounded [0,1], interpretable, and deliberately distinct from Cohen's κ. Unweighted d is disclosed. D_t = Σ_j s_jt d_jt / c_t for observed fixed cohort with c_t = Σ_j s_jt. Since omitted votes/partners are unobserved, an accounting interval for world-weighted D is [Σ_j s_jt d_jt, Σ_j s_jt d_jt + 1−c_t]. The bounds are conditional on world denominator and not CIs. No assumption that the remainder is aligned or misaligned. An aggregate between countries is a share-weighted average of ballot disagreement, not a share of exports sanctioned or at risk.

### 2.3 Exact composition-vs-voting decomposition

Write w_jt = s_jt/c_t. The midpoint identity splits a change in conditional D exactly:

    ΔD = Σ_j (w_jt − w_j,t−1)(d_jt + d_j,t−1)/2
       + Σ_j (d_jt − d_j,t−1)(w_jt + w_j,t−1)/2.

The first term is a trade-composition contribution; the second is a changing-vote contribution. Equal allocation of cross term corresponds to averaging the two orders of replacing s and d (two-factor Shapley decomposition). Shares are compositional, not independent; this is an identity, not a structural shock or causal mediation. Changes in Armenia's votes and partners' votes both affect the second term. Since the sample has fixed exact-title pair supports, changes are not merely the arrival of entirely new titles, but wording changes within the same title remain possible.

**Results (percentage points):**

| Flow | 2023 conditional D | 2024 conditional D | Trade mix contribution | Vote contribution |
|---|---:|---:|---:|---:|
| Imports | 30.02 | 24.61 | −5.57 | +0.16 |
| Exports | 26.30 | 28.80 | +2.48 | +0.02 |

2024 import HHI interval 0.3189–0.3192, compared with 0.1539–0.1545 in 2023. Russia supplied 54.99% of world import value (35.10% in 2023); 2025 36.74%. In 2024 the UAE was the largest disclosed UN-country export destination (40.20%); Russia received 23.99%. This is **different import and export dependence**, not an interpretation of motives or destination of ultimate consumption. In 2024 the complete import cohort covers 96.71%; world D bounds 23.80–27.09%; the export cohort covers 82.65%; D bounds 23.80–41.16%. Economic and diplomatic measurements thus genuinely diverge, and uncertainty in export coverage is material.

### 2.4 Counterfactual diagnostic, not an estimate of the effect of 2018

Following [Abadie (2021)](https://doi.org/10.1257/jel.20191450), construct a synthetic **trajectory comparator** for log constant-PPP real GDP per capita normalized to each country's 2000 level. The Armenian political transition in 2018 is a candidate breakpoint; it is excluded from the post loss. Candidate donor universe: the 14 other former Soviet republics with complete WDI years 2000–2025. Minimize pre-period mean squared error over nonnegative weights summing to one (tiny 1e-8 L2 tie-break). No intercept. First fit 2000–14 and validate on 2015–17 versus equal-weight donor average. Refit through 2017 then freeze; evaluate 2019–25. The restricted sensitivity excludes AZE, GEO, RUS, UKR, BLR (direct neighbor/conflict or sanctions exposure); not a guarantee of absence of treatment. Refit excluding each single donor and fit the same procedure with each other country as pseudo-treated, not a randomized placebo test.

Full donor pre RMSE 0.0569 log units; validation 0.0783 vs equal weights 0.2842. Main 2025 gap +38.70% relative to synthetic trajectory (not a treatment effect); largest weight AZE 48.76%, Latvia 33.32%, Lithuania 17.11%; restricted gap +57.40%, but Kazakhstan has weight 100% and validation RMSE 0.2055. Leave-one-donor 2025 gap range +23.82% to +39.79%. Several other countries have larger post/pre RMSE ratios. The different paths demonstrate sensitivity to comparison design, donor composition and shock exposure. COVID, conflict, regional shifts after 2022, migration, re-exports and policy changes can affect both Armenia and donors; prefit is imperfect, 2018 is complex and nonrandom, donor interference is plausible. **Do not call the gap the causal effect of a government or political transition.** The site intentionally displays the gap beside fit quality, weights and donor sensitivity.

## 3. What ML contributes (and what it cannot)

The Mechanism Lab uses probabilistic forecasts with chronological test data, text retrieval, graph message features, gradient boosting, trade features and official-headline retrieval. The two-hop signed voting network can contain incremental predictive information without any causal network effect. The failed latent-model and edge-model comparisons remain visible. Use calibration and out-of-sample performance to decide whether to add features. No causal inference from feature importance, a graph arrow, PageRank, a change-point, attention, correlation or language similarity.

### 3.1 Causal research designs, registered as proposals (not executed and not preregistered)

| Hypothesis / estimand | Design and falsification | Missing data / identification risk |
|---|---|---|
| H1: Higher unexpected import-cost exposure shifts diplomatic positioning toward a supplying state. Average effect of a defined externally caused supply-price shock on future issue-specific vote probability, at a given pre-shock exposure. | Build product-by-origin baseline shares and external supply shocks excluding Armenia. Compare differential exposures across states; event study with pretrends and unaffected categories; negative controls; cluster at shock level. [Borusyak, Hull & Jaravel](https://doi.org/10.1093/restud/rdab030) provide shift-share identification conditions. | Product and input-output flows, global shocks and supply substitutes missing. Exclusion fails if shocks directly change security preferences; shares alone are not instruments. |
| H2: Economic dependence constrains foreign-policy choices more when alternatives are scarce. Difference in defined shock response between high- and low-substitution exposures. | Product-level elasticity estimates from independent data; predated transport, tariff and capacity information; test interaction and common support. Compare import vs export pathways rather than a single index. | Bilateral totals do not identify choke points or substitution costs. Requires full network, physical/logistics constraints and price/quantity data. |
| H3: Domestic veto constraints mediate the transition from external agreement to implementation. Effect of an **identified** rule change on the hazard of legal implementation for eligible proposals. | Multi-state survival / competing risks; link text, legislator actions and legal instruments, deduplicate commitments, retain censoring. For rule discontinuity, examine sorting/manipulation and continuity; placebo thresholds. [Putnam](https://doi.org/10.1017/S0020818300027697), [Tsebelis](https://prod.lsa.umich.edu/content/ii-directory/ii/en/people/all/t/tsebelis/Veto-Players-How-Political-Institutions-Work.html). | Need complete proposal universe, actual dates and institutional rule assignment. Existing statement ledger is a targeted pilot, not a representative denominator. |
| H4: Formal institutional change does not necessarily change concentration of economic access. Effect of a defined procurement/open-entry reform on contestability, award concentration and new entrants. | Firm/sector panel, verified beneficial owner and award data; compare eligible vs unaffected contracts with staggered adoption and event-study design, pretrend/anticipation checks. | No complete procurement, ownership or eligibility panel. No allegations from mere co-mentions. |
| H5: Capacity is complementary: fiscal resources produce better services when administrative/legal capacity is high. Effect of an exogenous fiscal transfer change on independently measured service outputs across municipalities. | Predetermined formula, check manipulation at allocation threshold; municipality-year series, heterogeneous effects, alternative outcomes and demographic denominators. | Need allocation rule, actual spending and service supply; regional votes are ecological and cannot establish individual preferences. |
| H6: Neighbor ties transmit policy change rather than just reflecting shared preferences. Direct and spillover effects under a defined external treatment assignment and fixed pre-treatment network. | Exposure mapping [Aronow & Samii (2017)](https://isps.yale.edu/resource/estimating-average-causal-effects-under-general-interference-with-application-to-a-social); isolate own and peer exposure; test same-region shocks and network rewires; [Shalizi & Thomas](https://doi.org/10.1177/0049124111404820). | Assignment, exclusivity and interference assumptions unverified. Network topology based on votes cannot by itself establish influence. |

For a credible quasi-experiment with rich observed confounders, [Chernozhukov et al. (2018), double/debiased ML](https://doi.org/10.1111/ectj.12097) can use cross-fitted nuisance models and orthogonal scores. For temporal/network data, random rows are inappropriate; use time/cluster-separated folds, overlap diagnostics, cluster-robust uncertainty and sensitivity to hidden bias. It does not fix a bad treatment definition, missing confounders or invalid instruments. For staggered policy treatment, use appropriate group-time comparisons rather than indiscriminate two-way FE; test pretrends but don't confuse a non-rejection with proof. Freeze hypotheses and data revisions before confirmatory analysis, report multiplicity, effect sizes, uncertainty and negative results.

## 4. Measurement architecture and release gates

1. **Observable**: dated verifiable votes/flows/documents, their units, denominator and source.
2. **Construct**: theoretically meaningful transformation (exposure, concentration, issue discordance, legal progress), with explicit limits.
3. **Predictive evidence**: trained on chronological split, stronger baselines, out-of-time calibration and ablation; not causal.
4. **Causal evidence**: identified variation with justified assumptions and estimand; uncertainty, alternative mechanisms, placebo and sensitivity checks. None of the new release reaches this rung.

Publication rule: separate empirical results, formal theory, assumptions and proposed tests; never label a score "power" unless its measurement is supported.

## 5. Reproduce

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python political_economy.py
python political_economy.py --verify
python -m unittest discover -s tests -p 'test_website_political_economy.py'
node tests/test_political_economy_ui.cjs
python build_site.py
```

Source lineage and exact accounting identities are checked on build. Python uses NumPy/SciPy only to regenerate the research snapshot. The website displays the archived results, not an online estimation service. Input revisions require regeneration and independent review. The exploratory design and results were developed together: no claim of prospective registration or independent replication.
