# When spreading orders increases dependence

[Interactive comparison](https://hhak1.github.io/policy-event-tracker/publications.html?lang=en#tradeoff) · Armenia Policy Watch · 22 December 2026 · Exploratory methods note

**Research question.** After a supply interruption, can the policy that spreads new orders most evenly across countries require a small economy to deepen a relationship it could otherwise avoid?

## One target, three procurement rules

Suppose Chinese deliveries cease across the [seven import groups in our earlier study](README.md). Of $1,070.91m exposed in 2025, the historical-share constraints allow at most $955.58m to be reassigned. Existing trade with other partners stays in place. At 90% of the maximum, the common target is $860.02m, about 80.3% of exposed value.

| Policy at that target | Minimum additional orders to Russia ($m) |
|---|---:|
| Meet the target with no further restrictions | 0.00 |
| Minimise the largest increment assigned to any country | 76.98 |
| Minimise the largest country total including existing imports | 0.00 |

An allocation with no Russian increment requires allowing at least one other supplier an increment of $96.03m. Lifting that restriction on Russia lets the smallest feasible ceiling fall to $76.98m. At that ceiling, **every** feasible solution sends the full ceiling to Russia. The binding group consists of HS 84, 85 and 87 (machinery, electrical machinery and vehicles). The rule spreads new orders while ignoring how much Armenia already buys from Russia.

Under the third rule, unchanged orders from Vietnam already impose a floor of $987.38m on the largest country total. The model can meet the target without exceeding it. Zero is a feasible minimum for Russia, with no assurance a buyer chooses it. All measures cover the selected basket only. The country totals exclude unallocated origin.

## Sensitivity and interpretation

| Historical limits | Maximal reallocation ($m) | Minimum extra Russia at 90% ($m) | After minimising largest increment ($m) |
|---|---:|---:|---:|
| 2021–24 | 955.58 | 0.00 | 76.98 |
| 2023–24 | 602.40 | 0.00 | 15.95 |
| 2021–24, half room | 621.17 | 96.31 | 96.31 |
| 2021–24, double room | 1,070.91 | 0.00 | 45.82 |
| 2023–24, half room | 301.47 | 0.00 | 8.13 |

Each row uses 90% of its own maximum. Cross-row changes therefore reflect both different targets and different feasible sets. Within each row the target is identical across policies. The contrast disappears under one specification. At 100% of the baseline maximum the unconstrained minimum rises to $47.81m. At 95% it is only about $28,000, too small to treat as a robust threshold given measurement error.

The model produces a conditional implication of an allocation rule. It estimates neither actual supplier capacity nor the causal effect of a government programme. A dollar of vehicles cannot necessarily replace a particular vehicle, even inside one chapter. The optimisation can change the mix of products recovered. Before a procurement application, require service floors for specific products and validate supplier capacity, upstream origin, common transit routes and prices. A useful empirical test would compare realised orders after a documented interruption against forecasts fixed before that interruption.

## Graph and proof

The network runs from source to affected products, surviving supplier countries and sink. Let L be the lost orders by product, E the product–country ceilings and H each country's aggregate headroom. The [baseline specification](README.md) defines these in 2025 USD millions. For each subset S of product nodes on the source side, the cheapest cut has value

    sum_{p outside S} L[p] + sum_j min(H[j], sum_{p in S} E[p,j]).

Each supplier can be placed independently on its cheaper side. The smallest value over all subsets is the maximum flow by [Ford and Fulkerson](https://doi.org/10.4153/CJM-1956-045-5). Seven product nodes require 128 subsets. This enumeration is exponential in product count. Larger systems should use a flow solver.

For target T, let F₀ be maximum flow after disabling extra orders to a focal partner. The minimum increment required from that partner is max(0, T − F₀), provided T is feasible. A cut containing the focal supplier's exit arc increases one for one as the arc is restored. All other cuts remain at least T. This establishes attainability as well as necessity.

To minimise the largest increment, binary-search the smallest uniform ceiling C that still permits T, replacing H[j] by min(H[j], C). To include existing orders B[j], search above max B and cap new orders at min(H[j], C − B[j]). Then repeat the focal-partner test inside the constrained network. No arbitrary single optimum determines the reported minimum.

## What is potentially original?

A targeted literature search found close precedents. It cannot certify priority.

- [Atoyan and Matevosyan (2025)](https://ideas.repec.org/p/zbw/opodis/328267.html) study Armenia as a transit hub in an EU–Asia graph using centrality measures. Our outcome concerns unavoidable supplier increments at specified recovery targets.
- [Megiddo (1974)](https://theory.stanford.edu/~megiddo/pdf/optflows.pdf) studies fairness in network flows. [Praks et al. (2015)](https://www.sciencedirect.com/science/article/pii/S0951832015002471) use maximum flow in gas security modelling. [Tsekeris (2025)](https://www.mdpi.com/1996-1073/18/7/1709) studies the European gas network. Neither balancing nor flow disruption is a new algorithmic contribution here.
- [Clayton, Maggiori and Schreger](https://www.nber.org/papers/w33309) model the costs of limiting dependence under coercion. Our narrower question compares incremental and total procurement rules within one empirically constructed feasible set. There is no estimate of political concessions.

The candidate contribution is the Armenian application and its explicit comparison of policies over **all** feasible allocations meeting the same target. Extending the result to other small economies and testing it out of sample would strengthen its relevance.

## Audit

Run from this directory after installing the [baseline dependencies](README.md).

```sh
python frontier.py results
python -m unittest test_frontier test_model
python display.py
```

[30 network configurations](results/frontier.csv) · [150 recovery targets](results/balanced.csv). The avoided partner is a test case, not an instruction to cut existing trade. Blank cap_without_extra denotes infeasibility. The cut column describes a minimum cut after blocking the additional orders, before imposing a uniform ceiling. Independent linear programmes check target feasibility, partner minima and both ceiling objectives on the same input matrices. This checks computation, not the empirical validity of the limits. AI assisted research, code and translation. No preregistration or peer review.
