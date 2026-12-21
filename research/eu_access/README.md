# Did Armenia lose EU market access? A measurement pilot

Armenia Policy Watch | 21 December 2026 | Exploratory methods note, no peer review

## What the pilot establishes

The EU withdrew Armenia's GSP and GSP+ eligibility from 1 January 2022 under [Commission Delegated Regulation (EU) 2021/114](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32021R0114). Publication in February 2021 gave traders time to anticipate the change. A country's loss of eligibility does not tell us the tariff paid on a given shipment.

We examine EU-reported imports by value and mass. In 2022 the EU paid more in aggregate for some Armenian goods even though it imported fewer kilograms. An export-value regression by itself could obscure a volume decline.

| Armenia, HS6 | Months with both measures positive, 2017–25 | 2021–22 value | Mass | EUR/kg |
|---|---:|---:|---:|---:|
| 760711 rolled aluminium foil |108|+59.35%|+22.83%|+29.74%|
| 760719 other unbacked foil |5|—|—|—|
| 260300 copper ores and concentrates |84|—|—|—|
| 720270 ferro-molybdenum |96|+27.13%|−11.55%|+43.72%|
| 220421 wine category, small containers |108|−17.70%|−15.92%|−2.12%|
| 620342 men's/boys' cotton trousers and related garments |108|+14.66%|−3.95%|+19.38%|

Changes use monthly totals for years with all 12 months positive in both measures. Dashes mark a failed completeness check. Value equals kg × EUR/kg. The latter is a unit value, sensitive to quality, composition and reporting. An increase does not imply higher margins. Mass need not measure physical units well, particularly for clothing. The screen selects continuous flows and cannot measure market exit.

## Support and attempted falsification

Of 2,592 possible product × partner × month cells, 1,222 have both measures positive. The 108 months for Armenian rolled foil contrast with four each for Georgia and Moldova and two for Azerbaijan. Treating blank cells as zero would change the economic question. Wine has continuous observations for Armenia, Georgia and Moldova, but tariff treatment and trends still need verification.

After inspecting the pilot, we examined 18 more suppliers of rolled foil alongside Armenia. An initial request included RS, which Eurostat omitted. The final request explicitly excludes it. Eleven other suppliers and Armenia have complete positive monthly coverage in 2017–19. The basket is purposive and exploratory. We use 2019 availability for eligibility so the test is conditional on continuous trade. No 2019 magnitudes enter fitting.

We divide each supplier's monthly kg by its own 2017–18 monthly mean. Fit nonnegative weights summing to one on the other suppliers by minimizing mean squared error plus λ times the sum of squared weights. Then compare January–December 2019 predictions to observed normalized mass. Errors are root mean squared deviations in units of the target's training mean, not percentage changes. This is a contemporaneous reconstruction test. It uses other suppliers' 2019 observations.

| Method | Armenia 2019 RMSE |
|---|---:|
| Constant training mean |0.3866|
| Equal supplier weights |0.3977|
| Same month in 2018 |0.4092|
| Fitted weights, λ = 0.001 |0.4155|
| Fitted weights, λ = 0.01 |0.3913|
| Fitted weights, λ = 0.1 |0.3942|

None of the fitted baskets beats the constant for Armenia. A single year cannot establish a stable ranking. We therefore do not extrapolate this basket to estimate a 2022 treatment effect. The results directory includes fits for every eligible target, weights for Armenia and the full coverage screen. The method is related to [Abadie, Diamond & Hainmueller (2010)](https://doi.org/10.1198/jasa.2009.ap08746), with a ridge penalty and no causal application here.

## What must change before estimation

1. Recover historical CN8 tariff schedules and verify preferential eligibility, actual utilization, specific and compound duties, quotas and trade remedies. Distinguish statutory loss from paid rates. The pilot has no verified exposure variable.
2. Harmonize CN revisions, confirm origin definitions, examine under-reporting and suppression, and use supplementary quantities where appropriate. Separate re-exports. Expand the universe before selecting comparison groups.
3. Define an announcement and anticipation window, common product demand controls and Armenia-specific supply shocks. Validate pre-trends and false dates. Check whether results survive sanctions-sensitive product exclusions, diversion and different comparator pools. Keep outcomes in euros, kg and entry/exit separate. A single treated origin and correlated products constrain inference.

## Data, checks and reproduction

Source: Eurostat, [Comext DS-045409](https://ec.europa.eu/eurostat/databrowser/view/DS-045409/default/table?lang=en), extracted 21 December 2026. Calculations and transformations by Armenia Policy Watch. Eurostat does not endorse this analysis. EU27_2020 fixed reporter, flow 1 imports, VALUE_IN_EUROS and QUANTITY_IN_100KG × 100. See [API documentation](https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-getting-started/comext-database), [scope](DESIGN.md) and results/sources.json. The two samples overlap for Armenian foil and must not be added together.

Python 3.12 and NumPy 2.3.5 were used. From this directory use an empty cache outside Git. Source files can be revised. Compare the returned hashes and vintages before comparing results. Monthly extracts stay local.

    python -m pip install numpy==2.3.5
    python collect.py /tmp/apw-eu/core
    python analyze.py /tmp/apw-eu/core /tmp/apw-eu/out
    python validate.py /tmp/apw-eu/core /tmp/apw-eu/out
    python foil.py /tmp/apw-eu/foil /tmp/apw-eu/out
    python benchmark.py /tmp/apw-eu/out
    python checks.py /tmp/apw-eu/out

The annual check uses a separate request to the same provider. Strict equality failed on three of eight euro sums (−€1, +€2 and +€1). All eight mass totals match within 0.001 kg. Exact residuals are retained. The revised €6.50 check allows half a euro for each of 12 monthly values and one annual value. This is an ex-post discrepancy tolerance, not proof of the cause. The monthly figures were preserved. Artificial intelligence assisted coding, calculation checks, translation and drafting.
