# Executed panel merge
Inputs: gsp_harmonized_baseline.csv (local licensed input), trade_panel/monthly_hs6.csv.gz (repository).
Local pandas merge: cross join 3857 unique baseline products with 108 months; use ProductCode before 2022 and hs2022 thereafter, preserving six-digit strings; left join trade on month and contemporaneous hs6 with one-to-one validation. No duplicate trade month/code keys. Missing value_eur remains missing. Period baseline before 2020-09, anticipation through 2021-12, post from 2022-01.
Results: 416556 candidate rows; 18233 observed; 398323 absent; 34 explicit zero values; zero flagged cells among matched rows. Unique ever-observed products: 1108 treated, 306 controls.
| period | group | candidates | observed |
|---|---|---:|---:|
| baseline | treated |125004|3844|
| baseline | zero_mfn_control |44704|1023|
| anticipation | treated |45456|2091|
| anticipation | zero_mfn_control |16256|467|
| post | treated |136368|8887|
| post | zero_mfn_control |48768|1921|
Outputs local: gsp_regression_panel.csv.gz, gsp_panel_coverage.csv. Repository build_regression_panel.py implements equivalent matching, but was not itself executed in this local run. No causal inference; absent records not yet verified zeros. Investigate Eurostat confidentiality, suppression, reporting thresholds and changes in coverage before PPML. 
