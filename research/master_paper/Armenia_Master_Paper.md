---
title: "Dependent Growth and Strategic Autonomy"
subtitle: "Trade networks, commercial sophistication, productive capabilities, institutional shocks and the cost of adjustment: evidence from Armenia"
author: "Harutyun Hakobyan"
date: "27 December 2026 | Master working paper, version 1.0"
lang: en
documentclass: article
papersize: a4
fontsize: 11pt
geometry: "top=25mm,bottom=25mm,left=25mm,right=25mm"
mainfont: "Latin Modern Roman"
sansfont: "Latin Modern Sans"
colorlinks: true
linkcolor: "blue"
urlcolor: "blue"
toc: true
toc-depth: 2
numbersections: true
header-includes:
- \usepackage{booktabs,graphicx,microtype,fancyhdr}
- \usepackage{longtable}
- \setlength{\parindent}{0pt}
- \setlength{\parskip}{5pt}
- \setlength{\headheight}{15pt}
- \pagestyle{fancy}
- \fancyhf{}
- \fancyhead[L]{\small\sffamily DEPENDENT GROWTH AND STRATEGIC AUTONOMY}
- \fancyhead[R]{\small\sffamily WORKING PAPER}
- \fancyfoot[L]{\small\sffamily 27 DEC 2026}
- \fancyfoot[R]{\small\sffamily\thepage}
- \renewcommand{\headrulewidth}{0.3pt}
- \setcounter{secnumdepth}{2}
---

\newpage

# Abstract {-}

How can a small open economy experience rapid export expansion while its ability to adjust to external disruptions, or its domestic productive capacity, remains constrained? This study develops an integrated framework for **dependent growth** and evaluates it using Armenian trade, institutional, industrial, financial and diplomatic data. The research combines historical product-level bilateral trade, preference-margin treatment assignments, monthly EU trade, network-based exposure and substitution measures, counterfactual stress tests, fixed-reference export sophistication, industrial output and employment, and corporate case studies. Gross merchandise exports in the working BACI panel rose from USD 3.709 billion in 2021 to USD 9.019 billion in 2023. A same-product import/export overlap screen increased from USD 354 million to USD 2.658 billion; it is a sensitivity measure, not an estimate of re-exports. Holding sector sophistication weights fixed at their 2017–19 levels, the difference between gross and fully overlap-discounted scores rose from 0.087 to 0.649. Precious metals and stones, electrical equipment, machinery and vehicles account for 88.7% of that increase. Domestic production and employment measures do not uniformly corroborate the change in export composition. Across seven exporters, the EAEU group's gap rises after 2022, but the observational design and small number of countries preclude causal attribution.

The paper also revisits the withdrawal of EU GSP+ preferences and the dated 2022 restrictions on exports to Russia. Preference-exposed Armenian exports grew substantially and became more Russia-concentrated; tariff regressions do not robustly isolate graduation. A legally motivated transition-deadline pilot detects sharp direct EU-to-Russia contraction, but placebo failures, product-code scope and intermediary estimates prevent a causal claim about Armenian diversion or industrial transformation. Historical shock instruments, graph propagation, predictive models and a statutory employment screen yield mixed or imprecise results. Linear programming and maximum-flow experiments quantify conditional replacement shortfalls and expose a diversification paradox: reducing concentration can force additional reliance on another partner when capacity constraints bind. Corporate evidence from foil and mining illustrates the difference between commercial recovery and domestic value added, fiscal additionality or financing effects. The contribution is a unified, falsifiable measurement and identification framework, not the discovery of regional trade diversion or an identified causal effect on political autonomy.

**Keywords:** asymmetric interdependence; economic complexity; trade diversion; export survival; industrial transformation; strategic autonomy; Armenia; network economics; causal identification.

**JEL:** F13, F14, F15, F52, O14, O24, C21, C61, D85.

**Research status:** AI-assisted research and synthesis; preliminary, not preregistered or peer-reviewed. The paper integrates three earlier manuscripts and archived project outputs, pinned to Git snapshot `878aa9c4401c91efadd436862f81d58936b32b51`. It does not represent a new full econometric replication. Source and methods are identified throughout; appendix B gives a reproduction index.

\newpage

# Executive research findings {-}

The research programme has moved from a political event-monitoring platform to an empirical political economy of economic dependence. Its central question is whether growth strengthens the productive and institutional outside options of Armenia, or whether the measured growth is concentrated in trade relationships whose disruption would be costly.

| Finding | Quantitative evidence | Evidence status |
|:--|:--|:--|
| Post-2022 export expansion | USD 3.709bn (2021) to USD 9.019bn (2023), +143.2% | Descriptive BACI accounting |
| Intermediation sensitivity | Overlap USD 0.354bn to USD 2.658bn; 9.5% to 29.5% of gross exports | Screening proxy, not verified re-exports |
| Commercial sophistication gap | 0.087 to 0.649 fixed PCI units | Exact decomposition, conditional on discount |
| Sector concentration of gap | HS71, 85, 84, 87 explain 88.7% of net gap change | Accounting identity, not causal contribution |
| Domestic transmission | Electronics employment −50.7%; machinery +11.0%; vehicles 2 to 23 workers | UNIDO observations; comparability audit required |
| Cross-country gap | EAEU minus comparison change +0.254; permutation 1/35 | Descriptive, not randomized |
| Tariff exposure | Cohort Russia share 24.15% to 44.40%; controls 14.58% to 15.98% | Strong descriptive contrast; causal tariff effect unresolved |
| Dated restriction pilot | Direct Russia PPML −3.806 log-link; Armenia −0.042 (p=.880) | Direct contraction; placebo and scope limitations |
| Statutory industrial screen | 2021–23 employment coefficient +1.984 (p=.160) | Not statistically decisive; concordance invalid for legal treatment |
| Adjustment frontier | USD 219.6m shortfall at 30% Russia cap; USD 70.0m at expanded capacity | Conditional model, not welfare or forecast |
| Political leverage | Recurring-title UN voting contrasts highly sensitive | No causal leverage established |

The most defensible substantive claim is that gross exports, measured export sophistication, domestic productive development and strategic flexibility are distinct outcomes. We observe divergence among them in Armenia. The exact numerical overlap adjustment and sector attribution provide a measurable expression of this divergence, while the independent industrial series limit overly optimistic interpretations. The causal contribution of each simultaneous shock remains unresolved.

The paper retains unsuccessful models on purpose. In particular, favorable international headroom holdouts do not generalize to Armenia; concentration alone does not reliably predict losses; recursive graph features offer no robust incremental advantage; the GSP+ destination triple-difference solver fails its tolerance; the crude statutory industrial screen cannot be interpreted as legal treatment. These are not peripheral footnotes. They identify what further data and design changes must achieve.

\newpage

# Introduction

Economic development is conventionally evaluated through indicators such as real GDP, exports, productivity, diversification and industrial employment. These measures are useful, but they can move differently. A rapid increase in exports could emerge from increased domestic capability, rising international prices, redirected transit trade, a change in foreign demand, or the relocation of firms. Each generates a different counterfactual when access to a major partner is interrupted. A growth statistic alone cannot adjudicate among them.

Armenia is an informative case. Its trade, finance and institutional relationships connect it to large neighbouring markets while its own economy is relatively small. Its geography and economic institutions imply that alternative commercial links can differ substantially in their adjustment costs. The 2022 period combined several shocks: loss of EU GSP+ preferences, the war in Ukraine and related sanctions, relocation and changes in demand, exchange-rate movements, and changes in the wider regional economic environment. These simultaneous changes create a substantive opportunity for research but are also an identification problem.

The programme began by collecting political events and mapping international relationships. Early work on strategic dependency examined the distribution of trade and the possibility that commercial links generate political bargaining power. It then moved to narrowly specified products, historical disruptions, tariff schedules, quantitative network measures, and firm accounts. This version adds a systematic distinction between **commercial sophistication** and **productive capability**, and brings domestic industrial evidence into the same research design.

## Research questions

1. **Measurement:** Can export growth and a rising sophistication score occur without corresponding domestic industrial transformation?
2. **Mechanism:** Which products, destinations, and historically established trade relationships explain the observed growth and sophistication gap?
3. **Institutions:** Do external policy shocks change the allocation of trade and its domestic transmission, after accounting for confounding shocks?
4. **Adjustment:** Do concentration, substitution headroom, covariance and indirect network exposure improve our ability to explain or predict vulnerability? What conditional trade-offs arise when reallocation is constrained?
5. **Political economy:** Do commercial and productive dependencies alter the costs of politically feasible policies? Does observed diplomatic behaviour support a broad alignment hypothesis?
6. **Policy:** How should decision makers evaluate export support, diversification, industrial upgrading and development finance without confusing gross revenue, local income and causality?

## Contribution and roadmap

The contribution is integrative. The project does not claim to invent the Herfindahl index, economic complexity, shift-share estimation, maximum flow, or evidence that regional trade changed after 2022. Instead it connects these literatures through a common distinction between what is traded, what can be produced domestically, and what can be replaced when a relationship is disrupted.

Sections 2–4 develop the theoretical framework and methods. Sections 5–10 examine trade restructuring, institutional shocks, intermediation, persistence, the sophistication gap and domestic transformation. Sections 11–13 examine comparative shock evidence, predictive network models and conditional adjustment frontiers. Sections 14–15 connect political association and corporate evidence to the broader framework. Sections 16–18 interpret implications, define the next identification strategy and conclude. The appendices organize the extensive empirical archive into reproducible modules and provide additional numerical tables.

The paper deliberately separates **descriptive accounting**, **conditional econometric associations**, **predictive tests**, **optimization scenarios** and **causal identification**. The first four are useful even when the fifth is not established; none is a substitute for it.

# Theoretical and literature foundations

## Asymmetric interdependence and outside options

Hirschman (1945) established that international trade can be a source of influence because trading relationships vary in their costs of interruption. That mechanism is about asymmetry, not simply the magnitude of the relationship. A small exporter may derive a substantial fraction of its income from an importer that regards its purchases as marginal. Keohane and Nye (1977) distinguish sensitivity to immediate changes from vulnerability after policy adjustment. A country can be highly sensitive to an interruption yet possess affordable substitutes; another country may suffer persistent costs even if the initial shock appears modest.

Williamson's (1985) transaction-cost perspective provides a microfoundation: specialized equipment, certification, contract enforcement, distribution systems, financing arrangements and accumulated commercial knowledge create relationship-specific capital. A trade edge is more than a spot-market transaction. Fixed costs of entering another market help explain why concentrated trade may persist even when alternatives exist in aggregate statistics. Conversely, relationships that appear concentrated by value may be easily substituted when the product is standardized and markets are deep.

The implication for the Armenia project is that exposure is not automatically dependence. Dependence is a conditional property of a feasible adjustment set. A measured trading partner might be replaceable by another intermediary, while an apparently diversified supplier base could share a common underlying bottleneck.

## Network power and institutional rules

Farrell and Newman (2019) emphasize the institutional control of network hubs: informational or market-access positions can facilitate coercive power when jurisdictions can exercise authority. Network centrality without legal and institutional control is not equivalent to weaponized interdependence. A bank settlement currency, a customs reporting partner, a large buyer and a controlling state are different layers.

Production-network research (Acemoglu et al., 2012; Barrot and Sauvagnat, 2016) further suggests that aggregate effects depend on input specificity and network position. An economy's technical production linkages cannot be inferred from merchandise trade shares alone. A bilateral trade graph is useful for constructing exposure and commercial substitution measures, but a graph of actual domestic input–output relationships is necessary to infer structural propagation between industries.

Policy-induced changes in access may alter both the direct edge exposed to a restriction and third-country outcomes. The distinction between direct treatment and equilibrium spillovers matters for identification: unaffected-looking control destinations can receive the diverted demand. Haidar (2017) studies export deflection under sanctions; Chupilkin, Javorcik and Plekhanov's Eurasian Roundabout research addresses regional intermediary trade. The present study takes that work as a benchmark rather than a novelty claim. Its additional question is whether commercially sophisticated exports reflect an expansion of domestic productive activity and adjustment capacity.

## Complexity and productive capabilities

The economic complexity approach associates the composition of country exports with the capabilities required to produce them. Hidalgo and Hausmann (2009) use the country–product matrix to reveal information that GDP per capita and simple export diversity cannot fully capture. The interpretation relies on exports revealing productive capabilities. When the observable export edge is shaped by an imported product subsequently resold abroad, a commodity price spike or trading intermediaries, that relationship may weaken.

This is why the paper uses the term **commercial sophistication** for an export-value-weighted sector score. A fixed-reference calculation isolates the changes in composition from changes in the reference scores. A discount of overlapping imports and exports is an intentionally transparent sensitivity experiment. It does not purport to estimate national value added or recover the true economic complexity index of production. The empirical target is the adequacy of the export signal, not the invalidation of economic complexity as a theory.

## Econometric principles and falsifiability

Santos Silva and Tenreyro (2006) motivate Poisson pseudo-maximum likelihood in multiplicative models with zero trade and heteroskedasticity. An observed significant coefficient may still reflect selection or misspecified controls. The historical analysis draws on shift-share identification (Borusyak, Hull and Jaravel, 2022), where predetermined shares interact with external shocks; exogeneity must be defended at the shock level or by an alternative valid design. Freezing shares avoids one mechanical source of endogeneity but does not by itself establish the exclusion restriction.

Three distinct tests must be reported. A causal estimate asks what would have happened absent treatment; a predictive test asks whether historical features add out-of-sample information; an accounting identity asks whether the calculated changes add up. A model can succeed at any one and fail at the others. Null results can be informative when precise; imprecise non-rejections do not establish equivalence.

## Competing hypotheses

| Mechanism | Testable implication | Empirical discriminator |
|:--|:--|:--|
| H1: concentration | Greater concentration increases subsequent disruption losses | Incremental out-of-sample accuracy vs size/sector controls |
| H2: substitution capacity | Historically feasible alternatives reduce conditional loss | Headroom and realized recovery holdouts |
| H3: institutions | Dated external market-access changes alter flows | Stable product codes, legal timing, direct effect, pretrends |
| H4: network propagation | Indirect exposures add information beyond immediate links | Common-sample recursive benchmarks |
| H5: dependent growth | Gross sophistication increases relative to adjusted score | Fixed weights, exact sector decomposition, discount sensitivity |
| H6: productive transformation | Export upgrading maps into local output, jobs and real value added | Matched activity classifications and domestic outcomes |
| H7: political leverage | External shocks change feasible policy choices through economic costs | Distinct shock, documented bargaining, comparable political outcomes |
| H8: fiscal/financial additionality | Support increases counterfactual local benefits net of costs | Credible firm/plant counterfactual or randomized rollout |

These hypotheses summarize a research programme that evolved as evidence was collected. They are retrospective organizing principles, not preregistered hypotheses.

# Formal framework

## Trade graph, composition and exposure

Let $X_{cpdt}$ be nominal exports of exporter $c$, product $p$, to destination $d$ at time $t$; $M_{cpot}$ denotes imports from origin $o$. Let $X_{ct}=\sum_{p,d}X_{cpdt}$ and define destination weights $w_{cdt}=\sum_p X_{cpdt}/X_{ct}$. The Herfindahl index and effective number of destinations are

$$H_{ct}=\sum_d w_{cdt}^2,\qquad N_{ct}^{\mathrm{eff}}=1/H_{ct}.$$

Commercial growth from $t_0$ to $t_1$ is $g_c=\log(X_{ct_1}/X_{ct_0})$. The word dependence is reserved for exposure that cannot be adjusted at acceptable cost. HHI is scale-invariant, but does not capture absolute value at risk, covariance, product essentiality, or control over settlement and logistics.

For a disrupted set $D_s$, gross value initially at risk is $L_s=\sum_{p,d\in D_s}X_{cpdt}$. With feasible replacement $R_s^*$,

$$V_s^{\mathrm{gross}}=\frac{L_s-R_s^*}{L_s},\quad L_s>0.$$

This measure is conditional on the specified feasible set, not a forecast of welfare losses. A fixed-cost exporter may change destinations only when expected market revenue exceeds entry costs; thus past positive sales indicate demonstrated access, not an assured option.

## Welfare and political autonomy

Let $x^0$ be a vector of allocations and $\mathcal F(s)$ the feasible set under disruption $s$, incorporating physical, financial, legal, contractual and logistical constraints. A conceptual domestic welfare objective is

$$W^*(s)=\max_{x\in\mathcal F(s)}\{DVA(x)-C(x,x^0)\},$$

where $DVA$ is domestic value added or another explicitly chosen domestic benefit and $C$ includes adjustment costs. When baseline welfare is positive,

$$V(s)=\frac{W^*(0)-W^*(s)}{W^*(0)}.$$

An observed disruption might create new opportunities, so $V(s)$ is not necessarily positive when the objective and feasible set change. No welfare function or dollar-to-welfare converter is estimated in the current study. Political autonomy can be conceptualized as the ability to choose policies $a$ from a feasible set $\mathcal A$ without incurring intolerable costs. If a policy changes the set of feasible trade and finance arrangements, the associated $W^*(s(a))$ may alter its economic cost. The decision maker's preferences, constraints and bargaining outcomes are not identified by trade flows.

**Proposition 1 (monotonic feasibility).** For identical objective $f$, if $\mathcal F_1\subseteq\mathcal F_2$, then $\max_{x\in\mathcal F_1}f(x)\leq\max_{x\in\mathcal F_2}f(x)$.

*Proof.* Every allocation feasible in the smaller set remains feasible in the larger one. Taking the maximum over a superset cannot decrease the optimum. This establishes that tightening a dependency cap weakly lowers the optimized gross revenue in a fixed scenario, independently of any causal claim.

**Proposition 2 (non-additive loss is possible).** If two disruptions share a constrained replacement market, adding stand-alone losses can understate a joint loss. Two sources each supply ten units and one alternative can provide ten. Either single removal is replaceable; removing both leaves ten units unmet. This is a counterexample to additive stress testing, not a general theorem that joint losses always exceed stand-alone losses.

## Commercial versus productive sophistication

The conventional country–sector revealed comparative advantage is

$$RCA_{cst}=\frac{X_{cst}/\sum_j X_{cjt}}{\sum_i X_{ist}/\sum_{i,j}X_{ijt}},\qquad A_{cst}=\mathbf 1[RCA_{cst}\geq1].$$

With diversity $k_{c0}=\sum_s A_{cs}$ and ubiquity $k_{s0}=\sum_c A_{cs}$, the country similarity operator is

$$T_{cc'}=\frac{1}{k_{c0}}\sum_s\frac{A_{cs}A_{c's}}{k_{s0}}.$$

The second eigenvector of this normalized operator, oriented consistently with diversity and standardized within year, gives the coarse country ECI benchmark. Sector PCI scores derive from the country vector via the associated bipartite operator. This implementation works at HS2 (96 sectors) rather than the finer standard HS6 detail; the country coverage is about 192–198 per year.

Define a same-product overlap screen $o_{cpt}=\min(M^{\neg R}_{cpt},X^R_{cpt})$, where $R$ denotes Russia. This is the smaller of contemporaneous non-Russian imports and Russian-bound exports under the same HS code. Aggregate $O_{cst}=\sum_{p\in s}o_{cpt}$. Define discounted values $\widetilde X_{cst}(\delta)=X_{cst}-\delta O_{cst}$, where $\delta\in[0,1]$. This is a scenario parameter, not a fitted domestic-content share. Set $\bar q_s$ to the average sector PCI in 2017–19. With common support $S$, the weighted scores are

$$C^G_{ct}=\sum_{s\in S} w^G_{cst}\bar q_s,\quad
C^{A}_{ct}(\delta)=\sum_{s\in S} w^A_{cst}(\delta)\bar q_s,$$

$$w^G_{cst}=\frac{X_{cst}}{\sum_{j\in S}X_{cjt}},\qquad
w^A_{cst}=\frac{\widetilde X_{cst}(\delta)}{\sum_{j\in S}\widetilde X_{cjt}(\delta)}.$$

The **commercial sophistication gap** is

$$G_{ct}(\delta)=C^G_{ct}-C^A_{ct}(\delta)
=\sum_{s\in S}\bar q_s (w^G_{cst}-w^A_{cst}).$$

As weights sum to one, adding a common constant to all fixed weights does not change $G$. The gap is a change in the composition of the basket when the overlap is discounted. It can be negative, for example if the discounted products are systematically low sophistication. A positive gap means the overlapped part has a higher score than the residual basket, not that sophistication is fraudulent.

**Proposition 3 (exact attribution).** Holding common support and reference weights fixed, the change in $G$ between two years is the sum of the signed changes in each sector's contribution. There is no residual except numerical rounding. The signed shares are not separate causal effects; they include renormalization of the basket.

An equivalent relationship writes $G$ as a function of the discounted value share and the difference in average scores between removed and retained baskets. This demonstrates that the gap can grow either through a larger overlap share or higher sophistication of the overlapped composition. A shift toward high-scoring commercial goods is not itself proof of expanded production capability.

## Risk and network propagation

For destination weights $w$ with a shock covariance matrix $\Sigma$, portfolio variance is $w^\top\Sigma w$. A factor representation $\Sigma=B\Omega B^\top+D$ permits common shocks shared by nominally different destinations. Diversification reduces independent risk but can fail when destinations depend on the same underlying source of demand, finance or technology. The risk model is a stylized benchmark; trade relationships are not frictionless assets.

For a row-stochastic historical network $P$, direct exposure $e^{(1)}=Pz$ can be augmented with $e^{(k)}=P^kz$. A related association model across two countries is

$$S^{(k+1)}=(1-\alpha)S^{(0)}+\alpha PS^{(k)}P^\top,\quad 0\leq\alpha<1.$$

In the entrywise supremum norm, multiplication by nonnegative row-stochastic matrices and their transpose in this expression is nonexpansive. The update is a contraction with factor $\alpha$, ensuring a unique fixed point for fixed $P$ and $S^{(0)}$. The mathematics ensures stability, not validity as a measure of political influence. Out-of-sample validation must test whether recursion improves on degree, direct exposure and simple agreement.

# Data, institutional setting and reproducibility

## Sources and scope

The historical trade backbone is CEPII BACI, harmonized bilateral merchandise flows. The long extraction uses HS1992 and spans 1995–2023. A separate recent HS2017 panel is used for tariff analysis; legal tariff lines use their own HS/CN revisions and cannot be equated merely by identical digits. Monthly Eurostat Comext supports EU import and EU export designs. UN Comtrade provides additional annual and monthly snapshots. These series are gross merchandise values and differ from national accounts and services trade.

| Dataset / module | Recorded coverage and purpose |
|:--|:--|
| BACI HS92 seven-exporter history | 1995–2023; 2,689,329 focal trade rows |
| Global demand/network extraction | 258.6m source rows processed; 22,363,214 edges; 22,558,637 market cells |
| BACI HS2017 | 2017–23; tariff and destination outcomes |
| Comext Armenia imports | Monthly 2017–25; 216 successful requests |
| Comext EU exports | Six destinations, 2019–24; 1,491,808 observed CN8 cells |
| TRAINS/WITS | 2019 tariff schedules, strict HS reclassification and zero-MFN validation |
| UNIDO | INDSTAT/3, INDSTAT/4, IDSB/4; 212,662 nonmissing records across datasets/variables |
| WDI | Constant-value industry/manufacturing VA, industry employment share, economy-wide productivity, 2012–23 |
| UNGA | 2,838 ballots, 541,273 compact vote records in earlier extraction |
| IMF WEO | Vintage forecast surprises for historical demand instruments |
| Firm and sector accounts | Foil producer and ZCMC financial/operating disclosures |

The primary comparative group includes Armenia (ARM), Kazakhstan (KAZ), Kyrgyzstan (KGZ), Georgia (GEO), Moldova (MDA), Serbia (SRB), and North Macedonia (MKD). The first three are the EAEU group in the analysis. This is a purposive comparison, not a random sample. It cannot support inference as if membership had been randomly assigned across countries.

Coverage figures count different units. Source rows, balanced panel cells, observations retained in regression and events are not additive. The UNIDO records overlap in industrial classifications and levels and are not unique firm observations. The global extraction excludes focal exporters from certain competitor aggregates. Missing values are retained when the source explicitly fails; however several trade balance panels treat absent cells as zero. A zero-assumed and reported-only sensitivity is essential, especially after sanctions when reporting changes might be endogenous.

## Institutional timing

The historical analysis includes the Russian economic crisis in 2014, Armenia's Eurasian integration around 2015, COVID-19, the removal of EU GSP+ preferences on 1 January 2022, and 2022 sanctions-related restrictions. Commission Delegated Regulation (EU) 2021/114 was adopted on 25 September 2020, making anticipation central to the GSP design. It removed Armenia from the relevant GSP beneficiary lists from January 2022.

The EU sanctions work uses original legal acts and candidate product coverage under Regulation 833/2014, including Article 3k and Annex XXIII. The July 2022 transitional deadline is considered as a historically dated institutional shock. Treatment must reflect legal scope, effective date and grandfathered contracts. A heading in a consolidated list is not the same thing as its date of first legal applicability. Numeric HS92 matches cannot be treated as exact CN2022 scope. This paper analyses historical aggregated trade; it does not identify individual legal compliance or onward shipment.

## Core empirical specification

For exporter $e$, product $p$ and time $t$, the generic high-dimensional panel is

$$y_{ept}=\alpha_{ep}+\lambda_{et}+\mu_{pt}+\beta(E_{ep}\times Post_t)+\varepsilon_{ept}.$$

Exposure $E_{ep}$ is constructed from a pre-event window. Exporter–product effects absorb persistent pair heterogeneity; exporter–time effects absorb exporter-wide fluctuations; product–time effects absorb common product shocks. Dynamic models replace $Post_t$ by year or month indicators. A log(1+value) transformation is used in many exploratory regressions. Coefficients then depend on the units and original level and should not be read as literal percentage changes.

For trade values with appropriate zeros, PPML estimates the conditional mean

$$\mathbb E[X_{epdt}\mid Z]=\exp(\alpha_{epd}+\lambda_{ept}+\mu_{dt}+Z_{epdt}'\beta).$$

This model does not require the dependent variable to be a count. The numerical fit, convergence, separation, effective sample and treatment support must still be checked. The project reports failed estimators rather than presenting their last iterations as valid estimates.

Most trade models cluster at HS2 or a legal-product grouping. Country-level assignment with just seven exporters and correlated shocks remains a concern. Few-cluster, shock-level, permutation and sensitivity analyses answer different questions; none rescues an endogenous treatment definition.

## Status of source integration

This master paper accesses three previous project PDFs and the current Git tree. The prior 21-page monograph provides consolidated results through the competing-exposure design; the five-page initial paper documents the GSP cohort and frontier. The current synthesis uses pinned repository tables for the later intermediation, sector complexity, export survival, industry and statutory results. Prior figures were not copied: charts here are rebuilt from derived archived tables or explicitly transcribed scenario summaries. The exact sector-addition identity was recomputed. The older case-study numbers are attributed to their original project notes and files, not represented as a new independent audit of original company financial statements.

\newpage

# Armenian export restructuring

## The gross trade expansion

![Gross merchandise export growth, Russian-bound flows and the same-product overlap screen. Source: archived intermediation/summary.csv. The screen does not identify re-exports.](figures/trade.pdf){width=95%}

From 2021 to 2023, goods exports in the BACI HS92 panel increased by USD 5.310 billion. The Russian-bound component increased from USD 788.3 million to USD 3.379 billion, while other destinations rose from USD 2.921 billion to USD 5.641 billion. These are nominal amounts and thus reflect price, quantity and composition jointly. They also reflect customs-recorded cross-border movements, not directly the location of their production.

| Year | All exports, USD bn | Russia, USD bn | Other, USD bn | Overlap, USD bn | Overlap / exports |
|--:|--:|--:|--:|--:|--:|
| 2017 | 2.614 | 0.571 | 2.042 | 0.249 | 9.5% |
| 2018 | 3.201 | 0.662 | 2.538 | 0.306 | 9.6% |
| 2019 | 3.556 | 0.744 | 2.812 | 0.253 | 7.1% |
| 2020 | 3.230 | 0.623 | 2.607 | 0.255 | 7.9% |
| 2021 | 3.709 | 0.788 | 2.921 | 0.354 | 9.5% |
| 2022 | 6.192 | 2.415 | 3.777 | 1.619 | 26.1% |
| 2023 | 9.019 | 3.379 | 5.641 | 2.658 | 29.5% |

The overlap share increases sharply and reaches 29.5% of gross exports. Full subtraction would leave USD 6.361 billion in 2023 against USD 3.356 billion in 2021; even that mechanically discounted basket grows substantially. We cannot use the subtraction to assert a domestic export value: domestic producers may import inputs in the same code, imports may be used for consumption, and inventories may cross calendar years. The estimate may also miss onward trade under a changed product classification.

The national Russian destination share is approximately 21.3% in 2021 and 37.5% in 2023 in this panel. The separate comparative HS2017 analysis reports annual-average shares of 21.79% and 37.94% in 2017–19 and 2022–23, respectively. These different time windows and source definitions should not be collapsed into a single series.

## Comparing tariff-exposure cohorts

The GSP study defines exposed products using positive predetermined preference margins and compares them with zero-MFN controls. Among products active before 2020, annual-average exports grew from USD 863.0 million to USD 2,226.3 million in the exposed group and from USD 1,807.4 million to USD 3,626.7 million in the zero-MFN group. The Russian share increased by 20.25 percentage points versus 1.40 percentage points, respectively. The descriptive difference in changes is 18.85 points.

| Group | 2017–19 exports (USD m) | 2022–23 exports (USD m) | Russia share pre | Russia share post |
|:--|--:|--:|--:|--:|
| Exposed | 863.0 | 2,226.3 | 24.15% | 44.40% |
| Zero-MFN | 1,807.4 | 3,626.7 | 14.58% | 15.98% |

The exposed cohort expanded by 158.0%, and its destination HHI rose from 0.1331 in 2019 to 0.2465 in 2023, corresponding to effective destination counts of approximately 7.5 and 4.1. However EU sales of exposed products also increased in absolute value. The evidence is not a one-for-one replacement of European orders by Russian orders. The cohort composition is not randomly selected.

| Descriptive exclusion | Difference in Russian share changes (pp) |
|:--|--:|
| All active products | 18.85 |
| Exclude HS71 | 20.76 |
| Exclude HS71, 26, 74 | 22.67 |
| Incumbent destination links only | 15.31 |
| Incumbents, excluding HS71 | 19.49 |

The positive contrast survives several sector exclusions. This reduces concern that the entire pattern depends on precious metals alone, but is not a test of parallel trends or domestic origin. The full national-basket comparison across four non-EAEU peers reports a mean −3.05 percentage-point change, against +16.15 in Armenia's Russian share (19.20 points difference). The comparator composition is not validated for a causal interpretation.

## Denominator and mirror-statistics cautions

A separate 2024–25 decomposition from the prior monograph reported a rise in the Russian share from 23.99% to 34.97% even as absolute exports to Russia declined; excluding HS71 the share fell from 54.73% to 50.34%. An apparently increasing dependency can emerge mechanically when another large export category declines. Hence both numerator and denominator should be visible in policy monitoring.

The earlier customs mirror analysis demonstrates a separate measurement problem. For rolled foil in 2025, Armenia recorded 18.239 million kg of exports to EU27, while Eurostat recorded 18.434 million kg of imports from Armenia, a difference of only 1.06% relative to Eurostat. The agreement in aggregate tonnes masks the distribution: Germany has a 71.09% share on Armenia's side versus 23.10% on the EU side; Belgium accounts for 64.20% of the latter. These are not final consumer identities.

For normalized partner distributions $a$ and $b$, total variation $TV(a,b)=\tfrac12\sum_d|a_d-b_d|$ measures the minimum normalized mass needing reassignment. The foil 2025 distributional gap is 65.78%; combining Germany and Belgium reduces it to 17.79%. The same pair is the best pooling diagnostic in eight of nine years, but was selected by searching all pairs and does not establish real shipment routes. Ferro-molybdenum gives the converse: partner distributional gap 1.14%, but Armenia reports 2.947 million kg and EU reports 1.930 million kg. These examples justify validating totals and partner assignment separately.

*Sources:* `research/identification/intermediation/summary.csv`; `research/eu_access/network/RESULTS_SNAPSHOT.md`; `research/eu_access/comparators/COMPARATIVE_FINDINGS.md`; `research/markets/README.md`; earlier monograph, sections 5 and 11.

# EU GSP+ graduation: tariff exposure and causal tests

## Treatment construction

The EU GSP+ withdrawal design is an attempt to move beyond destination shares toward actual institutional treatment. The 2019 WITS/TRAINS schedules provide scheduled preferences before graduation. HS2017–HS2022 reciprocal one-to-one mappings reduce ambiguous treatment assignments. Positive-margin lines constitute the exposed group; zero-MFN lines verified to remain zero in 2022 constitute a baseline comparison.

| Stage | Coverage |
|:--|--:|
| Strict exposed HS6 products | 2,841 |
| Valid zero-MFN comparison products | 1,016 |
| Total harmonized treatment panel | 3,857 |
| Matches with historical destination network | 2,050 |
| Monthly estimation sample | 698 products (562 exposed, 136 controls) |
| Monthly log-linear panel | 75,384 product-month observations; 71 HS2 clusters |
| PPML panel | 60,174 observations |
| Annual observed destination cells before match | 72,545 |

Scheduled margins are an intention-to-treat-style exposure, not actual tariff payments per exporter. GSP+ origin qualification, utilization, exemptions, trade remedies and other measures affect realized treatment. The earlier tariff verification examined specific selected products: free conventional duties for copper ores, 2.7% conventional for ferro-molybdenum, 7.5% for selected foil headings, and 12% for cotton garments. Wine lines were excluded from a uniform-rate assignment. The European Commission's evaluation reported 96.2% GSP+ utilization for the eligible aggregate in 2021, not each product.

The adoption date in September 2020 and the effective date in January 2022 create an anticipation interval. A post dummy alone cannot differentiate adjustment initiated before implementation from the post-period effects. The 2017–19 baseline is intended to predate both the announcement and implementation.

## Monthly models

The monthly log-linear design interacts predetermined tariff margins with period indicators, using product fixed effects and industry-by-month effects. Russian exposure interacted with time addresses differential geographic orientation. Four alternative specifications show that the coefficient is sensitive to controls:

| Outcome | Spec. | Coefficient | SE | p |
|:--|--:|--:|--:|--:|
| Positive record | 1 | 0.0050 | 0.0036 | .171 |
| Positive record | 2 | −0.0014 | 0.0019 | .470 |
| Positive record | 3 | −0.0015 | 0.0019 | .445 |
| Positive record | 4 | −0.0012 | 0.0020 | .534 |
| Log value | 1 | 0.0445 | 0.0295 | .131 |
| Log value | 2 | −0.0188 | 0.0160 | .239 |
| Log value | 3 | −0.0195 | 0.0159 | .220 |
| Log value | 4 | −0.0168 | 0.0182 | .355 |

No main tariff-post coefficient in the first monthly regressions is significant at 5%. An event-study version reports joint pretrend p=.873 and an isolated 2024 interaction −0.0343 (raw p=.0276). It does not survive multiple-testing correction. The PPML event study gives the following post-year interactions.

| Year | PPML coefficient | SE | Raw p |
|--:|--:|--:|--:|
| 2022 | 0.0080 | 0.0176 | .649 |
| 2023 | −0.0662 | 0.0509 | .194 |
| 2024 | −0.1467 | 0.1396 | .293 |
| 2025 | −0.0252 | 0.0392 | .519 |

The estimated effect is uncertain, not proven zero. The PPML and log-linear samples differ. The coefficient is an interaction with a tariff variable rather than a simple treatment dummy, so its interpretation depends on the units of the tariff margin.

## Destination-level triple difference

A more demanding destination specification models expected trade value as

$$\mathbb E[X_{pdt}]=\exp(\alpha_{pd}+\lambda_{pt}+\mu_{dt}+\beta M_p EU_d Post_t),$$

where $M_p$ is the predetermined tariff margin. With product–destination, product–time and destination–time fixed effects, the identifying variation is the differential post change in EU destinations for more exposed products. The design assumes that absent graduation, exposure would not predict those differential destination outcomes conditional on these effects.

The annual triple-difference solver produced nominal anticipation and post interactions of 0.1535 and 0.1917, but did not meet numerical tolerance. The signs cannot be used as evidence. Positive anticipation also raises an economic confounding concern. A valid next stage would reproduce the regression independently with appropriate PPML software, establish common support and separation diagnostics, distinguish anticipation and pandemic windows, and compare observed versus zero-assumed cells.

The descriptive cohort changes are robust in several dimensions but graduation is not isolated as their cause. This is central: an institutional date alone does not identify a treatment effect if contemporaneous differential shocks occur. The institutional setting supplies the opportunity for identification, not the answer.

*Sources:* `research/eu_access/TREATMENT_BASELINE.md`; `CONTROL_VALIDATION.md`; `PANEL_VALIDATION.md`; `network/RESULTS_SNAPSHOT.md`; 24 December working paper; 25 December monograph, section 13.1. Local regression tables were previously transcribed in the monograph; the present synthesis does not re-estimate them.

# Institutional shocks: 2022 restrictions, diversion and graph tests

## Annual screening designs

Initial event studies compare products screened as affected and not affected, across exporters. The five-country product panel uses 3,018 products, 96 HS2 clusters, and 105,630 balanced observations, of which 31,534 were observed. It estimates OLS on log(1+USD thousand) with exporter–product, exporter–year and product–year fixed effects; 2019 is the reference.

| Model term | 2022 | SE | 2023 | SE |
|:--|--:|--:|--:|--:|
| Armenia product × screen, OLS | .712 | .143 | .881 | .188 |
| Network interaction, OLS | 1.006 | .294 | 1.052 | .271 |
| Product screen, PPML | 1.808 | .573 | 2.478 | .678 |

These conditional associations initially motivated deeper analysis. The PPML 2018 coefficient is .722 (p=.00107), however; and incumbency is constructed using 2017–19 outcomes. The pre-period selection and strong country shocks make the results inappropriate for causal interpretation.

The seven-country institutional extension adds Armenia separately from the common EAEU interaction, expanding to 198,107 rows, 4,043 products, 96 sectors and 647 screened products. For the common EAEU effect, OLS estimates .516 in 2022 and .938 in 2023. Armenia's incremental coefficients are −.006 and −.291. PPML common interactions are 1.123 and 2.552; Armenia increments .293 and −.136. PPML pre-period tests are problematic. The Armenia-incumbency network terms .608 and .621 are not fully hierarchical: the model omits the corresponding EAEU-by-incumbency time interactions. The attenuation in Armenia-specific estimates across samples cannot be attributed uniquely to membership.

## Competing exposure specification

The broader competing-exposure exercise jointly incorporates historical EU and Russia shares, HHI, screened-product interactions and institutional group terms. Across 48 models there are 2,016 coefficients and 336 joint pretrend tests. In the full competing model with 2021 as event reference, the 2023 coefficient estimates are:

| Outcome | EAEU × screen | SE | Armenia increment | SE | EAEU pretrend p |
|:--|--:|--:|--:|--:|--:|
| All exports | .816 | .215 | .034 | .351 | .00000133 |
| EU exports | .162 | .245 | −.220 | .271 | .0160 |
| Russia exports | 1.645 | .353 | −.445 | .351 | .000749 |
| Other exports | .442 | .161 | −.031 | .352 | .00979 |

The values are log(1+value) coefficients, not percentage effects. The EAEU interactions have pronounced pretrend failures. The incremental Armenia terms are individually imprecise; this does not prove that Armenia behaves identically to other members. The 2017–19 baseline overlaps early outcome years. No common EAEU causal effect of membership is established.

The integrated design also examined equivalence bounds. A total-export estimate close to zero had a 95% interval [−.247, .294]. Two one-sided tests at margins ±.05, ±.10 and ±.20 yielded p-values .423, .287 and .099. None demonstrates equivalence at 5%. The margins are illustrative, not welfare-calibrated. A non-significant difference should not be converted into a claim of no economically meaningful effect.

## Dated transition-deadline pilot

The dated restriction design is a methodological progression: the original Annex XXIII legal coverage and transitional deadline are intended to provide more credible timing than a broad annual candidate screen. The preferred future design separates exact CN code scope, effective dates, and transitional contracts; comparison products should be never- or not-yet-restricted within comparable groups.

The existing deadline pilot contains 673 screened and 1,707 control products across 44 sectors, 728,280 rows, of which 346,407 are reported. The estimates compare legally screened and control products at the 2022 transition/deadline. The direct Russia results are large, while estimates of counterpart responses are heterogeneous and imprecise.

![Deadline 2022 post PPML estimates, reported intervals. Source: sanctions/deadline_results.csv. No estimate verifies onward shipments.](figures/deadline.pdf){width=95%}

| EU export destination | Zero-assumed OLS | Reported-only OLS | Zero-assumed PPML | PPML p |
|:--|--:|--:|--:|--:|
| Armenia | .207 | .255 | −.042 | .880 |
| Georgia | .186 | .121 | .238 | .363 |
| Kyrgyzstan | .047 | .443 | −.815 | .153 |
| Kazakhstan | .556 | .468 | .209 | .249 |
| Moldova | .237 | .002 | .227 | .295 |
| Russia | −8.169 | −4.671 | −3.806 | <.001 |

With a PPML log link, Russia's −3.806 corresponds to roughly −97.8% as a model-implied ratio for the interaction. This is direct EU export contraction, not a measured percent loss of all Russian imports or proof of a diversion mechanism. A 2021 placebo in the earlier pilot was +13.2% (p=.017). Reported-only estimates and zero-assumed estimates differ, especially for Russia; absent reporting must not be mechanically treated as confirmed zero. The pooled OLS Russia post term is −6.967 (SE .393), but pooled PPML demeaning failed after 100,000 iterations. Cross-estimator confirmation is incomplete.

Armenia's near-zero and highly imprecise PPML coefficient is crucial. A strong direct restriction effect on Russia does not imply a corresponding effect on Armenia. The available EU-side data measure exports to the reported partner, not onward movement, origin or final use. The direct result is promising evidence of a sharp contemporaneous change; placebo and scope issues mean a causal chapter is still conditional.

## Graph extension

A graph-based exposure study constructs direct and recursive terms from a frozen network. Its zero-assumed panel contains 595,600 rows, 193,507 reported cells, 2,978 products, 45 sectors and 226 nodes. Adding second- and third-step terms and HHI tests whether indirect network exposure helps explain the dated response.

| 2022 post term | Recursive model coefficient | SE | p |
|:--|--:|--:|--:|
| First-step exposure | .0313 | .0273 | .259 |
| Second-step | −.0529 | .0908 | .563 |
| Third-step | −.1165 | .2877 | .688 |
| Direct-only specification | .0384 | .0242 | .119 |

The recursive features do not yield robust incremental evidence. Adding HHI produces similarly imprecise terms; its 2022 post interaction is −.0397 (p=.170). The graph study contributes a meaningful model comparison and a null result rather than validating a general causal theory of network propagation. The historical trade network may encode comparative advantage and pre-existing demand, not exogenous spillovers.

*Sources:* `research/identification/sanctions/PRODUCT_RESULTS_INTERPRETATION.md`, `INSTITUTIONAL_RESULTS.md`, `DATED_DESIGN.md`, `deadline_results.csv`, `pooled_results.csv`, `graph_results.csv`; competing-exposure archive and preceding monograph.

\newpage

# Intermediation, link survival and value decomposition

## The overlap screen in context

Trade intermediation can increase gross exports without a proportional expansion of the local productive base. A simple diagnostic uses annual non-Russian imports and Russian-bound exports of the same HS92 product, taking their minimum. In 2023 the overlap value represents about 78.7% of Russian-bound exports in the working panel and 29.5% of all exports. This is not the estimated fraction re-exported, nor necessarily a bound: the screen can overlap genuine local production and miss inventory lags and product transformations.

The project examines matched import and export quantities and unit values. Aggregate unit values across different HS goods are not meaningful price indexes. Even product-level unit values can reflect quality mixes, contract terms, currency, physical units, and composition. Missing quantity coverage is explicitly a limitation. Without linked transaction identifiers, country of origin, customs procedure and timing, a comparison of annual values cannot prove the identity of goods.

The intermediation regression freezes pre-2019 exposure (2016–18) and uses 2019–23 outcomes with 2021 reference. Country–product, country-year and product-year structures and EAEU interactions examine whether the composition changed differentially. The results are conditional associations; institutional assignment and observed flows are not exogenous. The overlap measure is best treated as a reproducible diagnostic input into a sensitivity analysis, as in the next section, rather than a legal classification.

## Extensive and intensive margins

Is the growth driven by new product–destination links or larger incumbent shipments? Let active links in consecutive years be $A_t$ and $A_{t-1}$. The change in aggregate value decomposes exactly:

$$\Delta X_t=\sum_{i\in A_t\setminus A_{t-1}}X_{it}-\sum_{i\in A_{t-1}\setminus A_t}X_{i,t-1}+\sum_{i\in A_t\cap A_{t-1}}(X_{it}-X_{i,t-1}).$$

| Russia-bound Armenian exports, USD m | 2022 change | 2023 change |
|:--|--:|--:|
| Entry | +182.7 | +31.2 |
| Exit | −21.4 | −17.0 |
| Continuing links | +1,465.7 | +949.0 |
| Total change | +1,627.0 | +963.2 |

The majority of the value increase is accounted for by continuing links under the zero-threshold accounting definition: roughly 90.1% in 2022 and 98.5% in 2023. Extensive entry remains substantial in counts and in 2022 values, but the intensive margin dominates these changes. Entry in the decomposition is relative to the preceding period; it differs from the survival cohort's three-year absence definition.

For continuing links with positive recorded quantity $Q$ and unit value $P=X/Q$,

$$P_1Q_1-P_0Q_0=\frac{Q_1+Q_0}{2}(P_1-P_0)+\frac{P_1+P_0}{2}(Q_1-Q_0).$$

This symmetric split assigns half the interaction to each. In the Russia-bound basket, the 2022 price/unit-value component was −USD 690.0m and quantity component +USD 2,151.3m; the 2023 signs reverse (+USD 3,048.1m and −USD 2,103.3m). Large offsetting terms warrant caution: unit values vary strongly within product-level trade cells, and unmatched observations leave a residual. The decomposition is algebraically useful, but should not be read as a clean econometric price index.

## Link persistence

The survival cohort uses a product–destination link that was absent in the previous three years and crosses a threshold in the entry year. Survival means presence at the stated horizon, not uninterrupted trading; a link can disappear and reappear. The main reporting threshold here is USD 10,000. The 2022 cohort only has a one-year follow-up in BACI through 2023; the 2023 cohort is right-censored.

![Armenian link presence one year after entry, USD 10,000 threshold. Source: export_survival/survival_summary.csv.](figures/survival.pdf){width=95%}

| Entry cohort | Russia new links | Russia at +1 year | Other new links | Other at +1 year |
|--:|--:|--:|--:|--:|
| 2017 | 212 | 55.7% | 547 | 30.2% |
| 2018 | 239 | 36.8% | 632 | 32.4% |
| 2019 | 113 | 34.5% | 779 | 30.2% |
| 2020 | 128 | 54.7% | 635 | 34.2% |
| 2021 | 136 | 60.3% | 796 | 34.2% |
| 2022 | 700 | 70.9% | 1,305 | 37.4% |
| 2023 | 298 | unavailable | 1,229 | unavailable |

Russian links entering 2022 exhibit relatively high one-year presence at this threshold. This does not guarantee persistence beyond the observation window or imply domestic production investment. It rejects a simplistic characterization of every new flow as necessarily transient in the observed year, while leaving its nature and long-run sustainability unresolved. Conditional linear probability regressions face selection into entry and initial size. Threshold sensitivity is important because tiny links can enter or exit due to reporting variation.

*Sources:* `research/identification/intermediation/DESIGN.md`; `export_survival/DESIGN.md`, `survival_summary.csv`, `growth_decomposition.csv`, `estimates.csv`.

# From economic complexity to commercial sophistication

## Annual versus frozen reference

The initial HS2 complexity model constructs annual country-sector RCA matrices covering 96 sectors and about 192–198 exporting countries with minimum scale thresholds (country USD100m and product USD1m). Annual PCI produces a benchmark that moves with the international reference distribution. Comparing 2021 and 2023 under these annual weights conflates the change in Armenia's mix with the change in the sector's international score.

The fixed-reference model averages PCI over 2017–19 and holds the reference constant through 2023. This directly addresses the project's question: what would the change in composition look like if the sector sophistication yardstick did not move? The adjusted score deducts a chosen proportion of same-product overlap from gross trade. The benchmark remains HS2 and does not claim to recover an HS6 ECI or domestic capabilities.

![Armenia's gross and overlap-discounted sophistication. Fixed 2017–19 HS2 PCI weights, common sector support, full discount. Source: complexity_validation/fixed_scores.csv.](figures/complexity.pdf){width=95%}

| Year | Gross score | Adjusted, full discount | Gap |
|--:|--:|--:|--:|
| 2017 | −1.185 | −1.282 | .097 |
| 2018 | −1.141 | −1.243 | .102 |
| 2019 | −1.159 | −1.245 | .086 |
| 2020 | −1.297 | −1.386 | .089 |
| 2021 | −1.158 | −1.245 | .087 |
| 2022 | −.705 | −1.219 | .514 |
| 2023 | −.730 | −1.378 | .649 |

The gap rises by .562 fixed PCI units between 2021 and 2023. The gross score improves by .428, while the adjusted score declines by .133. The decomposition is conditional on the full discount and fixed reference; it is not evidence that true Armenian productive complexity falls by .133 standard deviations. The outcome is a weighted score on a frozen reference, not a newly standardized ECI.

## Sector attribution: which sectors account for the difference?

The approach attributes the gap exactly to $\bar q_s(w_s^G-w_s^A)$. Because removing some trade changes the denominator, even sectors with small overlap can have a nonzero contribution. This is a signed compositional accounting exercise and sums exactly over all sectors.

![Signed contributions to Armenia's 2021–23 increase in its gap. Top six chapters plus net remaining chapters. Source: complexity_validation/armenia_sector_gap_change.csv.](figures/attribution.pdf){width=95%}

| HS2 | Sector (short label) | 2021 contribution | 2023 contribution | Change | Share of net change |
|:--|:--|--:|--:|--:|--:|
| 71 | Precious stones/metals | −.0117 | .2313 | .2430 | 43.3% |
| 85 | Electrical equipment | .0026 | .1385 | .1359 | 24.2% |
| 84 | Machinery | .0058 | .0677 | .0619 | 11.0% |
| 87 | Vehicles | .0023 | .0598 | .0575 | 10.2% |
| 26 | Ores and concentrates | .0854 | .1078 | .0224 | 4.0% |
| 90 | Instruments | .0053 | .0165 | .0112 | 2.0% |
| Other | Net other 90 chapters | — | — | .0298 | 5.3% |
| Total | All chapters | .0871 | .6487 | .5617 | 100% |

The four leading chapters explain 88.715% of the increase. This is one of the programme's strongest exact numerical results. The total computed from the 96 chapter contributions matches the difference in national gap scores to floating-point tolerance. Industry statements must be more cautious: HS codes describe traded goods, not the economic activities of the producing or trading enterprise. For example, HS71 contains different precious metals and jewelry goods, while HS85 includes electrical equipment whose associated domestic activity is not a single ISIC division.

## Cross-country gap and institutional grouping

![Gap dynamics across seven exporters. Source: complexity_validation/fixed_scores.csv. Full discount, fixed reference.](figures/comparators.pdf){width=95%}

The group comparison uses Armenia, Kazakhstan and Kyrgyzstan against Georgia, Moldova, Serbia and North Macedonia. Fixed country and year effects absorb time-invariant country differences and common time changes. The model estimates group-by-year interactions relative to 2021.

![EAEU × year event study for the fixed-reference gap; 2021 omitted. Normal 95% intervals based on HC3 errors; serial correlation and nonrandom group membership remain unresolved. Source: complexity_validation/event_study.csv.](figures/gap_event.pdf){width=95%}

| Discount | Post change contrast | Permutations | Diagnostic p |
|--:|--:|--:|--:|
| 25% | .0501 | 35 | .0286 |
| 50% | .1077 | 35 | .0286 |
| 75% | .1748 | 35 | .0286 |
| 100% | .2539 | 35 | .0286 |

The strongest contrast among the 35 assignments of three treated countries to seven is the observed positive grouping according to the archived diagnostic. The p-value is the minimum attainable one-sided permutation fraction of 1/35 under the stated procedure. Exchangeability is not credible merely because one can enumerate assignments: group membership is a historically determined institutional relationship, and the countries face different conditions.

The HC3 event-study coefficients for the full discount are .228 (SE .127, p=.074) in 2022 and .280 (SE .176, p=.112) in 2023. Ordinary event-study inference does not reject zero at 5%. The result is a strong group-pattern diagnostic, not an exogenous institutional effect and not an independent replication of the Armenia-specific accounting.

## Domestic aggregate validation

The fixed-reference exercise compares the gross and adjusted measures with WDI manufacturing VA in constant dollars, manufacturing VA share, industry employment share, GDP per employed person, and broad industry VA. These indicators have different definitions. Industry employment includes activities outside manufacturing; GDP per employed person is whole-economy labour productivity. The small country sample and missing observations restrict comparisons.

| Domestic outcome | Test n | Gross RMSE | Adjusted RMSE |
|:--|--:|--:|--:|
| Manufacturing (constant dollar metric) | 24 | .074829 | .074295 |
| Manufacturing share | 24 | .983246 | .948640 |
| Industry employment share | 28 | .832589 | .874440 |
| GDP per employed person | 28 | .064024 | .064023 |
| Industry value added | 28 | .069175 | .069027 |

The retrospective holdout trains through 2019 and tests 2020–23, with lagged scores and country effects. The fixed 2017–19 reference includes future information for early training rows, so this is not a real-time forecasting validation. Units depend on the outcome transformation; RMSE comparisons should be made within outcomes, not across rows. The tiny manufacturing and productivity gains, worsening employment-share fit, and absence of strong coefficient evidence imply no general validation of the adjusted measure as domestic complexity.

At the 50% discount, the descriptive manufacturing-growth regression with gross score gives coefficient −.0083 (p=.885) and with adjusted score −.0089 (p=.883). The gross industry employment share coefficient is −1.219 (p=.043), adjusted −1.166 (p=.068), but these exploratory tests use HC3 errors without temporal dependence correction and multiple outcomes. It is not appropriate to infer causal changes from isolated significance. The aggregate outcomes are insufficient for precise attribution, leading to the industrial micro/sector work.

*Sources:* `research/identification/complexity_sector/DESIGN.md`; `complexity_validation/DESIGN.md`, `fixed_scores.csv`, `armenia_sector_attribution_2023.csv`, `armenia_sector_gap_change.csv`, `permutation.csv`, `event_study.csv`, `validation.csv`, `prediction.csv`.

# Domestic industrial transformation

## Mapping traded products to economic activities

The next stage must address the fundamental measurement question: are goods that account for the rise in commercial sophistication associated with measurable domestic production? HS is a product classification. ISIC classifies economic activities. One product may be produced by several industries, and an industry may produce many products. Gross imports and exports also contain trade in goods unrelated to the local activity that produced them.

The initial domestic comparison used a deliberately provisional many-to-many chapter proxy: HS85/90 for electronics, HS85 for electrical equipment, HS84 for machinery and HS87 for vehicles. These baskets overlap and cannot be summed. They were compared with industrial production indices sourced via ArmStatBank/data catalog recovery. The indices are chained conditional on the interpretation of previous year = 100. That definition must be confirmed from original metadata before the resulting percentages are treated as fully validated real output.

The subsequent WITS concordance acquisition mapped HS1992 codes into ISIC Rev. 3, BEC and CPC. In 2023 the map covers USD 9,019.375 million of USD 9,019.393 million in the focal export basket, or about 99.9998% of its value. This is coverage of the available mapping, not a proof of correct current industry attribution. An important missing link is Rev. 3 to Rev. 3.1: the available Rev. 3.1 to Rev. 4 bridge is usable at unambiguous division level only after establishing the former link. Numeric identity between Rev. 3 and Rev. 3.1 is not verified equivalence. Therefore the conditional bridge coverage output must not be used as if it were an official fully harmonized classification. The domestic causal screen uses INDSTAT/3 in preference to making that unverified bridge.

## Output indices and gross exports

| Provisional ISIC division | Chapter proxy | Export change, 2021–23 | Conditional volume index change | Russia share, 2021 to 2023 |
|:--|:--|--:|--:|:--|
| 07 Metal ore mining | 26 | −18.3% | −8.9% | 0.1% to 5.8% |
| 24 Basic metals | 72,74–76,78–81 | +30.7% | +90.2% | 3.9% to 14.7% |
| 26 Electronics/instruments | 85,90 | +1,683.8% | −28.5% | 46.5% to 90.9% |
| 27 Electrical equipment | 85 | +3,510.3% | −14.5% | 48.7% to 92.5% |
| 28 Machinery | 84 | +943.2% | +35.8% | 44.1% to 86.6% |
| 29 Motor vehicles | 87 | +1,258.2% | +1,091.4% | 25.7% to 84.2% |

There are very large divergences in the electronics/electrical proxies and a different pattern in vehicles and machinery. Export values are nominal USD and do not represent quantities. The conditional production index changes measure a different concept on a different scale. The table does not imply a numeric re-export fraction. It motivates further measurement and offers evidence against uncritically interpreting all commercial upgrading as production upgrading.

![Log changes for provisional gross export proxies, conditional domestic production index and UNIDO employment. Source: domestic_trade_comparison/comparison.csv and unido_panel/armenia_growth.csv. Log ratios put differently scaled outcomes on a comparable relative-change axis; they remain different concepts.](figures/domestic.pdf){width=95%}

## UNIDO acquisition and absolute outcomes

A major extension secured international industrial data with country, activity, variable, reference-year, combined activity and footnote fields. The archived coverage table sums to 212,662 nonmissing records: 87,788 INDSTAT/3, 88,365 INDSTAT/4, and 36,509 IDSB/4. These counts include overlapping aggregate and detailed activities. Duplicate keys, combined categories, differences in reporting and the presence of positive observations must be handled before constructing a panel. A note-dependent combined activity cannot simply be disaggregated to its parts.

The archived Armenia selected growth table gives the following 2021–23 levels. Monetary amounts in this table are **nominal AMD**, not constant dollars; employment counts are persons in the reported activity. The selected growth series is derived from the UNIDO response snapshot. It needs independent validation of classification, activity coverage and source footnotes.

| Activity (Rev.4 division) | Employment 2021 | Employment 2023 | Change | Output AMD bn, 2021 | Output AMD bn, 2023 |
|:--|--:|--:|--:|--:|--:|
| 26 Electronics | 1,092 | 538 | −50.7% | 10.617 | 8.530 |
| 27 Electrical | 1,323 | 1,301 | −1.7% | 24.286 | 24.005 |
| 28 Machinery | 878 | 975 | +11.0% | 10.319 | 16.049 |
| 29 Motor vehicles | 2 | 23 | +1,050% | 0.025 | 0.318 |

| Activity | Establishments change | Nominal output change | Nominal VA change | Nominal investment change |
|:--|--:|--:|--:|--:|
| Electronics | −17.3% | −19.7% | +359.7% | not comparable |
| Electrical | +25.0% | −1.2% | +137.0% | +355.7% |
| Machinery | +40.9% | +55.5% | +105.1% | +525.5% |
| Motor vehicles | +500.0% | +1,187.3% | +584.8% | unavailable |

Electronics value added is recorded as AMD8.757bn in 2023 versus nominal output AMD8.530bn. This apparent inconsistency flags possible differing definitions, reporting/coverage issues or a transcription problem. It cannot be silently interpreted as genuine productivity growth. The investment baseline in electronics is negative, making a proportional growth statistic inappropriate. Motor vehicles have a very small base: growth from two to 23 workers is real in the recorded series but is not evidence that a large-scale automotive industry emerged. Machinery shows simultaneous nominal output and employment increases, providing a counterexample to a universal "nothing is produced" story.

A credible productivity validation should compare deflated value added per worker within consistent activity and time coverage. The current archived growth data do not establish that concept. Economy-wide GDP per employed person is available but not industry-specific productivity. Industry price indexes and activity-consistent real VA and hours remain required.

## Matched activity panel

The first industry-level econometric design matches four-digit ISIC Rev. 4 IDSB trade exposures and INDSTAT industrial outcomes, freezing 2017–19 exposure. It uses country–industry, country–year and industry–year fixed effects; positive outcomes only are used and missing outcomes are not treated as zeros. Observations must include a 2021 record, post observations and at least two pre-2021 observations.

| Variable | Observations | Country–industry groups | Armenia observations |
|:--|--:|--:|--:|
| Establishments | 2,289 | 255 | 421 |
| Employment | 1,518 | 171 | 414 |
| Output | 2,198 | 254 | 414 |
| Value added | 1,860 | 210 | 25 |
| Capital formation | 1,214 | 141 | 304 |
| Wages/salaries | 1,297 | 165 | 233 |

No comparison is made across outcomes with different coverage. The baseline overlaps pretrend years; 2015–17 are pooled with the 2021 reference rather than a pure year-2021 omitted category. The Armenia interaction is incremental to the EAEU effect. The specifications are descriptive conditional associations. The mismatch in VA coverage (only 25 Armenian observations) is especially important: domestic inference on that variable cannot be given the same standing as output or employment.

## External realized-trade shock

The next design freezes 2015–17 Russia-bound export weights by HS2 within ISIC3 industries, constructs an external EU27-to-Russia realized trade contraction and uses it as a shift-share exposure. The country–industry, country–year and industry–year fixed effects aim to separate cross-industry differences in baseline exposure from common shocks. The external shock excludes the focal economies, but is a realized trade contraction, potentially driven by demand, exchange rates, supply and policy jointly. It is not a clean statutory policy shock.

![Post-period reduced-form results. Source: industrial_external_shocks/estimates.csv. Normal 95% intervals, monetary outcomes nominal USD.](figures/industrial.pdf){width=95%}

| Outcome | Post coefficient | SE | Raw p | N | Clusters |
|:--|--:|--:|--:|--:|--:|--:|
| Employment | −1.003 | .628 | .128 | 372 | 19 |
| Establishments | −.451 | .344 | .207 | 262 | 19 |
| Output | −.414 | .539 | .452 | 369 | 19 |
| Value added | .474 | .397 | .248 | 369 | 19 |
| Capital formation | 2.267 | .774 | .009 | 157 | 19 |

No employment, output or VA coefficient reaches conventional 5% significance. Capital formation is nominally significant, but the sample differs substantially and there are multiple outcomes and only 19 industry clusters. The exposure construction is not an exogenous legal shock, and shock-level inference remains unresolved. Capital formation can coexist with weak jobs/outcomes if investment is concentrated or reporting changes. It is not an identified industrial transformation effect.

## Statutory screen and employment

To strengthen policy identification, the latest workflow uses the original Annex XXIII candidate product screen and frozen 2015–17 Russian destination weights. For exporter $c$, industry $i$, and product $p$, define

$$s_{cip0}=\frac{\sum_{t=2015}^{2017}X^R_{cipt}}{\sum_{j\in i}\sum_{t=2015}^{2017}X_{cijt}},\quad Z_{ci}=\sum_p s_{cip0} g_p,$$

where $g_p$ is an indicator for the exact six-digit candidate screen. The specification holds the total preperiod Russia share $S_{ci}=\sum_p s_{cip0}$ constant and includes country and industry effects:

$$\log L_{ci,t_1}-\log L_{ci,t_0}=\alpha_c+\mu_i+\beta Z_{ci}+\gamma S_{ci}+\varepsilon_{ci}.$$

This asks whether more exposure to candidate affected products predicts differential employment changes, conditional on total Russian export orientation. The source is non-combined, two-digit INDSTAT/3 employment observations with positive levels. The corrected workflow drops conflicting keys and de-duplicates identical records. A duplicate audit records the issue rather than concealing it.

![Statutory employment screen, placebo and post windows. Coefficients and normal 95% intervals from statutory_industrial/employment.csv. Exact HS92/CN2022 legal equivalence is not established.](figures/statutory.pdf){width=95%}

| Period | Estimate | SE | p | N |
|:--|--:|--:|--:|--:|--:|
| 2018–20 placebo | .873 | 1.024 | .406 | 128 |
| 2019–21 placebo | −.422 | .834 | .619 | 127 |
| 2021–22 | −.201 | 1.266 | .875 | 129 |
| 2021–23 | 1.984 | 1.352 | .160 | 110 |

The two placebos are not significant, an improvement over designs with clear placebo failures, but they are imprecise. The post estimates do not establish an employment effect. The 2021–23 normal interval is approximately [−.67, 4.63]. A degree-of-freedom-adjusted interval would be wider. A statutory interpretation is invalid without harmonizing CN/HS revisions, original headings and legal scope. The binary screen is not the true policy treatment.

A shock aggregation diagnostic computes normalized shock weights and effective shock counts around 119–121, maximum share around 4.3–4.4%, with residual moment alignment verified by Frisch–Waugh–Lovell arithmetic. This checks that the algebraic exposure decomposition is correct. It does not certify shock independence, random assignment, shock-level standard errors or exclusion restrictions. Legal shocks are likely correlated within groups and selected by policy relevance. A more valid design must handle both.

*Sources:* `research/identification/domestic_trade_comparison`; `armstat_recovery`; `concordance_applied`; `isic_harmonized`; `unido_panel`; `industrial_transformation`; `industrial_external_shocks`; `statutory_industrial`; associated workflows.

\newpage

# International historical shocks and econometric identification

## Historical event panels

A broader question is whether similar mechanisms occur outside the immediate 2022 case. The five historical event panels cover the 2014 Russian crisis, 2015 EAEU-related integration, COVID-19, 2022 GSP+ withdrawal and 2022 restrictions. Event-specific historical weights precede events by four to six years. There are 190,606 rows across overlapping panels and 698 estimates. COVID exposure uses HHI; other exposures use destination shares. These are not identical treatments and cannot be pooled indiscriminately.

None of the five following-year total-export estimates survives global Holm multiple-test correction. In a headroom model, non-EU export associations for historically EU-exposed products do survive: .433 in 2022 (adjusted p=.0494) and .704 in 2023 (adjusted p=.00090). EAEU target-export losses in 2015–17 also survive correction; substantial pre-existing trends and the overlapping Russian crisis undermine attribution. The historical comparison makes a 2022-specific selection problem visible: many mechanisms and events can generate significant results if searched without correcting for multiplicity or examining pre-event behavior.

## Market demand response

An initial market-capacity design estimates the relationship between external destination/product demand growth and focal export performance. The contemporaneous demand coefficient is .0840 (SE .0108, p≈9.8×10⁻¹²), while the lead coefficient is −.0214 (p=.035). The lead finding challenges a simple causal interpretation. Predetermined exposure constructed from historical weights yields a coefficient .0407 (SE .0146, p=.0066), but the Armenian incremental term .0865 (p=.098) and lead specification remain exploratory. A reduced-form IMF surprise exposure of .00016 (p=.982) gives little evidence of a robust effect; one lead specification is collinear.

The demand analysis illustrates why stronger measures of market access require external shocks rather than observed demand alone. Market attractiveness can respond to supply, unobserved product quality or changes affecting the focal exporter. Historical weights are a way to freeze exposure, not a solution to selection of destination markets.

## Shift-share forecast-surprise instrument

The historical redesign uses IMF WEO forecast surprises at the destination-year level. Let $\omega_{epd,0}$ be a fixed baseline share of exporter-product $ep$ to destination $d$, and let $u_{dt}$ be an external demand surprise relative to the prior forecast vintage. Define

$$z_{ept}=\sum_d\omega_{epd,0}u_{dt}.$$

The first stage relates an observed demand measure to the instrument; the second stage relates exports to predicted demand. The exclusion restriction requires that the surprise affect focal exports only through the specified demand channel after conditioning on the model. Commodity prices, remittances, exchange rates, regional financial conditions and geopolitical changes can all violate this. Forecast surprises may also be measured with error.

The initial baseline inadvertently overlaps the placebo outcome, yielding a very strong placebo failure. In the revised design, weights are from $t-6$ through $t-4$ and two-way sector/year clustering is used. It improves the placebo but does not produce a precise IV estimate.

| Diagnostic | Initial design | Revised non-overlap design |
|:--|--:|--:|
| First-stage coefficient | .01541 | .01464 |
| First-stage p | 7.26e−12 | .00106 |
| IV coefficient | −.02483 | .04827 |
| IV SE | .13508 | .24042 |
| IV p | .855 | .843 |
| Placebo p | 1.68e−8 | .532 |

The revised estimate is near zero but its normal interval spans approximately −.42 to +.52. The absence of a precise effect is not a demonstration of no response. Excluding COVID in the initial design gives .03348 (SE .12239), another imprecise result. The revised design changes weights, sample and clustering together; the improvement cannot be attributed to just one change.

The shock-score reduced-form diagnostics aggregate residualized contributions at destination-year levels. The full-sample coefficient is .00071 (p=.882); the matched-sample value is .00865 (p=.324). These are diagnostics, not a complete shock-level IV procedure following the shift-share framework. They support retaining the historical demand analysis as exploratory rather than as the paper's causal centerpiece.

## Why exogeneity remains the priority

An externally documented shock is not automatically econometrically exogenous. An EU rule may be predetermined relative to Armenian firms yet selected for historically unusual goods, and it may coincide with demand changes. A foreign forecast error may be unexpected at one horizon but correlated with export-market prices. Institutional membership is not assigned. A credible strategy should define treatment independently of outcomes, verify timing and scope, and specify which channels are part of the treatment versus confounders. The strongest direct effect, the most explanatory proxy, and the most policy-relevant domestic outcome need not be identified by the same model.

*Sources:* `research/identification/integrated_disruptions`, `historical_shocks`, `historical_fixed_shocks`, `shock_level_identification`, `market_capacity`, `fixed_market_capacity`; previous monograph sections 7–8 and 13.

# Product space, predictive models and model rejection

## Product-space structure

The product-space benchmark constructs a global RCA co-occurrence matrix outside the seven focal economies. Three-year trailing RCA smooths temporary trade changes. For sectors $i,j$, the proximity is

$$\phi_{ij}=\min\{\Pr(A_i=1\mid A_j=1),\Pr(A_j=1\mid A_i=1)\}.$$

The density around a candidate sector $i$ is $\rho_{ci}=\sum_j \phi_{ij}A_{cj}/\sum_j\phi_{ij}$. A higher density suggests similarity to sectors in which the country currently has revealed comparative advantage. It is a commercial capability proxy, not a causal production model. Entry is next-year RCA≥1; persistent entry requires RCA≥1 in both of the next two years. Temporal splits embargo two years to avoid leakage from overlapping outcome windows.

The adjusted product-space experiment recomputes focal-country RCA features after trailing three-year overlap discounts, holding the gross global reference and proximity matrix fixed. It predicts future **gross RCA**, not domestic production. The common gross candidate universe allows fair comparison across models, though the adjusted specification has more predictors. In the 2021 holdout, full discount:

| Outcome / group | Baseline AUC | Gross network | Adjusted network | N / events |
|:--|--:|--:|--:|:--|
| Entry, all | .793 | .797 | .790 | 509 / 37 |
| Entry, Armenia | .730 | .743 | .776 | 80 / 4 |
| Persistent, all | .815 | .816 | .820 | 509 / 14 |
| Persistent, Armenia | .291 | .291 | .367 | 80 / 1 |

The Armenia entry AUC improves in the adjusted variant but has only four events; average precision falls from .252 (gross network) to .213 (adjusted) and log loss worsens from .190 to .196. Persistent Armenian entry has a single event and is not a stable test of predictive value. Pooled gains are negligible. A model should not be selected simply because one metric rises in one country-year. The observed performance is insufficient for an industrial policy recommendation.

## Substitution headroom and recovery

The historical disruption dataset contains 10,642 events. Headroom approximates the difference between peaks in alternate markets and recent sales, scaled by the dominant-market exposure. It measures demonstrated historical market capacity conditional on assumptions; it is not actual idle orders or spare production. A base model uses simple concentration and economic features, while the extended model incorporates substitution measures.

| Holdout | Baseline AUC | Extended AUC | Change |
|:--|--:|--:|--:|
| 2021 international | .7204 | .7468 | +.0264 |
| 2022 international | .7335 | .7535 | +.0200 |
| Armenia country holdout | .8005 | .7865 | −.0140 |

The international exercise provides modest predictive support. Armenia's deterioration is substantive, not a result to ignore. Historical disruptions can differ from the post-2022 shock, and country-specific commercial institutions, data quality and product composition can change the relationship between headroom and actual replacement.

A capacity-constrained product-level portfolio exercise compares historical allocations, gross-risk reallocation and substitution-risk reallocation on held-out outcomes. Across 21 exporter-year rows per model (seven countries, 2021–23), the simple mean gross loss metric is 27.131%, 26.540% and 26.458%, respectively. For Armenia the corresponding mean is 20.853%, 20.946% and 20.913%. Models can appear beneficial internationally without improving the policy target country.

![Historical and optimized allocations: realized gross loss metric in held-out years. Source: sanctions/capacity_risk_holdout.csv. Pooled and Armenia means are descriptive across test years.](figures/holdout.pdf){width=95%}

## Indirect exposures and covariance

The historical recursive network model covered only 45,477 out of 157,387 candidate observations (28.9%). The indirect exposure coefficient was insignificant, and the initial HHI interaction lost significance after adding alternatives and headroom. There is no robust evidence in this model that graph centrality or indirect exposure explains recovery better than a simple commercial alternative measure. Reducing the sample to records with network features can itself change the estimand; future comparison must be on identical common support.

Monthly bilateral totals and seven-partner growth correlations show changing regimes. The underlying data are incomplete after mid-2025. Covariance-based allocation can outperform HHI under correlated shocks, but the covariance estimation is noisy and only weakly validated. A held-out portfolio evaluation must freeze all training data before the prediction horizon and use a turnover/capacity constraint. Retrospective optimization on observed scenarios is in-sample, not real-time policy guidance.

The archived portfolio holdouts compare historical weights, HHI minimization, minimum variance and mean worst-loss portfolios. In the Armenia 2023 test the realized gross loss metric for historical allocation was .1480; HHI .1924, minimum variance .2056, mean worst-loss .1838. This falsifies the unqualified proposition that mechanically reducing concentration or sample variance improves Armenian resilience. The model still offers a way to explore trade-offs under explicit assumptions.

*Sources:* `research/identification/product_space`, `adjusted_product_space`; `sanctions/resilience_validation.csv`, `benchmark_country_holdout.csv`, `benchmark_portfolio_holdout.csv`, `capacity_risk_holdout.csv`; historical network heterogeneity archive.

# Strategic autonomy as a constrained optimization problem

## Export frontier

Rather than choosing a dependency threshold from intuition, construct a conditional feasible frontier. For product $p$, destination $d$, product total $Q_p$, alternative capacity $K_{pd}$ and Russian cap $\theta$, maximize retained gross export value:

$$\max_{x\geq0}\sum_{p,d}x_{pd}$$
$$\sum_dx_{pd}\leq Q_p,\qquad x_{pd}\leq K_{pd},$$
$$\sum_px_{p,R}\leq\theta\sum_{p,d}x_{pd}.$$

Set $Q_p$ to the exposed product cohort's 2022–23 average. Russian allocations are bounded at baseline value; alternative ceilings are the maximum observed annual flow in 2022–23 times an assumed multiplier. The experiment keeps the product totals fixed so that relaxing alternative capacities cannot generate higher aggregate product supply. The resulting objective is nominal gross export value, not profit or domestic VA.

![Strategic autonomy frontier, assumed capacity multipliers applied to historical peaks. Source: eu_access/network/RESULTS_SNAPSHOT.md.](figures/frontier.pdf){width=95%}

| Maximum Russia share | Peak | 1.25× | 1.5× | 2× |
|--:|--:|--:|--:|--:|
| 45% | 0.0 | 0.0 | 0.0 | 0.0 |
| 40% | 0.0 | 0.0 | 0.0 | 0.0 |
| 35% | 65.3 | 0.0 | 0.0 | 0.0 |
| 30% | 219.6 | 127.5 | 70.0 | 0.0 |
| 25% | 353.4 | 267.4 | 213.8 | 117.7 |
| 20% | 470.4 | 389.9 | 339.6 | 249.5 |
| 10% | 665.5 | 593.9 | 549.2 | 469.1 |
| 0% | 821.6 | 757.1 | 716.9 | 644.9 |

All entries are modeled USD millions of annual gross shortfall relative to USD 2,226.258m. For comparison, a 30% cap under baseline capacities implies about 9.9% of exposed cohort value as the conditional shortfall, versus 3.1% under the 1.5× scenario. The slope characterizes the opportunity cost of a stricter cap *in the assumed feasible set*. It is not a policy target. A zero modeled loss means the optimization can allocate the assumed revenue, not that switching is free.

A capacity improvement policy expands $\mathcal F$ only if it actually creates usable alternatives. Export certification, logistics investment and trade facilitation could do so. There is no claim that spending the shortfall amount or mechanically increasing ceilings yields these benefits. The marginal benefit must be estimated, compared with cost, and weighted by domestic content and product essentiality.

## Multiplex import stress and shared partner capacity

The import network extension models shared capacity explicitly. It uses seven selected categories: wheat, gases, packaged medicaments, fertilizers, machinery, electrical machinery and vehicles. It holds current product totals and existing links with surviving partners fixed. Additional flow is capped by historical partner-product envelopes. To avoid counting independent peaks that occurred in different years as simultaneously feasible, partner-level limits use the largest historically observed jointly summed allocation.

A continuous maximum flow connects a source to disrupted products with capacity equal to their exposure, products to surviving partners with product-specific headroom, and surviving partners to a sink with aggregate headroom. If $e_p$ is disrupted value, $a_{pd}$ additional capacity, and $b_d$ shared capacity:

$$\max_{f\geq0}\sum_{p,d}f_{pd},\quad
\sum_d f_{pd}\leq e_p,\quad f_{pd}\leq a_{pd},\quad\sum_p f_{pd}\leq b_d.$$

The uncovered amount is $\sum_p e_p-\sum_{p,d}f^*_{pd}$. An implementation can verify primal and dual solutions and explore marginal ranges at the maximum objective. The capacity constraints are historical scenario envelopes rather than empirically estimated physical supplier capacity.

| Historical scenario | Exposed USD m | Reassigned | Gap | Gap without gas | Tight envelope gap |
|:--|--:|--:|--:|--:|--:|
| Russia removal | 775.1 | 211.3 | 563.7 | 84.8 | 614.0 |
| China removal | 1,070.9 | 955.6 | 115.3 | 115.3 | 769.4 |
| Joint removal | 1,846.0 | 952.3 | 893.7 | 414.0 | 1,545.1 |

The joint gap exceeds the sum of separate gaps by approximately USD 214.7m (rounding), illustrating Proposition 2. A separate comparison ignoring shared partner limits in the joint case raises reallocation from USD 952.30m to USD 1,051.58m. The USD 99.28m difference isolates that modeling restriction; adding it to the joint excess would mix different comparisons. Excluding gas changes the ranking of vulnerability, emphasizing product essentiality. The tight scenario (shorter historical window and reduced headroom) is exploratory and not calibrated to a specific real-world embargo.

Historical falsification checks show that 7.06% of 2024 import value and 11.14% of export value exceeded prior product-level share envelopes; 2025 breaches were 4.89% and 8.25%. Thus past peaks cannot be treated as hard physical upper bounds. On the export side only 5 of 22 major-market declines were fully offset by gains in other markets in six selected products. That retrospective statistic motivates conservative scenario interpretation, not a universal probability of replacement.

## Diversification paradox

Hold replacement target $q$ and the incumbent allocation fixed. One objective minimizes the largest additional allocation to any supplier; another minimizes additional allocation to a particular partner. If an optimal broad-diversification cap excludes some feasible allocations, minimizing any individual partner's new allocation over the smaller set cannot yield a lower minimum. This is another direct consequence of feasible-set monotonicity.

In the earlier machinery/electrical/vehicle scenario, applying a strict cap following a simulated Chinese supply interruption produced a modeled minimum of USD 13.48m additional Russian allocation, compared with USD .14m under a 10% looser cap. A broader import basket yielded a conditional minimum USD 76.98m under a different diversification condition. The comparative four-country annual study reports this pattern in eight of twelve scenarios. The exact magnitudes depend on product basket, target and capacity assumptions; the result does not mean diversification is generally harmful. It shows that the choice of constraint can redirect dependence rather than eliminate it.

The companion comparative research includes 414 parameter combinations and explicit infeasibility screening. Historical holdouts check breaches of prior envelopes, not actual recovery under a disruption. Relative performance depends on fixing the same physical/product replacement targets across alternatives. Model-generated shipping or supplier allocations should never be mistaken for observed procurement decisions.

## A welfare-relevant frontier as the next extension

The existing frontier values all gross sales equally. A more policy-relevant model would weight domestic content $v_p$, essential service $m_p$, cost of adjustment and risk:

$$\max_{x\in\mathcal F}\Big\{\sum_{p,d}v_p x_{pd}-C(x,x^0)-\lambda\mathcal R(x)\Big\},$$

with essential-input constraints in physical units. $\mathcal R$ could be expected shortfall under correlated disruption scenarios. Domestic content and cost parameters would be independently estimated, not inferred from the overlap discount. If the risk parameter is calibrated after observing holdouts, genuine validation requires an additional unexplored test period. Current scenario frontiers are a diagnostic prototype of this broader welfare problem.

*Sources:* `research/eu_access/network/RESULTS_SNAPSHOT.md`; `research/multiplex/README.md`, `FRONTIER.md`; `research/comparison/README.md`; `research/markets/resilience`.

\newpage

# Political association, institutional bargaining and a multiplex graph

## The price of an outside option

Armenia's energy relationships and Eurasian integration motivate a causal hypothesis about political leverage. Prior project research cites IMF reporting of a gas price change from USD270 to USD189 per thousand cubic metres, with estimated savings around 1.5% of GDP in the historical episode. At fixed delivered quantities, a price change can be transformed into a hypothetical annual cost, helping characterize the economic scale of an outside option. Such arithmetic cannot establish the terms of a counterfactual contract, political intent or causation of integration decisions. Security conditions were also salient.

It is useful to distinguish the physical dependence on a supplier, the availability of credible outside options, the use of bargaining instruments, and a policy concession. Those are different observed or unobserved events. An actor can have economic leverage without exercising it; a policy change can occur for reasons other than pressure. A broad increase in UN agreement is not necessary for a particular negotiation to have been influenced.

## UN voting evidence

The UN voting programme compares Armenia with other countries using roll-call records, retaining yes/no/abstention, excluding absences from joint substantive vote denominators. A simple exact agreement score is the proportion of shared votes that match. Aggregate agreement depends on the agenda: routine consensus votes and recurring resolutions are not equivalent to substantive policy alignment.

| Sample / coding | Post 2015–17 minus pre 2010–12 agreement with Russia |
|:--|--:|
| All joint substantive votes | −5.89 pp |
| 71 recurring titles | −0.70 pp |
| 36 balanced annual recurring titles | +2.78 pp |
| Same balanced set, half credit for abstention | +0.93 pp |
| Same balanced set, common Yes/No only | 0.00 pp |
| 13 fixed Russia–France disagreement titles | 0.00 pp |
| France disagreement selected in pre-period only | −7.14 pp (14 titles) |

In the balanced set 33 of 36 titles are unchanged. The post-period fixed disagreement selection mechanically excludes a resolution where Russia changed its vote; using pre-only disagreement restores that title and changes the result. Among 121 comparator codes with at least ten qualifying titles under the earlier screen, agreement increases on 59 sets, is flat on 24, and falls on 38. The sets are overlapping and not independent votes on a hypothesis. Two Palestinian committee resolutions drive certain positive comparator contrasts. Thus the results do not identify a broad voting shift caused by economic dependence.

The earlier vote attribution averages two orders of changing Armenian and Russian votes across pairs of earlier/later ballots. This decomposes the arithmetic change into the two countries' voting movements. It is not pressure attribution. Agenda matching controls some composition changes but may condition on later recurrence and attendance. A credible exogenous political analysis would preselect issues and an independent policy shock or document bargaining mechanisms at the relevant decision level.

## Political events and platform architecture

The project originally uses a multilingual event-stream pipeline and graph analytics to organize political evidence. The architecture collects official and news publications, transforms them into structured event candidates, preserves source evidence and computes relational aggregates. The intended event representation records actor, action, target, instrument, evidence, status and conditionality, not a single sentiment label standing in for policy. The project includes Kafka and Spark Structured Streaming, an evidence register, controlled extraction, UN vote analysis and research publication pages.

The platform is not an empirical identification engine by default. Deduplication must distinguish multiple reports of one event from independent events. Names and institutions must be normalized across Armenian, Russian and English. Documented interactions do not themselves identify political influence. The earlier prototype classifier and streaming evaluations were engineering checks on bounded samples; they should not be treated as validating the political economy constructs. For the master paper, the platform's role is provenance, reproducibility, monitoring and transparent publication of research modules.

A multiplex representation can maintain separate layers for trade, financing, diplomacy and legal access, linked by a country or firm identifier. The recursive association formula in Section 3 is mathematically stable but empirically unvalidated as a political measure. Its predictive value must be tested separately for missing-vote imputation versus genuinely forward vote forecasting. The study does not combine political and economic indicators into an unsupported synthetic autonomy score.

*Sources:* `research/leverage/README.md` and result files; `UN_VOTE_RESEARCH.md`; `UN_AGENDA_RESEARCH.md`; `research/multiplex/README.md`; earlier monograph; repository evidence register and streaming documentation.

# Sector and firm studies: industrial policy and development finance

## Foil exports and market concentration

Rolled aluminium foil is a useful narrow case for distinguishing export recovery, domestic profitability and policy effectiveness. Earlier research records a 20.75% worldwide value increase in 2025 relative to 2024, while destination concentration rises sharply in the corresponding reporting window. Across nine selected importers, sales outside Germany fall 63.77%; this is a different reporter/sample from the worldwide increase. In the international comparator panel, the concentration increase ranks first among 22 qualifying external suppliers but falls to 13th without Germany. The result is driven by the structure of the recovery and sensitivity to the major partner.

The prior market study shows Armenian foil going from 83.37% EU-bound value in 2021 to 94.00% in 2025 while EU value falls by USD21.07m and non-EU sales by USD14.70m. Relative to 2019, EU-bound sales instead rise USD11.79m. Thus neither a growing EU share nor a year-on-year recovery implies recovered pretrend sales or greater diversification. The mirrored Germany–Belgium discrepancy discussed above limits claims about actual final buyers.

A constant-share benchmark identifies foregone value in seven recorded markets of USD29.54m and gains in Germany and Belgium of USD30.63m and USD.75m. These are accounting deviations from an assumed constant share, not actual transferred orders. The observed product recovery has multiple possible causes: EU aggregate demand, market-specific changes, pricing, certification, order concentration and public policy support.

## Export-support additionality: a partial-identification exercise

Company-account analysis documents participation in a duty-refund programme. Prior records report AMD135m operating profit and AMD1,489m in duty refunds in FY2025. Mechanical subtraction gives −AMD1,354m. It does not equal counterfactual profit without support: quantities, prices, costs and other policies could adjust in that state. Accounting dependence on support is not the same as causal additionality.

The dedicated foil identification study uses monthly EU27 imports from 19 candidate origins, January 2017 through December 2025, and a preperiod donor rule requiring positive value and mass in all 96 pretreatment months. It models growth using weighted geometric donor changes. Let $g_{At}$ be Armenian log growth and $g_{jt}$ donor growth. For weights $w\geq0$, $\sum_jw_j=1$, and weight cap $w_j\leq b$, define historical fit tolerance $\tau$. The set of candidate counterfactuals consists of weights satisfying the maximum historical mismatch constraint

$$\max_{t\in pre}\left|g_{At}-\sum_j w_jg_{jt}\right|\leq\tau.$$

Extremizing the forecast over this feasible set yields a sensitivity interval for the gap between observed and modeled quantity. The table below reports the archived no-drift gaps for Feb–Dec 2025, based on actual observed 16.502m kg. These intervals are model sensitivity sets, not confidence intervals.

| Specification | Gap low | Gap high |
|:--|--:|--:|
| Cap .30, minimum mismatch only | +34.14% | +34.14% |
| Cap .30, slack .025 | −9.49% | +45.36% |
| Cap .30, slack .050 | −16.29% | +52.04% |
| Cap .30, slack .100 | −26.44% | +61.91% |
| Tolerance based on prior miss | −20.78% | +55.76% |

The minimum historical-fit design alone would appear favorable, but the last pretreatment prediction check fails. Modest relaxation allows both signs; equal-weight and pooled benchmarks give −5.44% and −13.03%. The sign of programme additionality remains unidentified. This is a disciplined partial-identification result: rather than reporting a preferred synthetic counterfactual, it explicitly demonstrates how small deviations from the historical fit change the substantive conclusion.

A defensible firm-level evaluation would require timely programme disbursements, individual customs declarations, actual eligibility, input costs, customer/order records and an independent counterfactual. Jobs preserved, fiscal return and subsidy cost per additional domestic unit are not measured by the gross shipment analysis.

## Mining and financial dependence

Zangezur Copper Molybdenum Combine (ZCMC) is a distinct case of domestic industrial activity where physical throughput, concentrate quality, revenues, cash payments, value added, energy use and financing can diverge. Earlier consolidated-account analysis reports operating cash flow rising 74.7% in 2025 despite revenue declining about .4%. It associates much of the cash-flow increase with lower royalty cash payments, while current charges rose. A reconciliation of three royalty components disagrees with the sustainability series in 2023 by USD46.91m. This unresolved result is retained in the project's audit.

The financial-network extension uses the 2025 balance sheet: total loans/borrowings AMD117.712bn, dollar-denominated AMD108.702bn, Armenian-bank debt AMD55.954bn. Even if every non-dollar dram belongs to domestic banks, the intersection of domestic bank debt with dollar denomination is bounded below by

$$\max(0,B+U-D)=46.944\ \text{bn AMD},$$

about 83.9% of Armenian bank lending to the group. The upper bound is $\min(B,U)$. The detailed loan schedule is close to the lower bound. Dollar denomination does not mean US creditor control; export receipts may hedge FX risk. The selected company example demonstrates why currency, creditor domicile and legal jurisdiction are different network attributes.

## Development finance and a prospective Kajaran study

The reported USD120m EDB facility in June 2026 motivates a study of financing additionality, not a completed treatment evaluation. Define investment or equipment outcomes $Y(1)$ with the programme and $Y(0)$ without it. Additionality is $\mathbb E[Y(1)-Y(0)]$ for a clearly defined group and timing. A loan announcement does not identify this difference because firms may have financed projects anyway, and the facility follows the observed financial recovery.

The prior operational baseline reports dry ore +4.2% in 2024 and +1.5% in 2025; dry copper concentrate −9.6% then +11.6%; molybdenum concentrate −23.8% then −13.7%; total energy +3.4% then +10.3%; FTE −.26% then +3.74%. Energy intensity of ore rises by 8.65% in 2025. These changes illustrate why performance should be measured in physical quantities and intensities rather than via revenue alone. Ore quality and processing characteristics are potential confounders.

The proposed field study uses equipment-level paired randomized rollout if operationally feasible. Before randomizing, identify independent units, common constraints, interference (e.g. shared production line), preperiod outcome measures, safety constraints, power and data access. Screen pairs with similar capacity and baseline trends, vary rollout within approved bounds, estimate within-pair differences in changes, and use randomization inference. If spillovers invalidate independent assignment, randomize clusters or use an alternative design. No operational observations or operator approval exist in the research record.

The use of equipment or plant-level causal designs is a natural complement to national trade analysis. It can identify a local treatment effect of a specific financing or technological intervention under valid assignment without claiming to explain aggregate geopolitical growth. Government and development bank decision makers need this level of evaluation alongside aggregate monitoring.

*Sources:* `research/industry/README.md`; `research/identification/README.md`, `results/specifications.csv`; `research/markets/README.md`; `research/mining/README.md`; `research/edb/README.md`, `results/changes.csv`; `research/multiplex/README.md`; prior monograph. Original financial-report bytes were not independently reopened in this compilation.

# Discussion: what we know and what we do not

## The main substantive contribution

The evidence is consistent with the distinction between commercial growth and productive industrial transformation. Gross export composition shifted toward more sophisticated chapters while the overlap-sensitive measure diverged. The exact sector attribution provides a replicable diagnostic. Domestic activity data offer meaningful independent checks, and their uneven patterns show why broad assertions that everything is re-exported, or that all growth represents upgrading, are equally unwarranted.

The integrated contribution is a structured hierarchy of questions. First identify what changed in gross trade. Then establish whether the same pattern survives fixed weights and alternative classifications. Next validate against production, real value added and employment. Finally evaluate whether an institutional shock can credibly be isolated and whether the effect transmits into domestic capability and adjustment costs. At each stage, failure of an assumption should reduce the claim, not lead to redefining the outcome until significance appears.

## Evidence classification and limitations

| Claim | Current assessment |
|:--|:--|
| Gross exports and concentration moved substantially after 2022 | Established descriptively in the working trade snapshot |
| Fixed-reference gross–adjusted gap increased | Established conditional on explicit overlap discount |
| Top four chapters explain 88.7% of gap increase | Exact signed accounting, verified |
| Full discount measures true re-exports or domestic content | Not established; reject that interpretation |
| EAEU membership caused a larger gap | Not identified; observational group comparison |
| GSP+ loss caused Armenian market redirection | Not identified; anticipation, sample attrition, null and nonconvergent models |
| Dated restrictions reduced direct EU-to-Russia trade | Large empirical association; timing and placebo caveats |
| Dated restrictions caused Armenian industrial transformation | Not identified; legal bridge and employment inference unresolved |
| Graph recursion improves general inference | Not robustly supported in current models |
| Historical substitution headroom predicts recovery | Modest international holdout gains; Armenia failure |
| Conditional frontier quantifies modeled trade-off | Established within constraints, not actual adjustment costs |
| Political dependence changes UN voting | Not identified; agenda, scoring and comparator sensitivity |
| Firm support/EDB financing is additional | Not identified; partial and prospective designs |

Several limitations apply across modules. Data sources report nominal values in different currencies and classifications; missing cells sometimes mean absence and sometimes nonreporting. Concordances can be many-to-many and legal code revisions alter applicability. The same producer may export via multiple trading companies. Country-level assignment yields few independent units. Fixed effects cannot eliminate confounding shocks that vary by treatment-product-time. Revenue and cash flow are different from national welfare. Optimization assumptions are not estimated demand and supply functions. The prior research programme contains exploratory selections made after examining outcomes; these are suitable for generating hypotheses, not for unqualified confirmatory significance claims.

The lack of a decisive causal estimate is not a reason to discard the programme: it narrows the next experiment. A journal submission should separate one primary contribution, likely the sophistication-gap validation, from the supporting methods and extensive mechanism diagnostics.

## Policy interpretation

For an Armenian industrial and strategic-autonomy dashboard, report separately: gross exports, quantities, domestic content, jobs and real VA, destination concentration, substitution headroom, legally feasible market access, financing/currency exposure, and documented political evidence. Use the fixed-reference gap and its signed attribution as a trigger for investigation rather than a target to minimize mechanically.

If exports rise sharply in goods with little domestic output, investigate origin and customs procedure, industrial activity coverage, inventory and processing. If machinery output and employment also rise, examine productivity, investment and local supplier networks. For essential imports, measure minimum service quantities and viable specifications, not just value. For investment programmes, estimate local additionality and spillovers, accounting for fiscal cost. A policy that raises gross sales but leaves the economy more exposed to one bottleneck can still be worthwhile if domestic benefits and credible alternatives sufficiently increase; the relevant comparison is explicit.

The mathematical frontier helps frame choices under alternative constraints, but government should not infer that a particular cap on any country is optimal. A lower gross revenue shortfall is not automatically higher welfare. The model becomes actionable only when cost, legal feasibility, actual capacity and domestic benefits are supported by evidence.

# Causal identification roadmap

## Primary design: legally dated product-level external shock

A more credible causal paper should reduce the ambition of a single regression. The first identifiable target is a direct external policy shock to covered product lines in an external market; the second concerns intermediating trade; the third concerns domestic outcomes. Treat each as a separate estimand with separate data and assumptions.

The main direct design would use monthly EU exports to Russia and comparison destinations, mapping original legal Annex XXIII scope and transitional rules to the exact contemporaneous CN8 product classification. The July 2022 transition is a potentially useful cutoff, but the adoption, transitional coverage and legal code details require original legal verification. Use official version-to-version concordances, exact description checks and a documented exclusions ledger. Exclude ambiguous ex-code and mixed-scope lines unless they can be resolved without outcome-based decisions. For controls, favor comparable within-HS4 products that remain untreated in the relevant event window; do not use already-treated products as controls. Stacked cohorts avoid mixing treatment timing.

A prospective model for cohort $g$, product $p$, destination $d$, calendar month $t$ is

$$\mathbb E[Y_{pgdt}]=\exp\left(\alpha_{pgd}+\lambda_{g,\mathrm{HS4}(p),d,t}+\sum_{k\neq-1}\beta_k D_{pg}\,R_d\,1[t-T_g=k]+Z'\gamma\right).$$

This writes the direct effect as an event-time interaction with Russia; include the lower-order interactions not absorbed by fixed effects and separate destination-specific responses. Cohort construction, support, calendar fixed effects and comparison geography must be audited for identification and spillovers. The omitted preperiod, anticipation months, transition exclusion and follow-up window should be locked before estimation. The prior proposed window is −12 to +12 months, omitting −1 and excluding the transition month; anticipation checks remove −3 to −1.

Main requirements: verified legal treatment; sufficient preperiod trade support; direct contraction; joint pretrend and equivalence testing; placebo dates; matched sample PPML and log1p; explicit zero/suppressed/missing flags; leave-sector-out and destination robustness; clustering by legal grouping and appropriate small-cluster diagnostics. Report all designs and failed fits. A direct coefficient that survives these requirements could support a local causal statement under parallel-trends and no differential concurrent shock assumptions. It would not by itself identify intermediation.

## Secondary design: spillovers and domestic transmission

For intermediary outcomes, use the same dated treatment rather than the change in observed exports as an endogenous treatment. Test historical aggregated imports and exports by consistent product, destination and time; validate country of origin, customs procedure, timing, quantities, reporting coverage, and pre-existing industrial mix. The research is about aggregate historical patterns and domestic effects, not establishing compliance at an individual transaction level.

Construct industry exposure with fixed 2015–17 product export weights and the validated legal grouping. Use INDSTAT/3 until an official HS-to-ISIC bridge to a newer revision is validated, and match the same classification to domestic outcomes. Use employment as primary outcome, with real output, real VA and real VA per hour/worker as secondary. Estimate long differences or a panel event study with country–industry, industry–time and country–time effects. Distinguish EAEU general response from Armenia-specific increments using complete hierarchies. Check duplicate keys, combined activities, consistent deflation, reporting differences, shock concentration, and shock-level inference. The current preliminary screen serves as a pilot; it is not the treatment data for confirmatory inference.

The estimand is the reduced-form effect of exposure to an external policy change on industrial outcomes. An IV effect of actual intermediary flows on production additionally requires relevance and an exclusion restriction: the external shock must not affect industrial outcomes through other channels. For the 2022 setting, foreign demand, input prices, relocation, remittances and exchange rates make this exclusion particularly difficult. A reduced-form policy effect can be more credible than a claimed causal mediation coefficient.

## Pre-specified falsification and feasibility gates

| Gate | Pass criterion before raising claim strength |
|:--|:--|
| Legal coverage | Verified exact codes and effective dates; ambiguous rows excluded |
| Data integrity | Explicit zeros/missingness, consistent revisions, matched samples, unique industry keys |
| Direct effect | Expected direction, stable across estimators and no material placebo failures |
| Parallel trends | Joint test and economically calibrated equivalence bounds; inspect power |
| Spillover | Compare treated/untreated product outcomes without assuming unaffected destinations; validate origin/quantities |
| Domestic transmission | Consistent activity-level real output, jobs, VA and productivity; independent preperiod weights |
| Inference | Account for few clusters/shared shocks, correct multiplicity, document sensitivity |
| Replication | Clean checkout and permitted inputs; reproducible numerical diagnostics and independent estimator |

If legal coverage cannot be harmonized, the primary design remains a screening analysis. If the direct effect fails diagnostics, do not claim a causal diversion effect. If the domestic outcome remains imprecise, report uncertainty and calculate the detectable effect for the available sample. A precise null can reject a defined mechanism; an imprecise null sets limits on knowledge. The programme's research value increases when an assumption fails transparently and guides the next test.

# Conclusion

This research programme has built a broad empirical framework linking economic networks, institutional changes, export restructuring, sophistication, industrial performance, constrained substitution and political association. Its most defensible finding is a post-2022 divergence between Armenian gross commercial indicators and overlap-sensitive export sophistication, concentrated in four HS chapters. Independent production and employment measures do not support a uniform interpretation of this divergence. The evidence supports further origin and activity-level validation.

The institutional studies reveal strong descriptive trade restructuring and direct trade contractions around the relevant external policy changes, but they do not fully identify either Armenian trade diversion or industrial transformation. Multiple failed pretrend and placebo checks, imprecise IV and employment estimates, incomplete legal concordances and mixed predictive performance are substantive findings. They show that the research needs a narrow, legally precise primary identification strategy rather than more regressions on realized post-shock exposure.

The theory of strategic autonomy should therefore be developed as a constrained adjustment framework rather than an index of concentration. The conditional frontiers, maximum-flow analysis and diversification paradox quantify trade-offs transparently; the political and corporate studies illustrate why their welfare and causal interpretation must be independently validated. The master paper leaves a traceable route from measurement to policy, with clear distinctions between observed results, model implications, and open causal questions.

\newpage

# Appendix A. Research atlas and evidence inventory {-}

The research programme is modular. Each module below corresponds to a question, defined outcome, result and unresolved issue. The current document consolidates the core research contributions, not every code output, article in the news corpus or website component. Full archived tables are identified in Appendix B.

| Module | Key deliverable | Current status |
|:--|:--|:--|
| Political event tracker | Multilingual pipeline, evidence register, research website | Working research infrastructure; not a validated causal instrument |
| UN voting analysis | Recurring-title and comparator-sensitive agreement | Completed descriptive checks; political effect unidentified |
| Strategic dependency | HHI, exposure, historical outside options | Descriptive and theoretical |
| Firm cash/credit | ZCMC accounts, royalty and debt reconciliation | Descriptive; unresolved reconciliation and no additionality |
| Foil trade | Mirror checks, buyers, comparative concentration, tariff context | Descriptive |
| Export support | Counterfactual sensitivity sets and placebo checks | Sign unidentified |
| Development finance | Kajaran baseline and prospective design | Proposed field experiment |
| Substitution frontier | Network max flow, shared capacities, dependency caps | Conditional optimization, historical falsification |
| Long BACI panel | 1995–2023 bilateral trade and global demand networks | Acquisition and derived archives |
| Historical shocks | Event panels, IMF surprise IV, shock-score diagnostics | Exploratory; IV imprecise |
| GSP tariff design | Harmonization, controls, monthly models, destination DDD | No robust causal result; DDD nonconvergence |
| Sanctions chronology | Legal snapshots, direct restriction pilot, graph exposure | Direct large association; no causal diversion |
| Competing exposures | 48 models, 2,016 coefficients, 336 pretrend tests | Substantial pretrend failures |
| Intermediation | Contemporaneous product overlap diagnostic | Completed, not verified re-export share |
| Export survival | Cohorts, threshold sensitivity, value decomposition | Completed descriptive checks |
| Sector complexity | HS2 ECI/PCI benchmark, fixed reference | Completed coarse benchmark |
| Gap attribution | Exact signed contributions | Verified accounting identity |
| Domestic validation | WDI, ArmStat recovery, UNIDO, provisional chapter proxies | Partial; quality/comparability issues |
| Product space | Gross vs adjusted network holdouts | No robust incremental advantage |
| Industry-level identification | Rev.4 matched panel, realized external and statutory shock screens | Screen only; legal harmonization and inference unresolved |
| Master paper | Integrated theory, results, figures, policy and replication index | Current version; no new full econometric rerun |

## Selected numerical diagnostics

The following table summarizes the direction and significance of the most relevant existing analyses. It is not a meta-analysis: treatments, outcomes, transformations and samples differ. The table makes it easier to audit which conclusion is permitted.

| Design | Estimate or diagnostic | Interpretation |
|:--|:--|:--|
| GSP log-value fourth spec | −.0168; p=.355 | No robust main effect |
| GSP monthly 2024 | −.0343; raw p=.028 | Fails multiplicity correction |
| GSP PPML 2024 | −.1467; p=.293 | Imprecise |
| GSP annual destination DDD | Nonconvergence | Exclude estimates from inference |
| Candidate EAEU screen, Russia 2023 | 1.645; pretrend p=.000749 | Not causal |
| Candidate Armenia increment, Russia 2023 | −.445, SE .351 | Imprecise |
| Dated direct PPML Russia | −3.806, SE .357 | Sharp direct contraction; caveats |
| Dated PPML Armenia | −.042, SE .278 | No clear intermediary effect |
| Graph 2-step, post | −.053, p=.563 | No evidence of incremental response |
| Historical revised demand IV | .048, SE .240 | Imprecise |
| Gap EAEU 2023 event | .280, p=.112 | Descriptive |
| Gap full-discount permutation | .254, 1/35 | Exchangeability not established |
| Industrial employment realized shock | −1.003, p=.128 | Noncausal reduced form |
| Statutory employment, 2021–23 | 1.984, p=.160 | Code bridge and inference unresolved |
| Foil programme prior-miss gap | [−20.8%, +55.8%] | Sign unidentified |

# Appendix B. Reproduction and source provenance {-}

## Pinned research snapshot

Primary repository: [HHAK1/policy-event-tracker](https://github.com/HHAK1/policy-event-tracker). Public research website: [Armenia Policy Watch](https://hhak1.github.io/policy-event-tracker/).

Pinned tree as read for this paper: [878aa9c4401c91efadd436862f81d58936b32b51](https://github.com/HHAK1/policy-event-tracker/tree/878aa9c4401c91efadd436862f81d58936b32b51). The tree returned 2,212 tracked blobs totaling 1,364,307,075 bytes (includes non-research files and existing assets). This is an observed tree inventory, not a source-license audit or a size of the empirical database. Earlier replication audit numbers use a more restricted inventory and snapshot.

The companion editable package contains the manuscript Markdown, twelve chart PDFs, figure-generation Python, selected derived table snapshots used in the paper and an evidence manifest. It reproduces this manuscript and the exact sector accounting from those derived tables. It does not contain every raw input or re-run every model.

## Reproduction map

In the following table paths are relative to the pinned repository; scripts are listed in the module's README or workflow. The corresponding selected derived results are available under the companion package's evidence directory when included.

| Research material | Reproduction entry / output location |
|:--|:--|
| Trade extraction | `long-baci.yml`; `research/identification/long_baci` |
| Global demand/network | `long-global-network.yml`; `long_global` |
| Tariff baseline and panels | `research/eu_access/REPRODUCTION.md`, `TREATMENT_BASELINE.md`, `network/RESULTS_SNAPSHOT.md` |
| Historical shocks | `historical-shocks.yml`, `historical-fixed-shocks.yml`; `historical_shocks`, `historical_fixed_shocks` |
| Historical network model | `historical-network-heterogeneity.yml`; `historical_network_heterogeneity` |
| Integrated disruptions | `integrated-disruptions.yml`; `integrated_disruptions` |
| Joint competing models | `competing-exposure-equivalence.yml`; `competing_exposure` |
| Dated/legal restriction | `sanctions/DATED_DESIGN.md`, `deadline_results.csv`, `pooled_errors.csv`, `graph_results.csv` |
| Export intermediation | `intermediation.yml`; `intermediation/summary.csv` |
| Export survival and margins | `export-survival.yml`; `export_survival` |
| Annual sector complexity | `complexity-sector.yml`; `complexity_sector` |
| Fixed-reference gap | `complexity-validation.yml`; `complexity_validation` |
| Accounting audit | `sector-attribution-audit.yml`; `research/replication` |
| Product space | `product-space.yml`, `adjusted-product-space.yml`; corresponding folders |
| Domestic data and mapping | `armstat_recovery`, `domestic_trade_comparison`, `concordance_applied`, `isic_harmonized` |
| UNIDO coverage and values | `unido-panel.yml`; `unido_panel/coverage.csv`, `armenia_growth.csv` |
| Industry models | `industrial-transformation.yml`, `industrial-external-shocks.yml`, `statutory-industrial.yml` |
| Import and export frontiers | `research/multiplex/README.md`, `FRONTIER.md`, `research/comparison/README.md` |
| Firm and sector accounts | `research/industry`, `research/mining`, `research/edb`, `research/markets` |
| UN political alignment | `research/leverage/README.md`, `UN_VOTE_RESEARCH.md` |
| Research replication index | `research/REPLICATION_INDEX.md` |

Unless otherwise specified, identification subfolders in the table are under `research/identification`; workflow filenames are under `.github/workflows`.

## Independent execution requirements

A fresh empirical replication should pin each source vintage, package environment, original classification and provider response hashes; assess source redistribution rights; acquire restricted files through the authorized source; and distinguish outputs that reproduce archived tables from a fresh run on revised provider data. These are separate reproducibility goals.

The prior GSP research used WITS/TRAINS bulk downloads that remain subject to source terms. Raw restricted files should not be publicly archived merely because the repository owner authorizes a push. The previous acquisition manifests document original archive filenames and hashes. The legal HS6 conversion workbook also needs source version control. The full historical panel is large, and one detailed HS6 complexity download failed with HTTP 403. The HS2 fallback is explicit. The UNIDO raw panel was previously retained in a workflow artifact rather than included as a full raw dataset in Git; verify retention and regenerate when necessary. The current paper uses the archived coverage and outcome summaries.

Earlier execution audits checked hundreds of accounting groups and exact sector attribution. They are not independent replications of every econometric specification. The current compilation rebuilt twelve charts and verified the exact gap arithmetic using the pinned CSVs; no new full regressions were run. The source-manifest checksums in the package identify the copies used, and the paper records where an earlier monograph, rather than a freshly retrieved original raw source, is the evidence basis.

# References {-}

Acemoglu, D., Carvalho, V. M., Ozdaglar, A., & Tahbaz-Salehi, A. (2012). The network origins of aggregate fluctuations. *Econometrica*, 80(5), 1977–2016.

Barrot, J.-N., & Sauvagnat, J. (2016). Input specificity and the propagation of idiosyncratic shocks in production networks. *Quarterly Journal of Economics*, 131(3), 1543–1592.

Borusyak, K., Hull, P., & Jaravel, X. (2022). Quasi-experimental shift-share research designs. *Review of Economic Studies*, 89(1), 181–213. https://doi.org/10.1093/restud/rdab030.

Chupilkin, M., Javorcik, B., & Plekhanov, A. The Eurasian Roundabout: Trade flows into Russia through the Caucasus and Central Asia. Earlier research and subsequent published version referenced in the project archive; verify bibliographic metadata before submission.

Farrell, H., & Newman, A. L. (2019). Weaponized interdependence: How global economic networks shape state coercion. *International Security*, 44(1), 42–79.

Ford, L. R., & Fulkerson, D. R. (1956). Maximal flow through a network. *Canadian Journal of Mathematics*, 8, 399–404.

Gaulier, G., & Zignago, S. (2010). BACI: International trade database at the product-level. CEPII Working Paper 2010-23.

Haidar, J. I. (2017). Sanctions and export deflection: Evidence from Iran. *Economic Policy*, 32(90), 319–355.

Hidalgo, C. A., & Hausmann, R. (2009). The building blocks of economic complexity. *Proceedings of the National Academy of Sciences*, 106(26), 10570–10575.

Hirschman, A. O. (1945). *National Power and the Structure of Foreign Trade*. University of California Press.

Keohane, R. O., & Nye, J. S. (1977). *Power and Interdependence*. Little, Brown.

Santos Silva, J. M. C., & Tenreyro, S. (2006). The log of gravity. *Review of Economics and Statistics*, 88(4), 641–658.

Williamson, O. E. (1985). *The Economic Institutions of Capitalism*. Free Press.

European Commission. Commission Delegated Regulation (EU) 2021/114, amending the GSP beneficiary lists. [EUR-Lex](https://eur-lex.europa.eu/eli/reg_del/2021/114/oj/eng).

European Union. Council Regulation (EU) No 833/2014 and subsequent original amendments. Historical scope and effective dates require verifying the relevant original legal acts and transitional provisions.

European Commission and High Representative. SWD(2023) 367. GSP assessment and Armenia utilization evidence, referenced by the project tariff audit.

UN Dag Hammarskjöld Library. General Assembly voting data. [UN Digital Library record 4060887](https://digitallibrary.un.org/record/4060887).

Data providers: [CEPII BACI](https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=37); [Eurostat Comext](https://ec.europa.eu/eurostat/web/international-trade-in-goods/database); [World Bank WITS](https://wits.worldbank.org/), UNCTAD TRAINS; [UN Comtrade](https://comtrade.un.org/); [UNIDO Statistics](https://stat.unido.org/); [World Bank WDI](https://databank.worldbank.org/source/world-development-indicators); [IMF WEO](https://www.imf.org/en/Publications/WEO/weo-database).

Earlier research materials: Hakobyan, H., *Dependent Growth* (24 December 2026, working paper v0.1); *Dependent Growth and Strategic Autonomy* (25 December 2026, research dossier v0.2 and academic monograph v0.3); the individual repository working papers, designs and archived estimates mapped in Appendix B. Refer to the repository for the actual source notes and individual external links. This literature discussion synthesizes prior project readings and widely established theoretical works; it is not a systematic review or fresh full-text literature audit.

