# Predetermined GSP+ exposure baseline

2019 HS2017 (H5), EU reporter 918, preferential group C12, UNCTAD AVE. Treatment starts January 2022 under Regulation (EU) 2021/114. Allow anticipation from September 2020.

Local validated artifacts (not included here pending redistribution and transfer checks):
- gsp_2019_treatment.csv: SHA256 5e2ade5485c8593c09cba8b3c6b58aefb84468bf3fdf6b67eba905a2c0d4bb97
- gsp_2019_treatment_audit.csv: SHA256 b81df94ae437c7638eb439d53737b79ea81d267addf941aa6d8a022eab2dc396

Clean CSV columns: ProductCode,mfn,SimpleAverage,margin_pp,TotalNoOfLines. Independently checked 3802 unique products, all positive margins, mean 5.939006 pp, median 5.3, min .0182, max 74.900002. These are descriptive, not causal estimates.

Controls must have independently verified zero preference margins or zero MFN duties with complete tariff coverage. Absence from the GSP+ schedule is not evidence of zero treatment. Use official HS2017/HS2022 correspondence; baseline retain only bijective mappings. Comext CN8 must be aggregated to HS6 before joining. EU aggregate alone supports product-level comparisons, not destination triple differences. Never silently fill missing observations with zero. Preserve source vintages and audit exclusions.
