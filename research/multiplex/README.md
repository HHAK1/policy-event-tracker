# Which trading partner is harder to replace?

Armenia Policy Watch · Working note · 22 December 2026 · [Interactive scenarios](https://hhak1.github.io/policy-event-tracker/publications.html?lang=en#switching)

**The answer changes when we remove just one commodity group.** In 2025 China supplied $1.071 billion across seven selected import categories, against $775 million for Russia. When we limit replacement suppliers to their historical trade shares, the larger gap comes from losing Russia. Excluding petroleum gases and other gaseous hydrocarbons reverses that ranking. The distinction matters for policy. A national ranking can conceal a specific dependence on energy infrastructure.

## 1. What the network measures

We ask how much of a selected basket could be reassigned to recorded partners under explicit limits on each product and each partner. Import and export graphs are solved separately. An export dollar cannot fill a gas order. UN voting records describe potential replacements. A separate ZCMC credit calculation illustrates why assigning an exporter to a foreign creditor using customs data would be unsafe.

**Table 1. Selected 2025 imports, current USD millions.** Each row removes all recorded flows from the named partner or partners. Values are rounded after optimisation.

| Removal | Exposed | Reassigned | Gap | Gap without HS 2711 | Gap with tight limits¹ |
|---|---:|---:|---:|---:|---:|
| Russia | 775.1 | 211.3 | 563.7 | 84.8 | 614.0 |
| China | 1,070.9 | 955.6 | 115.3 | 115.3 | 769.4 |
| Both | 1,846.0 | 952.3 | 893.7 | 414.0 | 1,545.1 |

¹ The tight specification uses only 2023–24 and halves additional room. The baseline uses 2021–24. The exclusion rebuilds the network with six categories. The combined tight specification is an exploratory stress test selected after examining simpler sensitivities. None of the limits is calibrated to an embargo.

The Russian baseline gap includes $478.94m of HS 2711 and $81.30m of wheat and meslin. Together these account for over 99% of that gap. The Chinese gap is concentrated in HS 84 machinery. Only the gas exclusion reverses the baseline ranking in seven leave-one-category-out runs. Tightening either the window or the multiplier separately leaves Russia ahead. Tightening both switches the order. [All exclusions](results/robustness.csv)

The bilateral results also understate the joint gap by **$214.6m**. Removing both partners eliminates their ability to replace each other and makes other destinations compete for the same room. In the China-only scenario every maximum allocation sends at least $47.81m of additional import orders to Russia. The range extends to $317.40m. This is a property of the optimisation, without any information about willingness to contract.

A distinct comparison holds the removed countries fixed. Ignoring shared partner limits in the joint case gives $1,051.58m reassigned against $952.30m with them. The $99.28m difference isolates this particular modelling restriction. Adding it to the $214.6m would mix benchmarks.

## 2. A constrained flow problem

For each product p and partner j let s(p,j,t) be its recorded share of Armenia's world trade in that product in year t. Let W(p) be the 2025 product total. Define x(p,j,t) = W(p) × s(p,j,t). This holds product totals fixed so that past booms cannot raise a limit simply by changing the basket size.

1. Connect the source to each product with capacity equal to its 2025 trade with removed partners.
2. Connect products to surviving partners. Limit additional flow to the positive part of the largest historical x minus 2025 x, multiplied by the chosen factor.
3. Connect each surviving partner to the sink. Sum x across products **within each historical year** before taking the maximum. Subtract the corresponding 2025 sum, floor at zero, and apply the same factor. Maintain existing 2025 orders throughout.
4. Maximise total flow. The uncovered gap is the exposed amount less this maximum. The code checks the dual bound against the primal optimum. Holding the optimum fixed, minimise and maximise each node's flow in turn for the three core removals. [Node ranges](results/optimal_ranges.csv) are marginal ranges. Their endpoints need not be jointly attainable. A product's limit is its removed value. A partner's limit is its additional room.

This is a continuous maximum flow formulation following [Ford and Fulkerson (1956)](https://doi.org/10.4153/CJM-1956-045-5). The partner limit represents a scenario for simultaneous expansion. It has no direct interpretation as spare production, transport or financing capacity. The dollar objective weights all sales equally regardless of essentiality. A policy exercise should impose minimum service levels for essential inputs using quantities and technical specifications.

## 3. Where the model fails

**Historical falsification.** We computed the positive part of each observed partner share above its previous maximum, summed within product, then weighted by that year's world totals. Training starts in 2021 and ends before the year tested. In 2024, 7.06% of import value and 11.14% of export value exceeded those product-level envelopes. In 2025 the shares were 4.89% and 8.25%. Real relationships can expand past the caps even in ordinary years. Conversely, older routes may no longer be usable. The test checks a necessary condition for a hard ceiling. It does not validate substitution under disruption. [Historical checks](results/holdout.csv)

**Export concentration.** China accounts for $573.86m of $664.85m in copper ore and concentrate exports. Across six export products, removing China leaves a $147.53m baseline gap. Every optimal solution assigns $246.07m to Switzerland across those products. Using only 2023–24 history raises the total gap to $453.59m. Switzerland's recorded copper share fell from about 37% in 2021 to below 1% in 2025. Verify the trading intermediary, actual smelter, route and current contract terms before treating this as a fallback. [Earlier customs comparison](../markets/README.md)

**Diplomatic overlap.** For each replacement partner, count identical yes, no or abstention votes divided by jointly recorded substantive votes in 2021–24. Exclude absences and require at least 100 matched votes. Armenia has 339 substantive ballots in the window. Optimise the value-weighted agreement over maximum reallocations, assigning unknown scores zero at the lower end and one at the upper end. The joint import shock yields 56.14%–56.48%. The narrow range reflects constraints on trade composition. Consensus votes, changing agendas and selective attendance all affect the level. This cannot identify influence on Armenian votes. [Pair counts](results/diplomacy.csv) · [90 scenarios](results/stress.csv)

## 4. A separate financial network

[ZCMC consolidated accounts](https://www.zcmc.am/upload/iblock/708/il5gl2al2oaq1duv7ld5rlwqflchh4h3/ZCMC_Consolidated-FS_2025.pdf), pp. 26 and 34, distinguish creditor class, maturity and currency. Of AMD 117.712bn in outstanding loans and borrowings at end-2025, AMD 108.702bn was dollar-denominated. Armenian bank debt totalled AMD 55.954bn. Even if every non-dollar dram belonged to domestic banks, **at least AMD 46.944bn (83.9%)** of their lending to this group was in dollars.

For a category of size B, total debt D and dollar debt U, the intersection lies between max(0, B + U − D) and min(B, U). We report bounds using only these margins. The detailed schedule reports AMD 46.944259bn of USD bank loans, very near the lower bound. Its three bank currency rows sum to AMD 55.954789bn, AMD 566,000 above the classification subtotal. We retain that discrepancy and avoid reconstructing individual contracts. [Bounds in AMD thousands](results/finance.csv)

Dollar denomination does not establish US creditor control. Export receipts may hedge currency exposure. The June 2026 EDB facility is outside this balance sheet. We lack contracts linking individual national trade flows, borrowers, lenders and settlement currencies. No simulated national shock is passed through to firm earnings.

## 5. Data and identification

- [UN Comtrade](https://comtrade.un.org/en/api-docs) via [import snapshot](../../data/sector_trade.json.gz), [export requests and hashes](../markets/results/sources.csv), [export totals](../markets/results/annual.csv) and derived export weights. The 2025 baskets total $4.171bn and $919m respectively. They are purposive samples from earlier work. About $79.24m of import value lacks allocated bilateral shares. Missing lanes contribute zero recorded weight. Unknown origin remains unallocated. No claim is made about zero actual trade.
- Import HS 1001, 2711, 3004, 31, 84, 85 and 87 cover wheat and meslin, gaseous hydrocarbons, packaged medicaments, fertilisers, machinery, electrical machinery and vehicles. Export HS 220421, 260300, 620342, 720270, 760711 and 760719 cover selected wine, copper ores, cotton garments, ferro-molybdenum and two foil groups. Broad headings can hide incompatible goods. Changes in classification, prices, re-exports and intermediary routing confound shares.
- [UN General Assembly roll calls](https://digitallibrary.un.org/record/4060887) from the [project extract](../../data/un_votes.json.gz). The EAEU scenario groups Russia, Belarus, Kazakhstan and Kyrgyzstan using the [agreement register](../phase3/agreements.csv). It removes links jointly and estimates no treaty effect.
- **Next identification test.** Obtain monthly importer × narrowly specified product × supplier quantities and unit values. Before inspecting outcomes, date an independently documented supplier interruption and freeze prior exposure. Compare affected and unaffected product lines within the same importer, controlling for product-by-month and importer-by-month shocks across importers. Check pre-trends, shared upstream suppliers, anticipation, supplier entry and shipment timing. If exposed firms selected fragile suppliers or comparison firms also lose supply, retain descriptive estimates. No such quasi-experiment has been established here.

## Reproduction

Run from this directory in a repository checkout with Python 3.12. Keep assertions enabled.

```sh
python -m pip install scipy==1.17.0 numpy==2.3.5
python model.py offline rebuilt
diff -qr results rebuilt
python -m unittest test_model
python widget.py
```

To audit export shares against the original responses, replace offline with a directory of cached HS6-year JSON files from [the collection script](../markets/acquire.py). Raw responses must match archived hashes. Updated provider responses require a separate vintage. The optional page test uses Playwright and Chromium. Run python check_page.py ../../site/publications.html after installing them.

AI assisted analysis, implementation, writing and translation. Exploratory, unreviewed and unregistered. No loss forecast or causal estimate.
