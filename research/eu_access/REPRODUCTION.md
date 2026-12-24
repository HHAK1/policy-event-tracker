# GSP+ causal research reproduction inventory

## Source data
- EU graduation law: https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32021R0114 ; effective 2022-01-01; anticipation from 2020 adoption.
- WITS TRAINS preferential rates, UNCTAD AVE, query 3242340, archive 3242340_C641AC73-6.ZIP. See wits_bulk/README.md. Reference downloads: 3242345_B80C339F-0.ZIP and 3242346_1D3402CE-0.ZIP (tariff measures and preference beneficiaries; verify headers to establish which is which). Armenia beneficiary 051, EU group C12 in 2019. 2022 beneficiary mapping conflicts with legal graduation; do not infer eligibility from that mapping.
- MFN: tariffs/2019_000_aveestimated.json.gz and tariffs/2022_000_aveestimated.json.gz; other annual files in same directory.
- Official concordance: https://unstats.un.org/unsd/classifications/Econ/tables/HS2022toHS2017ConversionAndCorrelationTables.xlsx ; WCO alternative https://www.wcoomd.org/en/topics/nomenclature/instrument-and-tools/hs-nomenclature-2022-edition/correlation-tables-hs-2017-2022.aspx
- Monthly outcomes: comext/; EU27 aggregate, Armenia origin, 2017–2025. See workflow eu-causal-data.yml.

## Local artifact inventory (NOT yet stored in repository)
- eu_gsp_tariff_schedules.csv
- gsp_2019_treatment.csv
- gsp_2019_treatment_audit.csv
- gsp_2019_comparison_panel.csv
- build_gsp_controls.py
- gsp_control_validation_2022.csv
- HS2022toHS2017ConversionAndCorrelationTables.xlsx
- gsp_harmonization_audit.csv
- gsp_harmonized_baseline.csv (provisional; control lookup failure)

## Reported intermediate results (require independent rerun)
2019 MFN universe 5388; 3835 preference matches, 3802 retained positive margins, mean 5.939 pp; 1326 candidate zero-MFN controls; 260 unclassified. Preliminary same-code 2022 screen: 1291 zero, 32 absent, 3 nonzero. Concordance stage reported 2841 treated one-to-one mappings, including 21 changed codes. Control lookup failed; do not treat missing values as nonzero tariffs or publish final panel.

## Required reproducible pipeline
1. Download or obtain licensed inputs; retain immutable source files and SHA256 manifest.
2. Resolve annual EU preferential group via tariff measure and beneficiary references. Compare equivalent AVE measures and complete tariff-line counts.
3. Compute predetermined 2019 margin; audit every exclusion. Identify verified zero-MFN controls.
4. Parse official concordance and retain reciprocal one-to-one mappings; join 2022 MFN using mapped code and normalized six-digit strings. Fail on duplicate keys or unexpected missingness; investigate before estimation.
5. Decode Eurostat JSON-stat dimensions, aggregate CN8 to contemporaneous HS6, harmonize to 2017. Distinguish missing from confirmed zero.
6. Build product-month panel, report coverage and attrition by group, estimate PPML event study with product and time FE, anticipation and pretrend diagnostics. EU aggregate alone does not identify destination triple differences.
7. Save code, pinned dependencies, input/output hashes, logs and tables. Run from clean checkout with licensed inputs supplied locally.

## Publication safeguards
Do not redistribute WITS raw or derived tariff files until applicable terms are checked. Store permitted files or documented acquisition instructions and hashes. No causal estimates have been verified. This inventory is not a runnable replication package yet.
