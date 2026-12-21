# Did export support preserve Armenian foil sales?

[Seven-page working paper](Armenia_Causal_Identification.pdf) · [Change the benchmark](https://hhak1.github.io/policy-event-tracker/publications.html?lang=en#identification)

**The effect's sign remains unidentified.** A close historical fit fails the last pretreatment prediction check. The reported AMD 1.489 billion duty refund establishes participation. The shipment analysis cannot establish additional exports, fiscal return or jobs preserved. See the [earlier study](../industry) for the audited accounts. AI-assisted, exploratory and unreviewed.

## Reproduce

From the repository or the unpacked bundle, enter research/identification. Python 3.12 with the following versions was used. No network is needed after package installation.

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0 matplotlib==3.10.8
python identify.py rebuilt
diff -qr results rebuilt
python -m unittest test_identify
python plot.py
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
```

Figures require Matplotlib. The PDF uses TeX Live, Latin Modern and packages listed in paper.tex. Tables and narrative are hand-edited. Use Node to run the optional widget check with `node check_site.cjs ../../site/publications.html` in the full repository. The test uses a mock DOM and the actual widget function. Solver tie breaking may change certificate weights across versions.

## Data and interpretation

Eurostat Comext, HS 760711, EU27_2020 imports from 19 candidate origins, January 2017 through December 2025. The adjacent eu_access/results folder contains the decoded monthly input and a source manifest with the query, vintage and raw response hash. The code checks the decoded file separately. See [upstream collection code](../eu_access/foil.py) in the repository. Never impute missing tonnage.

- levels.csv records February–December kg by origin. The selection rule uses positive value and mass in all 96 pretreatment months. Calendar holdouts use a fixed donor universe selected through 2024. The data were previously inspected.
- specifications.csv contains 57 model checks. observed and cf_min/max are kg except for the euros row. The forecasts use prior Armenian tonnage times weighted geometric growth. low/high are 100 times observed divided by forecast minus 100. drift_low/high additionally allow untreated log growth to deviate by the tolerance in either direction. Assembly uses natural logs, with 0.01 log units equal to one log point. No coverage probabilities apply.
- cap limits each comparison weight. slack adds historical error to the minimum. tolerance is their resulting allowed maximum mismatch. breakdown_log is the shortest distance in log units from zero to the no-drift gap interval. zero_frontier independently forces a zero 2025 gap and minimises historical error. prior_miss uses the nearest 2024 placebo miss as the total tolerance, for stress testing only.
- weights.csv contains endpoint certificates, plus the deliberately outcome-informed zero solution. Excluded origins are blank. Placebos truncate training before the indicated year. Origin checks use the other nine controls, excluding Armenia. Month omissions drop that month in every year. The full-year and shorter windows change the target. Results are dependent sensitivity checks, never independent replications.
- For a different dataset revisit the selection, zero feasibility and historical miss assumptions. This is a fixed-sample replication. Do not silently drop origins, relax constraints or promote a preferred sign.
