\newpage

# Capability conversion: a dynamic theory and two new measurement results

## A model of commercial opportunities and productive stocks

The previous theoretical framework distinguishes trade exposure from costly adjustment. We now extend it to a dynamic stock-flow model. Let $B_{it}$ represent commercial relationships, $K_{it}$ domestic productive capability, $R_{it}$ locally retained rents or operating surplus associated with a potentially temporary opportunity, $I_{it}$ productive investment, and $z_{it}$ a shock to external opportunities. Here $i$ is industry or firm, not an HS chapter. Define the following conceptual laws of motion:

$$B_{i,t+1}=(1-\delta_B)B_{it}+\alpha_i z_{it}+\eta_{it},$$

$$K_{i,t+1}=(1-\delta_K)K_{it}+\phi_i I_{it}+\lambda_i B_{it}+\nu_{it},$$

$$I_{it}=s_{it}R_{it}+F_{it}.$$

Commercial relationships may decay when a market opportunity ends; productive capital and routines can persist. Investment is financed out of locally retained rents and outside funds $F$. The parameters $\phi_i$, $\lambda_i$ and $s_{it}$ are not estimated in this book. They represent, respectively, the efficiency of investment, learning through commercial relationships and the fraction of returns reinvested. Absorptive capacity, supplier depth, enforcement, access to finance and the opportunity cost of capital can influence all three. Capability is latent and multidimensional; we observe partial indicators such as real production, technical employment, capital and domestic value added. Traders' logistics and financial value added may themselves be capabilities but should not be misclassified as manufacturing.

In the simple one-time shock with fixed conversion parameters, commercial connectivity can rise immediately while capability accumulates with delay. A persistent local response after the opportunity disappears is consistent with conversion, whereas a return of all local indicators to their previous paths is consistent with temporary commercial expansion. Neither pattern alone uniquely identifies learning: relocation, long-term demand shocks, capital depreciation, and ownership selection may generate similar behavior. A model that rationalizes all outcomes without distinguishable predictions is not useful. The working hypotheses therefore require observable prior production, training, supplier entry, investment timing and exposure reversal.

A proposed industry-specific reduced-form response is a vector, not a single invented score: cumulative real output, jobs, real value added, capital formation, and productivity. Let $Y_{it}(h)$ denote an outcome at horizon $h$ under the actual opportunity, and $Y_{it}(0;h)$ the same outcome absent the external shock. The conversion target is the dynamic contrast in these independent outcomes. A ratio of their change to the gross export change is a descriptive scaling unless both response effects are identified and the denominator is bounded away from zero. It is not necessarily a technological conversion rate or a causal mediator. Investment-induced local production could be economically valuable even if exports subsequently decline.

We can make three predictions that are not tautologies. First, external commercial shocks should move gross exports sooner than machinery, output and specialized employment when local production is capacity constrained. Second, exposure among firms with prior complementary production or supplier qualifications should be associated with stronger subsequent real outcomes if learning and capability investment are operative. Third, once external opportunity recedes, firms that genuinely converted it should retain more local value or redeploy assets to other customers. Each prediction has a competing explanation: inventory, selection into exposure, direct foreign-demand effects or persistent subsidies. The six protocols explicitly test these alternatives rather than treating a favorable correlation as confirmation.

## Re-expressing the gap by mechanism

Define gross covered exports $X_t$, screened overlap $O_t$, share $r_t=dO_t/X_t$ for discount fraction $d$, fixed-PCI mean $B_t$ in the screened basket, and mean $A_t$ in the residual basket. The exact gap between gross and adjusted scores is

$$G_t=r_t(B_t-A_t).$$

For two dates let a bar denote the arithmetic average across the dates. Then the midpoint identity is

$$\Delta G=\Delta r(\bar B-\bar A)+\bar r\Delta B-\bar r\Delta A.$$

The first term reflects the size of the discounted basket, the second its composition, and the third the composition of the residual basket. The interaction allocation is symmetric in the two dates. No random assignment or statistical model enters the calculation. Under the full discount Armenia's overlap share grows from .09536 to .29470; the screened basket score increases from -.33230 to .82290, while the residual score declines from -1.24518 to -1.37846.

| Mechanism of 2021–23 gap increase | PCI units | Share of total increase |
|:--|--:|--:|
| Larger discounted overlap share | .31039 | 55.26% |
| More sophisticated screened basket | .22530 | 40.11% |
| Change in residual basket | .02600 | 4.63% |
| Total | .56169 | 100% |

Both leading mechanisms are positive under all four positive discount fractions. The residual term changes sign at reduced fractions; thus we cannot infer a general deterioration of residual sophistication. At full discount the 2021–23 increase is about 11.9 times the largest earlier two-year gap rise (2014–16, .04722) within Armenia's 2012–23 panel. This is a descriptive historical comparison and not a structural-break test or a reference distribution for a p-value.

| Country | Scale | Screened and residual mix combined | Total gap change, 2021–23 |
|:--|--:|--:|--:|
| Armenia | .3104 | .2513 | .5617 |
| Kyrgyzstan | .1273 | .0510 | .1783 |
| Kazakhstan | .0459 | .0441 | .0900 |
| Georgia | .0034 | .0005 | .0039 |
| Moldova | -.0177 | -.0003 | -.0180 |
| Serbia | .0002 | -.0011 | -.0009 |
| North Macedonia | -.0009 | .0025 | .0016 |

Source: complexity_mechanisms/mechanisms_2021_23.csv. Full discount, fixed 2017–19 PCI, seven-country sample. The standard library reproduction verifies 336 country-year-discount states, 308 annual transitions and 280 two-year transitions. The observations share reference scores and country histories; these are not 336 independent trials. The scale of Armenia's change is remarkable in this restricted comparator set. Selection of comparison countries and exposure to common regional shocks restrict generalizability.

## Origin-invariant HS2 attribution

The earlier book allocates the gap to $q_s(w_s^G-w_s^A)$, a coherent decomposition of changes in all export weights. The individual terms, however, change if every PCI score is shifted by a common additive constant. The sum does not, because the two sets of weights each sum to one. In particular a sector with no screened exports can contribute through the change in denominator.

An alternative direct attribution is

$$a_{st}=\frac{dO_{st}}{X_t}(q_s-A_t),\quad G_t=\sum_s a_{st}.$$

Under $q_s'=q_s+k$, the residual score is $A_t'=A_t+k$; every $a_{st}$ is unchanged. This property makes a sector's direct attribution independent of the arbitrary origin of the score. It remains dependent on the reference distribution, selected screen, and residual benchmark; a change in $a_s$ can arise because $A$ changes even if the sector's overlap remains fixed. It is not a sector-specific treatment effect.

| HS chapter | 2021 centered | 2023 centered | Centered change | Previous weight-change contribution |
|:--|--:|--:|--:|--:|
| 85 Electrical equipment | .00611 | .27308 | .26697 | .13592 |
| 87 Vehicles | .00655 | .13087 | .12433 | .05751 |
| 84 Machinery | .01159 | .12274 | .11115 | .06186 |
| 90 Precision instruments | .01078 | .03388 | .02310 | .01117 |
| 71 Precious stones/metals | -.01218 | -.01607 | -.00389 | .24301 |
| Other chapters | 0.06420 | 0.10424 | 0.04004 | 0.05222 |

The top three centered changes sum to .50244, or 89.45% of the net increase. The signed HS71 direct contribution changes by -.00389, compared with +.24301 in the prior normalized-weight accounting. This does not invalidate the earlier sum nor imply that precious metals are commercially unimportant. It explains why one chapter can appear dominant under renormalization but not under direct screened-basket attribution. We retain both metrics with explicit labels; the older 88.7% statistic refers to a different four-chapter weight-change decomposition. Source: complexity_mechanisms/armenia_sector_change_centered.csv. All remaining chapters are separately available in that table.

![Comparison of direct centered and earlier normalized-weight contributions. Fixed PCI, 2021–23 difference, full discount.](figures/centered.pdf){width=95%}

## New result: how strong must the overlap adjustment be to reverse observed upgrading?

Previous versions examined four discrete discounts. A continuous sensitivity frontier gives a more precise description of what would need to be assumed for the direction of change to reverse. Let $C_t$ be the observed gross score and $o_t=O_t/X_t$. The adjusted score under a discount $d$ is

$$A_t(d)=\frac{C_t-d o_t B_t}{1-d o_t}.$$

For constant discount across 2021 and 2023, compute the numerical root of $A_{2023}(d)-A_{2021}(d)=0$. Bisection using the archived gross and full-adjustment scores gives $d^*=.8252497$. The computation independently reproduces all 420 published country-year-discount scores to numerical tolerance (including the undiscounted case).

| Equal discount | Adjusted 2021–23 score change |
|--:|--:|
| 0% | +.42840 |
| 25% | +.32508 |
| 50% | +.20143 |
| 75% | +.05148 |
| 82.525% | approximately zero |
| 100% | -.13329 |

![Continuous equal-discount sensitivity of Armenia's 2021–23 adjusted-score change; zero denotes no change.](figures/discount.pdf){width=95%}

At equal discount below about 82.5%, the adjusted basket's sophistication still increases. At equal discount above this threshold, it decreases. This is stronger evidence of measurement sensitivity than a blanket interpretation that true productive sophistication fell. It also shows how much the strongest conclusion depends on the screen. The gross improvement shrinks substantially already at moderate discount, even though its sign remains positive. Neither the threshold nor $d$ is an estimated re-export probability.

If the actual relevance of screened overlap is allowed to vary across dates, fix baseline $d_0$ and solve for the 2023 discount $d_1^*$ that equates the two adjusted scores:

$$d_1^*=\frac{C_1-A_0(d_0)}{o_1(B_1-A_0(d_0))}.$$

| Baseline discount 2021 | Critical 2023 discount |
|--:|--:|
| 0% | 73.38% |
| 25% | 76.06% |
| 50% | 78.82% |
| 75% | 81.65% |
| 100% | 84.58% |

These are scenario thresholds and not probabilistic bounds on actual domestic productive complexity. The overlap measure is not inherently an upper bound on re-exports, and a single common discount across sectors is an intentionally coarse sensitivity experiment. An origin audit should estimate classification quality independently, potentially allowing sector-specific discounts and intervals. Until such information exists, the honest result is a sensitivity surface, not a single corrected score.

*New source:* research/monograph_v2/sensitivity.py and discount_sensitivity.csv; inputs complexity_validation/fixed_scores.csv. Both the mechanism and threshold analyses can run without external network access from the archived derived data.

\newpage

# Study IV protocol: productive absorption

## What the evidence tells us

The problem is not a lack of regressions. We already have a fixed-reference aggregate holdout, chapter proxy comparisons, an official concordance acquisition that does not fully bridge revisions, UNIDO outcome coverage, a four-digit industrial panel, an external realized-trade shift-share screen and a statutory exposure pilot. The predictive improvements for aggregate manufacturing were tiny, and the employment-share prediction became worse with adjustment. The nominal capital-formation coefficient was positive and conventionally significant but based on a much smaller sample and a non-exogenous shock. The statutory employment contrast remained imprecise. These findings do not establish that conversion is absent; they reveal the weakness of the available outcomes and identification.

The next estimand should be a horizon-specific change in a predeclared real industry outcome following exposure to a commercial opportunity, conditional on baseline production and common national and sector shocks. Focus first on real output and manufacturing employment, with value added and productivity as secondary outcomes when comparable data are available. Productivity should preferably be real VA per hour or worker within the same activity, not national GDP per employed person. Price changes and currency conversions must not be interpreted as physical output or learning.

## Established design and proposed extension

Construct country-industry-year observations using harmonized ISIC and a frozen pre-2022 product-activity mapping. Let $Z_{ci}$ be a pre-shock exposure to legally verified product restrictions or independently measured external opportunities, $t_0$ the treatment date, and $Y_{cit}$ a local outcome. A candidate reduced-form event study is

$$Y_{cit}=\alpha_{ci}+\gamma_{ct}+\mu_{it}+\sum_{h\ne-1}\beta_h Z_{ci}D_{ht}+\epsilon_{cit}.$$

Here $D_{ht}$ indicates event time. The fixed effects absorb common country-year and industry-year changes, not differential concurrent shocks. Preperiod shares cannot use the treatment year; placebos must not overlap their construction window. If cohort timing is heterogeneous, estimate comparable cohort effects instead of interpreting generic two-way-fixed-effect leads and lags. The coefficient is a reduced-form response per unit of the specified exposure only under a defensible assignment assumption. A positive first stage in trade is important for relevance but does not validate the exclusion restriction for direct production effects. No causal mediation coefficient is claimed until that restriction is defended.

For a separate predictive analysis, use pre-2022 training years with reference weights available as of prediction, and a forward holdout. Compare models on identical observations: lagged outcome/size/industry benchmark; gross sophistication; overlap discount; and overlap share plus centered screened sophistication. Assessment should include RMSE or MAE, uncertainty across independent time blocks and held-out countries, and performance for Armenia separately. No repeated tuning on the 2022–23 test period. A genuinely useful novelty would be a calibrated gap-to-domestic-response prediction that adds reliable information beyond existing size and industry structure.

## Data acquisition and decision rules

The immediate feasibility gate is a consistent multi-country activity panel with unique activity-year keys, units recorded, comparable output deflators and both pre/post observations. Document the covered value share of the product-to-activity mapping, treat ambiguous mapping as multiple scenarios, and never identify an HS2 chapter with an industry directly. Separate output, jobs, local value added and capital formation samples. Do not silently drop zero employment or failed firms from growth regressions; use levels or explicitly define the intensive-margin sample and track exit.

Obtain origin/procedure information in a privacy-preserving setting; an aggregate cross-tab by sector, origin category and year is useful even without transaction IDs. Freeze an independent measure of import content or local purchasing instead of estimating it from the dependent industrial outcome. If real VA remains too sparse, do not claim a VA result. Estimate detectable effects under plausible within-industry dependence; report a confidence interval in relevant economic units. A precise zero within a predeclared smallest relevant effect is a distinct conclusion from an imprecise confidence interval spanning zero.

The first publishable output can be a measurement/prediction paper with a disciplined negative result. The second requires a verified external design, not a more complicated ML model. Distinct outcomes and the small-country sample demand a limited outcome family and simultaneous or multiplicity-controlled inference.

# Study V protocol: persistence and temporary rents

## Existing evidence and what it cannot establish

The Russia-bound value changes in 2022 and 2023 were dominated by continuing links, while new links were more likely to appear one year later than those to other destinations. At the $10,000 threshold, 700 Russia-bound links entered in 2022 and 70.9% were present in 2023; 1,305 other links entered and 37.4% were present. The 2023 cohort is censored at the end of the BACI panel. These figures are descriptive link presence, not the duration of a firm or an estimate of re-exports. They are conditional on being an entrant and on the reporting threshold. Existing quantity and unit-value decompositions generate large offsetting values; they reinforce the need for volume and price validation.

The most informative next question is whether the commercial opportunity increases the stock of independent customer relationships and productive routines after the original demand subsides. A trade relationship can survive without new manufacturing. Conversely lost exports do not prove a lack of domestic learning if workers and equipment are redeployed. The persistence paper therefore has two linked but separate panels: product-destination links and producer firms.

## A transition model and identification strategy

Define four observable trade states: inactive, newly active, continuing and inactive after entry. Distinguish re-entry from uninterrupted survival. Define entry using a three-year absence and the same threshold in each cohort. Analyze interval censoring and right censoring explicitly; a missing reporter or product revision is not exit. A discrete-time hazard for loss of active status can condition on entry size, product, origin cohort and destination:

$$\Pr(E_{j,t+1}=1\mid E_{jt}=0)=\operatorname{logit}^{-1}(\alpha_h+\mu_p+\gamma_d+\beta Z_j).$$

The event definition here is actual exit and the risk set consists of observed active links. $\alpha_h$ is baseline duration dependence. An association conditional on entry is not the causal effect of the shock on survival because treatment affects who enters. Estimate an unconditional margin over a fixed pre-specified universe alongside the conditional survival model. For horizon $h$, retained value from initial cohort is aggregate subsequent value divided by initial observed value; allow a ratio above one, and do not confuse it with a survival probability.

A documented easing, expiration or substitution of an external restriction may create separate variation for assessing persistence. If there is no clean reversal, estimate retention relative to comparable cohorts and label the result as descriptive rather than claiming survival when the shock disappears. The relevant time window must extend beyond 2023 using comparable later trade vintages and HS mappings. Use 2017–21 cohorts as historical benchmarks, with time-varying demand and reporting qualification. Treat simultaneous country and exchange-rate shifts as alternative explanations.

The independent producer panel should record whether the firm still has productive fixed assets, technical workers, local suppliers and non-original customers. Define a fixed baseline producer cohort including firms that exit; report entry of new domestic producers separately. Net local jobs and VA can be positive even if the original trade link disappears. A finding that link persistence is high but domestic persistence is low would support the commercial network channel without proof of a counterfactual. A positive local persistence result would motivate deeper causal study of conversion rather than automatic upgrading claims.

# Study VI protocol: graph spillovers and supplier formation

## Reconsidering the network hypothesis

Our findings include a product-space validation where recursive graph measures did not show a robust incremental advantage, as well as a graph-based restriction response with a weak two-step estimate. A more complex graph is not inherently a stronger scientific approach. Existing trade graphs link products and countries; they do not contain actual domestic buyer-supplier transactions. Product co-export can reflect common intermediaries, demand changes, or statistical composition rather than transferable technology. The literature on supplier spillovers and input specificity gives a concrete test that we can attempt if a new network is observed.

Define separate layers: commercial edges from customs; productive edges from invoices or input-output relations; financial edges from ownership or lender relationships where authorized; and institutional edges from documented agreements or authority. Keep units and direction distinct. A multilayer model should estimate the contribution of each layer through an ablation, not sum arbitrarily normalized centralities into a country score.

## Predetermined network and exposure mapping

Let $W^0$ be a directed pre-shock buyer-supplier matrix of row-normalized exposure weights, with explicit missing-data treatment; let $z$ denote a vector of direct firm or industry opportunities. Construct direct exposure $z_i$, one-step exposure $(W^0 z)_i$ and two-step exposure $((W^0)^2 z)_i$. For a fixed graph, a linear propagation scenario is

$$u=(I-\rho W^0)^{-1}z,\quad |\rho|<1.$$

This is well-defined for a row-stochastic matrix with spectral radius one and absolute damping below one. It describes a mathematical propagation scenario, not an estimate of the general equilibrium response. A nonlinear input-specific bottleneck may invalidate additive propagation. Infer parameters only on a valid pre-specified sample with independently observed outcomes. Estimate direct and indirect exposure jointly, account for common shock origins, and distinguish incoming from outgoing edges. Record whether the graph is a transaction network, technical matrix or shared destination projection.

An original extension would compare the commercial graph with the subsequent local supplier network: do new trade intermediaries create direct local purchase edges, and do their suppliers increase local VA, employment or quality? The main target would be the reduced-form spillover contrast in initially unexposed suppliers connected through baseline purchasing links, not a causal effect of a post-shock edge. Post-shock links are outcomes and cannot be fixed as exogenous weights. If firm-level identifiers cannot be linked ethically and legally, use aggregate input-output networks where available and clearly narrow the scope to sector exposure.

## Validation and nulls

Compare a scale/industry benchmark, direct exposure, simple weighted neighbor exposure and fixed recursive exposure on identical holdout rows. Include an appropriately degree-preserving permuted graph as a topology diagnostic, not a random-assignment p-value. Report common-sample error, calibration, coverage and leave-large-node-out robustness. Only call the network model useful if it adds information beyond simpler baselines and its additional complexity survives out-of-time tests. Report failure if no improvement. Test sensitivity to direction, overlapping paths and correlated shocks; separate confidence intervals from deterministic network scenarios. The network opportunity is thus substantively novel only if we can demonstrate independent productive link formation, not because graph terminology is uncommon in a country study.

# Study VII protocol: institutions and the conversion of external opportunities

## From national labels to a specific institutional mechanism

The earlier grouping comparison compares three EAEU economies and four other exporters, and the GSP analysis uses preference withdrawal. These establish institutional relevance but not the effect of institutional quality. The observed group permutation rank is not a randomized institutional design; membership correlates with political geography and economic specialization. The industrial statutory screen has code harmonization issues. We should not use this sample to regress a national perception index on the gap and interpret a small p-value as governance causality.

Select one mechanism that can be measured independently and affects the ability to convert commercial opportunity: access to internationally recognized certification and testing, customs administrative processing, contract enforcement, targeted supplier finance, or workforce training. These are candidate interventions, not existing Armenian reforms verified in this book. Their feasibility differs. For each, determine whether there is a dated change, eligibility rule, rollout order, actual compliance, and available pre-treatment outcomes. A customs procedure may also change what is observed in the overlap proxy, which necessitates a separate measurement validation.

## Designs in order of credibility

First seek a documented reform with rule-based eligibility, plausibly as-if random near a threshold, or a staged rollout whose ordering is unrelated to expected productive trends after conditioning. If assignment genuinely follows a cutoff, implement regression discontinuity with density/covariate checks, bandwidth sensitivity, no manipulation and local interpretation. If it is staggered, implement group-time comparisons with no anticipation and credible untreated cohorts. Do not claim a discontinuity before obtaining the assignment record. If a partner agency is willing, a randomized encouragement or phased supplier-development pilot could directly test an institutional service. Budget, ethics, consent and assignment must be approved before enrollment.

For a candidate interaction design let $Z_i$ be a predetermined external trade exposure and $H_i$ independently measured baseline access to a service. Estimate a reduced form with $Z_i$, $H_i$ and their interaction; industry and regional fixed effects where support permits. The interaction coefficient equals causal complementarity only if joint assignment and exclusion conditions hold, and baseline institutional access is usually selected. A randomized encouragement for certification support, with trade exposure measured before assignment, allows an ITT moderation test. Measure actual service take-up separately and predeclare heterogeneity groups. Report the intervention's direct effect and harms as well as conversion outcomes.

A well-identified finding about one concrete service would be more informative than a large cross-country index regression. Cross-country evidence remains valuable for external validity and for selecting cases; it cannot substitute for assignment. A credible institutional complementarity result would connect political economy, industrial policy and the conversion stock model in a way that broad exposure measures cannot.

# Study VIII protocol: strategic autonomy and the welfare frontier

## Distinguishing gross revenues from feasible options

The existing constrained export frontier and multiplex shared-capacity experiments are a theoretically coherent foundation. The earlier conditional estimate of USD 219.6m replacement shortfall at a 30% Russia cap, falling to USD 70m at expanded capacity, depends on historical headroom assumptions and imposed caps. The diversification paradox arises when reducing exposure to one major partner forces greater use of another under binding constraints. These are implications of a feasible set, not predictions of actual revenues or national utility. Existing holdouts showed that internationally calibrated headroom did not generalize consistently to Armenia. The next model must treat capacities as uncertain and allow local income and essential inputs to matter independently.

Define prospective export allocations $x_{pj}$, essential import allocations $m_{kp}$, domestic value-added share $v_p$, marginal prices/costs $c_{pj}$, and capacity set $\mathcal{F}^{\omega}$ conditional on a scenario $\omega$. Product balance, shared partner capacity, transport eligibility and an essential demand floor are constraints. Let $L(x,m;\omega)$ represent lost domestic income and welfare-relevant shortage or adjustment cost under scenario $\omega$. A robust decision is

$$\min_{x,m}\max_{\omega\in\Omega} L(x,m;\omega), \qquad (x,m)\in\mathcal{F}^{\omega}.$$

This is a conceptual robust optimization; the observed experiments use revenue and capacity, not this fully specified welfare loss. If reallocation is possible after the shock, use a two-stage model: pre-shock diversification investments and contingent post-shock flows with explicit recourse. Perfectly adaptive allocation overstates flexibility when switching requires time and sunk cost. Model price/quantity response, partner capacity uncertainty and common underlying supplier bottlenecks. Treat independently essential access, local income, fiscal cost and employment as separate objectives rather than assigning opaque arbitrary weights.

A practical extension is a Pareto frontier between expected local VA, max-stress shortfall and essential unmet demand, computed under predeclared scenarios. Use value-added ranges from independent accounts or firm records, not the overlap factor as an observed value-added share. A multi-objective optimization can identify dominated plans without an imposed social-welfare weight. If actual social costs of shortages and adjustment cannot be estimated, label outputs feasibility or accounting scenarios. Use historical shocks as out-of-time stress backtests; a scenario is useful for policy even if a point forecast is unreliable, provided input uncertainty and feasibility assumptions are disclosed.

The research question becomes whether observed commercial growth improves options under plausible disturbances after accounting for the changing source of trade and the costs of productive switching. A growth path can raise income and increase vulnerability simultaneously. The same data cannot adjudicate political autonomy directly. The economic frontier should feed into issue-specific bargaining analysis, not a numerical sovereign-independence score.

# Study X protocol: sector selection and industrial policy additionality

## What is actually known about sectors

Centered gap attribution highlights electrical equipment, machinery and vehicles as key topics for measurement. This is not a recommendation to manufacture every high-complexity product in Armenia. Those chapters may be sensitive to reclassification, input imports and small domestic baselines. Existing domestic production indices and employment reveal heterogeneous patterns and the need for verified industry mappings. The foil case offers actual sector production experience and buyer concentration; the mining case offers cash, fiscal and financing records; development finance offers a prospective intervention design. These domains are excellent case studies because they expose different constraints rather than because all have demonstrated high policy returns.

The literature on self-discovery and modern industrial policy suggests first investigating market failures and feasible experimentation. Possible tools include technical certification, supplier matching, training, equipment finance, infrastructure and selective support. Each addresses a different constraint. A policy designed for export-network entry will not necessarily resolve a technical bottleneck. A policy that assists an incumbent high-margin trader can redistribute rents without increasing productive capacity.

## Evidence-based sector screening without an arbitrary index

| Dimension | Preferred independent indicator | Current evidence/gap |
|:--|:--|:--|
| Current domestic capability | Physical output, workers, plants, qualifications | Existing UNIDO and ArmStat partial data, harmonization unresolved |
| External opportunity | Predefined accessible demand and buyer feasibility | Trade structure, market access and conditional capacity scenarios |
| Local value capture | Domestic VA and local supplier purchases | Firm accounts in case studies, inadequate broad origin coverage |
| Conversion feasibility | Capital, skills, energy, certification and supply constraints | Requires targeted firm/industry surveys and cost data |
| Resilience | Alternative customers/sources and shared bottleneck stress | Existing conditional frontiers; independent validation necessary |
| Incremental policy benefit | Counterfactual jobs, VA, investment and net costs | Existing foil effect sign unidentified; prospective pilot required |

This screen produces an evidence profile, not a ranking until the necessary data exist. Exclude unsupported sectors from a policy shortlist or show their missingness. Test high-gap sectors against established domestic capability and a low-gap control group. This avoids targeting an industry solely because its gross exports experienced the largest commercial shock.

Let treatment be access to a specific support service, $Y_i(1)$ and $Y_i(0)$ the firm's potential local VA or other predeclared outcome, and $C_i$ public and administrative costs. A randomized pilot could estimate intent-to-treat differences and separately measure uptake. Incremental net local benefits should subtract incremental costs and account for displacement, leakage and fiscal opportunity cost. Do not add wages to value added if the latter already includes labor compensation. Gross export revenue, tax revenue and local income must not be double-counted. Counterfactual construction in a retrospective support case is highly sensitive, as the foil sensitivity interval demonstrates.

The Kajaran/data-request work is a model for designing a field study before observing its outcomes. A pilot may require public agency and firm participation, voluntary data access and administrative feasibility. It should define the sampling frame, enrollment, assignment, primary outcome, follow-up, spillovers, noncompliance and missingness before funding disbursement. No commitment from firms or agency approval is implied.

## Publishable decision protocol

Complete the measurement study first and use it to identify where further data are most informative. Run a small predeclared producer/supplier survey or confidential linked administrative study, not a broad subsidy programme based on PCI ranking. If a pilot shows credible local value gains net of cost, compare its generalization to other sectors and assess equilibrium displacement. If effects are imprecise, report uncertainty and the required sample; if net gains are negative, stop or redesign the instrument. Industrial policy succeeds when it increases valuable feasible capabilities relative to a counterfactual, not because it makes the trade dashboard look better.

\newpage
