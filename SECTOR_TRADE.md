# Product-level political economy: composition, concentration, and conditional replacement

## Research motivation

An aggregate trade relationship is not a sufficient measure of strategic dependence. Hirschman's [National Power and the Structure of Foreign Trade](https://doi.org/10.1525/9780520378179) makes the cost of exit and alternative trade central. Farrell & Newman's [Weaponized Interdependence](https://doi.org/10.1162/ISEC_a_00351) concerns control of important global network nodes. Acemoglu, Carvalho, Ozdaglar & Tahbaz-Salehi's [Network Origins of Aggregate Fluctuations](https://doi.org/10.3982/ECTA9623) distinguishes direct and indirect sectoral input-output propagation. The OECD's [Economic security and vulnerabilities in international supply chains](https://www.oecd.org/en/publications/economic-security-in-a-changing-world_4eac89c7-en/full-report/economic-security-and-vulnerabilities-in-international-supply-chains_dc88aefa.html) emphasizes concentration at product level and the availability of alternatives.

This lab measures observed **gross merchandise flows** and product–partner network structure, not the actual cost of exit, substitution elasticity, domestic consumption, capacity or sovereign leverage. It complements the preceding [political economy framework](POLITICAL_ECONOMY.md). The design is exploratory and retrospective, not preregistered.

## 1. Data and reproducibility

UN Comtrade free preview [official API](https://comtrade.un.org/en/api-docs). Reporter Armenia (51), annual merchandise, original HS as returned, flows M/X, total transport/customs, partner2 world. One query per year 2019–2025 for AG2 (HS two-digit groups) with World and Russia; do not aggregate those two counterparties together. One query per product-year 2021–2025 for all partners, including World. Each response must have a count matching the returned rows and strictly fewer than the 500 maximum. Dimensions, duplicates, values and original classification checked; unavailable/capped queries explicitly omitted. Frozen response SHA-256, source, status, count and compact observation rows preserved in the repo. No API key, no secret, no full UN publication reproduction.

Eight selected **non-overlapping HS chapters**, motivated by trade composition, food, fuels and manufacturing: 10 cereals, 27 fuels, 30 pharmaceuticals, 31 fertilizers, 71 precious metals/stones and articles, 84 machinery, 85 electrical machinery, 87 vehicles. Five more granular HS4 codes: 1001 wheat/meslin, 2711 gaseous hydrocarbons (not exclusively natural gas), 3004 retail/packaged medicaments, 7108 gold (not just one form), 7102 diamonds. HS4 are nested and **never summed** with the corresponding HS2 baskets. This is a declared sample, not the universe of critical goods.

Reported partner countries restricted to country ISO codes present in the existing UN votes country dictionary. Territories, unspecified categories etc. remain in the residual, not assumed zero. Separate World-denominator observations required; if sum of named-country values exceeds world total beyond rounding tolerance, the product-flow diagnostic is withheld. The earlier total merchandise snapshot provides the aggregate denominator. The sum of HS2 values must reconcile within 0.1% to both worldwide and Russian total flow to show exclusion and decomposition. HS revisions over the period are shown through original classification; no HS6 product concordance is claimed. Revised-source snapshot, not a contemporaneous time-vintage.

All 72 planned public queries were retained in this frozen release after retrying unavailable requests without changing the query scope. Query retention does not imply 100% partner coverage.

## 2. Research result: opposite reading of imports and exports

For each flow let T = all merchandise world value; R = partner Russia gross flow; G = HS71 world flow; G_R = HS71 Russia flow. Define w = G/T, g = G_R/G, r = (R-G_R)/(T-G). Then D = R/T = w g + (1-w) r. This identity reconciles the complete total. Removing HS71 gives a composition sensitivity, not a treatment or a causal estimate. It is not necessarily a better general index: precious metals are real reported flows and should not be universally excluded. Here removal is a transparent diagnostic motivated by the major change in mix, and it was examined after inspecting initial data.

| Year | Russia share all imports | Ex-HS71 imports | Russia share all exports | Ex-HS71 exports |
|---|---:|---:|---:|---:|
| 2019 | 29.30% | 28.76% | 27.44% | 27.49% |
| 2020 | 32.92% | 32.56% | 26.20% | 28.19% |
| 2021 | 33.53% | 33.37% | 26.78% | 27.18% |
| 2022 | 30.48% | 28.14% | 45.04% | 50.56% |
| 2023 | 35.10% | 21.69% | 41.20% | 59.60% |
| 2024 | 54.99% | 23.80% | 23.99% | 54.73% |
| 2025 | 36.74% | 22.69% | 34.97% | 50.34% |

An exact midpoint (two-order Shapley) accounting decomposition splits the change:

- Product mix: (w₁−w₀) · ((g₀+g₁)−(r₀+r₁))/2.
- Within group: ((w₀+w₁)/2)(g₁−g₀) + (1−(w₀+w₁)/2)(r₁−r₀).
- Sum = ΔD, without residual.

| Flow / transition | Gross change (pp) | Product mix (pp) | Within group (pp) |
|---|---:|---:|---:|
| Imports 2023→24 | +19.89 | +14.54 | +5.35 |
| Imports 2024→25 | −18.25 | −16.36 | −1.89 |
| Exports 2023→24 | −17.21 | −11.70 | −5.51 |
| Exports 2024→25 | +10.97 | +12.97 | −2.00 |

The 2024 import rise was largely associated with the weight of chapter 71. Russia provided $6.99bn of $7.37bn of HS71 imports (94.91%); chapter 71 accounted for 43.86% of worldwide import value. Conversely HS71 accounted for 61.58% of exports; Russia received 4.82% of that chapter, so aggregate export exposure to Russia was diluted by the change in export mix. The UAE was the largest disclosed recipient of HS71 exports. This is not a statement about government motive or sanctions circumvention, and the same individual goods cannot be matched between inbound/outbound records. The excluded-flow result is not a claim about all domestically consumed imports or domestically produced exports.

At HS4, 2024 gold (7108) imports were $5.94bn worldwide, of which $5.90bn reported from Russia (99.20%). Gold exports to all destinations were $5.61bn, of which $3.99bn reported to UAE (71.12%). The simultaneous directional flows are consistent with a possible trade/intermediation channel, but do not establish matched re-export, domestic value added, origin, destination of ultimate use or any legal violation. Wheat (1001) imports were $60.72m, 99.80% reported from Russia; gaseous hydrocarbons (2711) imports were $557.62m, 85.48% reported from Russia, with Iran at 13.94%. A much smaller gross amount may still be of strategic importance. Pharmaceuticals chapter 30 imports had a 7.20% reported Russian share in the same year; electrical machinery exports (chapter 85) had a 91.11% reported Russian share. This heterogeneity is the theoretical point.

## 3. Product–partner bipartite graph

Edges s_{p,j}=V_{p,j}/V_{p,World}, directional by import/export, separately per year. Graph matrix shows only the nine largest disclosed country partners by gross value in the eight sampled chapters, not the entire economy. Missing partner observations are blank, not zeros. The full selected product partner table is available in the explorer and frozen data.

Concentration bounds: h_low = Σ s_j² for named country records, h_high = h_low + (1−Σs_j)² (assuming residual contains other distinct counterparties, not revisions to recorded observations). Accounting bounds, not confidence intervals and not market-defining competition metrics.

Observed common share O_{ab}=Σ over jointly observed j of min(s_{a,j},s_{b,j}). This is a lower bound of partner-profile overlap, between 0 and 1, not a correlation or a causal network. Conservative upper bound min(1, O + (1−coverage_a)+(1−coverage_b)) permits overlap among missing residual mass. Diagonal lower bound is measured coverage. Similar sourcing across distinct goods can indicate shared counterpart exposure; it does not identify physical input links or common ownership. The graph is Armenia-reported bilateral merchandise by commodity; cannot infer global choke points, routes, upstream centrality or bottleneck control.

## 4. Conditional replacement

For observed partner j, baseline product-world value V, V_j reported partner value, and A=sum of other disclosed countries' flows. User assumes fraction q of selected partner flow disappears and other currently reported countries can expand at most k times their recorded value, per product independently. Direct gross disrupted value L=q V_j; conditional replacement B=min(L,k A); accounting residual max(0,L−B); required expansion L/A if A>0. If target record is missing the calculation is withheld, not set to zero. Basket sums only the eight separately observed HS2 chapters for which target flow and world are reported. This avoids HS4/chapter overlap; does not model shared supplier constraints across products. Scenario deliberately does not infer economic equilibrium, stocks, substitution, import quantities, domestic suppliers, actual foreign capacity, rerouting, logistics, GDP or welfare impact. Even with k=100% the scenario says nothing about whether alternative suppliers can in practice double their shipments. For 2024 HS2711 imports, a 25% hypothetical reduction in reported Russian flow is $119.17m; if other reported countries could increase by at most 50% of their historic $78.12m flow, $80.11m remains unreplaced under that assumption. The scenario is neither a gas quantity forecast nor cost of energy disruption.

## 5. What next? Causal design

A causal study could ask whether product-specific externally caused disruptions create changes in issue-specific diplomatic positioning, conditional on predetermined product exposure and substitutability. Need a panel of exporting and importing countries, harmonized HS6 bilateral values and quantities, world export supply outside Armenia, alternative suppliers' capacities, transport, product input-output exposure, pre-shock weights, and shocks not caused by Armenia's political decisions. Identify and validate external shocks before using a shift-share design; see [Borusyak, Hull & Jaravel](https://doi.org/10.1093/restud/rdab030). A shock may also change security preferences directly, violating exclusion; network interference and migration/sanctions/re-export shocks complicate standard inference. Product concentration alone does not identify an instrument. Current output supports measurement and a transparent scenario, not an estimated effect of foreign pressure.

## Reproduce

```bash
python sector_trade.py --verify
python -m unittest discover -s tests -p test_website_sector_trade.py
node tests/test_sector_trade.cjs
node tests/test_sector_trade_ui.cjs
python build_site.py
# Optional refresh with publicly available API, no key:
python sector_trade.py --cache /tmp/apw-sector-raw --workers 2
```

The public build publishes derived observations and query provenance; compact retained rows are in the frozen repository source. Keep a versioned cache and review failed requests, classification and data revisions before refreshing.
