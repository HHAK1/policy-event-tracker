# How much business would Armenian foil exporters have to win?

Armenia Policy Watch · 21 December 2026 · Exploratory network study · AI-assisted data processing, analysis, translation and writing. Unreviewed.

## What the exercise measures

If Germany and Belgium stopped buying Armenian rolled foil together, what fraction of existing sales by competing suppliers would Armenia have to capture in seven other countries? We measure the smallest uniform ceiling on displacement that can cover a hypothetical lost import bill. A low threshold says the pool is large relative to the loss. It provides no evidence of buyer willingness, profitability or product compatibility.

The [previous exercise](../markets/resilience) used Armenia’s own past exports to assess alternatives. Here we measure the size and distribution of competing sales on the importer side. These are different denominators. Neither series measures spare capacity.

## Sample and source risk

UN Comtrade public preview, annual HS 760711 (rolled, unbacked aluminium foil, thickness up to 0.2 mm), imports in current US dollars, 2021–25. The eight largest declared destinations by Armenian export value in 2021 were Germany, Poland, the Netherlands, Italy, the US, France, Spain and the UK. We add Belgium following the earlier [mirror comparison](../markets). Removing Germany and Belgium leaves seven. This fixed, purposive sample includes markets that later became small. The Germany–Belgium pairing was chosen after observing discrepancies. These are scenarios, not held-out predictions. A wider set of eligible countries could lower the threshold.

In 2025 Germany and Belgium together recorded $77.71m of imports from Armenia. Armenia declared $55.14m to Germany with no separate Belgian entry. Substituting that smaller target reduces the unrestricted threshold from 3.05% to 2.17%, holding the seven-market network fixed. This is a sensitivity check that mixes valuation conventions. The primary exercise uses importer values throughout.

There is a second source discrepancy. UN Comtrade import records put 17.66m kg in Germany and 0.60m kg in Belgium, while Eurostat Comext allocates about 4.26m and 11.83m respectively. [Eurostat, section 15.1](https://ec.europa.eu/eurostat/cache/metadata/EN/ei_et_esms.htm) describes differences between national and Community concepts, including customs clearance followed by dispatch to another member state. We have no evidence identifying the specific cause. Pooling two countries does not eliminate valuation, timing, aggregation or possible repeated border crossings. The target measures gross recorded trade, not producer revenue, welfare, or unique final consumption.

## Graph and optimization

Each year, let L be the joint import value lost. Each observed competing origin i supplies value Vᵢⱼ to importer j. A feasible replacement assigns sales xᵢⱼ subject to

- 0 ≤ xᵢⱼ ≤ θ Vᵢⱼ, with a common θ between zero and one.
- Total assigned sales equal L. Total imports in each country stay fixed.
- Optional diversification restrictions cap sales won in each importing country at L/4, sales taken from any one competitor origin across all markets at L/4, or both. One quarter is a scenario choice, not a measured constraint.

The threshold is the smallest θ allowing the target to be met. Without diversification constraints it equals L divided by total competing sales, rounded **up** to the next basis point. With caps we use source → competing origin → market → sink. Outer arcs carry L or L/4. Interior arcs carry θ Vᵢⱼ. We solve by binary search over 0–10,000 basis points using [NetworkX minimum cut](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.flow.minimum_cut.html). Values are rounded to cents and scaled by 10,000 for integer arithmetic. A feasible maximum flow above L can always be scaled down to L. Blank thresholds mean infeasible even with 100% displacement. The same country can be an importer and an origin on separate layers. Losing access to Germany and Belgium as buyers leaves their sales to other countries in the graph.

For independent verification we enumerate all subsets of importer nodes on the source side. For each competing origin take the cheaper of severing its source arc or all its arcs into the sink-side importers. Add the source-side importers’ sink capacities. The minimum over subsets must be below target one basis point before the solution and at least target at the solution. For infeasible cases we check the full-displacement cut.

## Reading the results

In 2025 there were 302 competing links from 76 origins. The seven importers recorded $10.26m from Armenia, down from $33.58m in 2024. Each market recorded a decline. The US has no separately identified Armenian row in 2025, so the recorded change uses zero. This does not establish that no Armenian goods reached US buyers. Removing the US eliminates 41.2% of competing value and raises the threshold to 5.19%. In the full graph a buyer cap raises it to 3.89%, while an origin cap alone leaves it at 3.05%. At this resolution the buyer cap binds more strongly.

Across the fixed seven, recorded imports from Armenia fell every year from $59.06m in 2021 to $10.26m in 2025. Competing imports rose from $2.09bn to $2.55bn between the endpoints. This is compatible with a loss of relative position in a growing nominal market. It does not isolate a tariff effect. The implied expansion factor is (current Armenian sales + lost amount) / current Armenian sales.

| Year | Germany + Belgium, $m | Other seven, $m from Armenia | Required sales multiple in the seven | Uniform threshold | With buyer cap |
|---|---:|---:|---:|---:|---:|
| 2021 | 37.25 | 59.06 | 1.63× | 1.79% | 2.30% |
| 2022 | 68.49 | 56.15 | 2.22× | 2.26% | 3.06% |
| 2023 | 53.07 | 40.46 | 2.31× | 2.49% | 3.29% |
| 2024 | 39.27 | 33.58 | 2.17× | 1.86% | 2.39% |
| 2025 | 77.71 | 10.26 | 8.57× | 3.05% | 3.89% |

As a practical matter, $10.26m in existing sales would need to become $87.97m. The seven markets look large enough in aggregate, but the implied expansion is very large relative to Armenia's established sales. Test access barriers and buyer specifications before interpreting any scenario as commercially plausible. HS6 can group different grades and contracts. Unit prices, tariffs, freight, sanctions compliance, production capacity, margins and order timing are unmodelled. Replacement could also occur through new demand, which this fixed-spending model rules out. No causal effect is estimated.

## Reproduction

Run in this directory with Python 3.12 and assertions enabled. Use a fresh cache or retain the original responses for exact replication. Observe [UN Comtrade terms](https://uncomtrade.org/docs/policy-on-comtrade-data-use/). The 45 sequential queries are cached. API errors, unavailable data or failed reconciliation must be resolved before interpreting an output.

    python -m pip install networkx==3.4.2 pycountry==24.6.1
    python fetch.py /tmp/foil-imports
    python model.py /tmp/foil-imports /tmp/foil-results
    python -m unittest test_model
    python ../markets/acquire.py /tmp/arm-exports
    python test_model.py /tmp/foil-imports /tmp/foil-results /tmp/arm-exports

The last check uses the archived 2025 exporter target. A fresh response hash can change even when observations are identical because the API includes elapsed time. Compare numerical data before updating a vintage. The calculator uses published results. Run python embed.py to refresh it from results/thresholds.csv after separately reviewing the narrative.

- [Source queries and SHA-256 hashes](results/sources.csv). Raw responses are excluded.
- [Market diagnostics](results/markets.csv). We verify reporter, year, product, trade flow, unique partners and world reconciliation within $0.10. Non-country categories and self-imports are excluded from competing sales. HHI and leading shares use the identified foreign pool excluding Armenia. We retain flags for the Armenian record. Zero recorded value is distinct from an explicit zero.
- [Thresholds](results/thresholds.csv). The four rule columns are in basis points. EU5 excludes the five EU alternatives, leaving only the UK and US. USA+GBR excludes both non-EU destinations.
- [Target sensitivity](results/sensitivity.csv). Single-country target amounts hold the same seven alternatives fixed.
- [Observed changes](results/changes.csv). The change in recorded imports from Armenia divided by the previous year's competing sales is descriptive. Growth can arise from changing overall demand.
