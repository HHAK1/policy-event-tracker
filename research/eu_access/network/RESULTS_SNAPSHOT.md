# Results snapshot — 2026-12-24
Descriptive, not causal. Nominal USD; annual averages 2017–19 versus 2022–23; products active before 2020, harmonized tariff classification.
| Group | Baseline exports USD m | Post exports USD m | Baseline Russia share | Post Russia share |
|---|---:|---:|---:|---:|
| Treated |862.971447|2226.257689|0.241474450|0.443963962|
| Zero MFN |1807.406978|3626.703254|0.145790373|0.159778637|

Robustness: descriptive Russia share DID in pp: all 18.8501; exclude HS71 20.7601; exclude HS71/26/74 22.6744; incumbent links 15.3120; incumbent excluding HS71 19.4866. Treated HHI 2019 .133063778, 2023 .246453760.

## Frontier
Loss USD millions; columns are capacity multipliers 1, 1.25, 1.5, 2.
| Russia cap | 1 | 1.25 | 1.5 | 2 |
|---|---:|---:|---:|---:|
|45%|0|0|0|0|
|40%|0|0|0|0|
|35%|65.254113|0|0|0|
|30%|219.611511|127.528605|70.044432|0|
|25%|353.387923|267.443877|213.791982|117.722200|
|20%|470.442284|389.869740|339.571089|249.505668|
|10%|665.532884|593.912845|549.202934|469.144781|
|0%|821.605365|757.147330|716.908409|644.856072|

Baseline 2226.2576885 USD m. Capacity proxy is maximum annual observed flow in 2022–23, not spare demand. Retrospective gross export value, not GDP, welfare or profit. No restructuring costs or correlated risk yet.

## Reproduction
Use annual_destination_outcomes.csv.gz and baseline_network.csv in this directory; merge_exposure.py requires harmonized tariff baseline. Run diversion.py TRADE TARIFF_NETWORK OUTPUT_DIRECTORY; diversion_robustness.py TRADE TARIFF_NETWORK OUTPUT_CSV; autonomy_frontier.py TRADE TARIFF_NETWORK OUTPUT_CSV. Python packages observed in local environment: numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, statsmodels 0.14.6. 
Original WITS downloads retained locally pending redistribution permission:
3242340_C641AC73-6.ZIP SHA256 fe56c7b068418f17725473d74c5b9aac9481276955615668df0ab17a91333957
3242345_B80C339F-0.ZIP SHA256 90ee12e6728d25fc4324ee4798dbf458fc3b918afc20a4a02c7e2e6ab71e2055
3242346_1D3402CE-0.ZIP SHA256 ed7306f4bad1dbb7005b5a45861e02a41cd069a9b6fbe2961980603fbb9c5730
UN HS2022toHS2017ConversionAndCorrelationTables.xlsx SHA256 8eb17f1db419eed133d44f831176a51f9d9df499cc82a491b999da53652ba038
See ../wits_bulk/README.md, ../TREATMENT_BASELINE.md, ../CONTROL_VALIDATION.md, ../REPRODUCTION.md. Raw tariff extraction and exact local regression scripts/results still need archival; this snapshot is not a complete one-command replication package.
Preliminary DDD estimates .1534611 anticipation and .1917074 post; solver tolerance not met, not validated inference. EU-only PPML and OLS not definitive causal evidence.
