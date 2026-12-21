# How often did other markets cover Armenia’s lost export sales?

Armenia Policy Watch · 21 December 2026 · Exploratory, AI-assisted analysis · Unreviewed

## Finding

Other markets grew in 14 of 22 declines but fully offset only five. Most gains were partial. In 2023–24 Armenian ferro-molybdenum exports to the Netherlands fell by $106.18m. Other destinations gained $10.62m gross and lost $7.23m elsewhere, leaving $3.39m net, or 3.2% of the Dutch decline. Measured in kilograms the same fraction was 23.9%. Prices and product mix matter. Neither calculation tracks individual buyers.

## Design

We reuse the [six products and data checks](../README.md) from the trade study. [UN Comtrade queries and source hashes](../results/sources.csv) cover 2017–25, Armenia as exporter, annual gross current USD by declared destination. Products are a convenience sample selected earlier for an EU pilot. This is not a national recovery rate. Five product-years with unallocated value are excluded, leaving 43 adjacent comparisons of 48 possible. No interpolation. We treat an unreported destination as zero recorded exports only within reconciled years. Rounding tolerance is $0.05 for world reconciliation and half a cent for total recovery.

In each product-year fix the largest destination by dollar value before observing the next year. For an initial loss L there, let G be the sum of changes across every other country. Then the change in global exports equals G − L. The uncapped offset fraction G/L is defined for L > 0. Negative values mean other markets declined in aggregate. Above one, growth more than compensated. For non-declines we keep the signed difference and leave offset fields blank. New recorded destinations were absent in the immediately prior year. Gross gains alone ignore contractions elsewhere.

[All transitions](offsets.csv) contain country and pooled EU27 analyses. In the pooled analysis we combine EU27 states before ranking every year. The leader can therefore change. The two samples overlap and cannot be added.

| Definition | Declines | Positive growth elsewhere | Full offsets |
|---|---:|---:|---:|
| Country, any loss | 22 | 14 | 5 |
| Country, over 10% | 18 | 12 | 3 |
| Country, over 25% | 13 | 9 | 2 |
| EU27 pooled, any loss | 21 | 12 | 5 |

Of 22 country declines, 17 also showed a weight decline with complete, positive, non-estimated, reconciled kilogram records on both dates. In this common subset three offsets were full in dollars and two in kilograms. We hold the original dollar leader fixed. No summing kilograms across different products.

For the 14 country episodes with three years of follow-up, alternatives first covered the original dollar loss in three cases by year one, six cumulatively by year two and six by year three. We compare sales elsewhere at each horizon to the same pre-decline year, excluding the original leader even if it recovers. We never add annual sales over time. A first crossing need not persist. Blank first_cover_years means no crossing observed within available follow-up for a decline. Windows overlap and recent cases have shorter follow-up. Neither independent trials nor an estimate of average waiting time can be inferred.

## What if the largest market disappeared?

[Scenario table](peaks.csv) fixes the 2025 leader and drops its entire sales value. Within each 3, 5 or 9 year history ending in 2025, the joint scenario takes the best single year for the sum of all remaining destinations. The separate scenario adds each destination’s own maximum across years. Deduct current sales elsewhere from either benchmark and divide by the lost amount, capping at 100%. The remaining gap is measured in gross export value. A zero means alternatives are already at their observed joint peak. This says nothing about whether they could expand further.

For foil the five-year joint figure is 95.4% if only Germany disappears and 19.0% if all EU destinations disappear. With the EU pooled it ranges from 1.4% over three years to 58.4% over nine. Different episode definitions remove different amounts. Germany and Belgium can also reflect reporting practices, as the [mirror study](../README.md) demonstrates. Dollar peaks can reflect commodity prices, inflation, reporting and re-exports. No assumption of available buyers, prices, spare physical capacity or simultaneous attainability is warranted.

## A check against observed losses

[Rolling comparisons](backtest.csv) use three consecutive years through the baseline for each eligible decline. We supply the realized leader loss to each rule and ask whether historical room elsewhere would cover that amount. No future sales elsewhere enter the rule. This is a retrospective conditional exercise, with loss size known, not a forecast of the shock or a test of full closure.

| Country rule, 16 declines | Correct full | False full | Missed full | Correct shortfall |
|---|---:|---:|---:|---:|
| Joint peak | 1 | 3 | 2 | 10 |
| Separate peaks | 3 | 7 | 0 | 6 |
| Always shortfall | 0 | 0 | 3 | 13 |

Neither rule beats always predicting a shortfall on accuracy. The latter misses every recovery. With just three recoveries these counts warrant caution. All thresholds and windows are exploratory. Selection on falling sales, regression to the mean, common shocks, exchange rates and supply changes prevent causal attribution.

## Next identification step

Before estimating diversion, expand the product universe and define exposure from pre-shock tariff eligibility and observed usage. Compare Armenian exports to non-EU destinations across products with different pre-existing EU exposure and similar pre-trends. Test whether gains in quantities survive destination-by-time demand controls and alternative exporter controls. A broader regional shock in 2022 could invalidate that comparison. Require placebo dates, stable codes and results excluding re-exports. Estimating adjustment cost would additionally require margins, transport and compliance costs or firm records.

## Reproduce

From research/markets, use the [parent instructions](../README.md) through acquire.py, then run with Python assertions enabled.

    python offset.py /tmp/arm-dest /tmp/offset-run
    python backtest.py /tmp/arm-dest /tmp/offset-run
    python -m unittest test_offset
    for f in offsets peaks backtest; do diff "resilience/$f.csv" "/tmp/offset-run/$f.csv"; done

The tests use published tables and synthetic edge cases. The final comparisons check refreshed data separately. Raw sources can be revised.
