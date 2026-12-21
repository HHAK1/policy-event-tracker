# Did Armenian rolled foil lose ground everywhere?

Armenia Policy Watch · 21 December 2026 · Exploratory, unreviewed research note. AI-assisted analysis, code, writing and translation.

## What changed in 2025

The [buyer study](../buyers) asked how large alternative markets were. Those seven importers recorded a combined $29.54m shortfall for Armenia against unchanged 2024 market shares. Adding back Germany and Belgium reverses the sign. Geography matters enough to change the answer to the descriptive question.

| Reporter group | 2024 actual | 2025 at 2024 shares | 2025 actual | Gap |
|---|---:|---:|---:|---:|
| Seven alternatives | 33.58 | 39.80 | 10.26 | −29.54 |
| Germany and Belgium | 39.27 | 46.33 | 77.71 | +31.38 |
| All nine | 72.85 | 86.13 | 87.97 | +1.84 |

Current US$ millions. All calculations use unrounded inputs. A market is an importing country and a supplier is an origin country. Both can differ from the actual buyer or manufacturing firm. This fixed sample consists of the eight largest 2021 destinations declared by Armenia plus Belgium, chosen after the [mirror discrepancy](../markets) became apparent. The seven are France, Italy, the Netherlands, Poland, Spain, the UK and the US. The US has no separate Armenian entry in 2025, treated as zero recorded imports.

**Sensitivity.** The German gap is +$30.63m. Removing Germany yields −$28.79m across eight countries. For the full nine, a symmetric decomposition still yields a positive share component of $1.94m. The seven alone have a negative symmetric share component of $27.06m. Armenia's own declarations also show a shift. Sales to the seven fell from $42.94m to $20.56m while the pair rose from $18.43m to $55.14m. The nine's combined weight declined 3.45%. National trade and EU customs data can use different partner definitions. [Eurostat section 15.1](https://ec.europa.eu/eurostat/cache/metadata/EN/ei_et_esms.htm) discusses differences including quasi-transit. We cannot trace the same shipments across records.

## Accounting and network bounds

For importer j and origin i let M be total imports of HS 760711 (rolled, unbacked aluminium foil) in a year and s the origin's share of that market. Each adjacent year uses a fresh baseline. We use the sum of partner records after reconciling with reported world totals within $0.10. Non-country codes and self-imports remain separate balancing categories. An absent row contributes zero recorded value. Only recognized foreign countries other than Armenia are eligible for the competitor ranking.

- The unchanged-share benchmark is M₁s₀. The gap M₁(s₁ − s₀) values the share change at current expenditure. Summing all origins' gaps within a market gives zero.
- For the symmetric variant the share term is (M₀ + M₁)(s₁ − s₀)/2. The market-size term is (s₀ + s₁)(M₁ − M₀)/2. Together these equal the observed dollar change. The two variants allocate the interaction differently.
- Construct a bipartite graph for each market-year. Negative gaps supply mass and positive gaps receive it. All loser–gainer pairs are allowed. Match only net changes, with no offsetting churn. Write L for Armenia's loss, G for a gainer's increase and T for all positive gaps in the market. Feasible flow on that edge lies in **[max(0,L + G − T), min(L,G)]**. No more than either margin can pass through that edge. All other gainers can absorb at most T − G of L. The endpoints are attainable because the remaining graph is unrestricted. Collapsing the other nodes on each side gives a two-by-two transportation problem.

In Poland, Armenia lost 4.372 percentage points and Türkiye gained 5.974 points. In current expenditure units L = $10.72m, G = $14.65m and T = $36.87m. The feasible match is $0–10.72m. Across **166** positive foreign-origin changes in the seven markets in 2025, every individual lower bound is zero. This statement concerns each edge separately. It does not imply that all edges can be zero simultaneously. These are bounds on a constructed allocation of share changes. Prices, quality shifts, market entry and reporting can change shares without a buyer changing suppliers. No firm-level diversion is identified.

## Three explanations and their limits

1. **Preference withdrawal.** [EU Regulation 2021/114](https://eur-lex.europa.eu/eli/reg_del/2021/114/oj/eng) removed Armenia from GSP eligibility on 1 January 2022 after publication in February 2021. The [tariff audit](../markets) finds a 7.5% conventional rate for qualifying foil lines in both schedules. Actual prior use is unknown at shipment level. Eurostat EU27 import weight rose 22.83% in 2022, then fell each year through 2025. The first rise is inconsistent with an immediate absolute collapse. An effect relative to continued eligibility could still be negative. The [supplier reconstruction](../eu_access) failed its 2019 benchmark, so it cannot justify a treatment estimate. Germany and the five EU alternatives shared the eligibility change. Neither group is an untreated control.
2. **Competition.** Türkiye gained the most share in Poland, Germany in Italy and South Korea in Spain. The three markets together account for $27.57m of the $29.54m shortfall. Matching customer contracts or shipment-level product specifications would distinguish actual switching from other reallocations.
3. **Production.** [Armstat's 2025 yearbook, PDF page 36](https://www.armstat.am/file/doc/99563688.pdf#page=36) shows output falling from 33,488 tonnes in 2021 to 19,741 in 2024. The [December release, PDF page 9](https://www.armstat.am/file/article/sv_12_25e_121.pdf#page=9) instead compares 19,719.7 tonnes in 2024 with 20,629.9 in 2025, up 4.6%. Using the yearbook baseline gives 4.5%. The coverage is foil up to 0.2 mm, broader than HS 760711. This evidence weakens a story of a general 2025 production collapse, while leaving grade-specific shortages, capacity and inventories unresolved. World exports by value grew 20.75% in 2025, while EU27 import weight fell 13.90%. Dollars and physical output measure different outcomes.

## Next identification step

To isolate a tariff effect, obtain product-level claims and effective duties, then compare high- and low-exposure goods within Armenia against the same products from unaffected exporters. Use pre-announcement weights. Hold product-specific EU demand and exporter-wide shocks fixed with product-by-time and exporter-by-time effects, alongside exporter-by-product effects. Check pre-trends, placebo dates, changes in product codes, other trade remedies and differential 2022 supply shocks. With a single treated country, conventional clustered precision may be misleading. A credible control set and enough independent variation are prerequisites. Do not treat the 2025 geographic pattern as a causal estimate.

## Reproduction

Use Python 3.12 without optimization and Poppler pdftotext. The two UN Comtrade collectors cache results. Observe [source terms](https://uncomtrade.org/docs/policy-on-comtrade-data-use/). The full export collector includes the parent study’s additional products. Existing caches can be reused.

    python -m pip install networkx==3.4.2 pycountry==24.6.1
    python ../buyers/fetch.py /tmp/importers
    python ../markets/acquire.py /tmp/exporter
    python study.py /tmp/importers /tmp/official /tmp/exporter /tmp/foil-study
    diff -qr results /tmp/foil-study
    python -m unittest test_study

[Import queries](../buyers/results/sources.csv), [export queries](../markets/results/sources.csv) and [Eurostat inputs](../eu_access/results/annual.csv) identify the source vintage. Raw API hashes can change with elapsed time. Check numerical differences independently. Production rows are verified against PDF text and retain both 2024 vintages. Tests check the committed outputs against the earlier import study and solve independent minimum-cost flow examples.

- [Market results](results/markets.csv) and [four annual comparisons](results/summary.csv). Dollar units except share_pp and leader_pp, which are percentage points. The constant-share baseline resets each year.
- [Individual edge bounds](results/matches.csv) for each declining Armenian share. Each row is a separate optimization.
- [Armenian declarations](results/exporter.csv), [trade series](results/trade.csv) and [output vintages](results/production.csv). Group masses require positive, non-estimated weights on recorded lanes.
