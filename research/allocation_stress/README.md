# Imported intermediate allocation in Armenia
**Research note — 31 December 2026. Scenario results, not causal evidence.**

## Research question and literature
Can a different allocation of scarce imported intermediate inputs preserve Armenian domestic production, and how sensitive is the answer to detailed domestic network topology? Classic Leontief demand-driven multipliers do not answer a supply-rationing question: a supply cap is an inequality on intermediate requirements, not a final-demand shock. Pichler and Farmer (2022), *Economic Systems Research* 34(3), 273–293, DOI 10.1080/09535314.2021.1926934, show why assumptions about input bottlenecks and rationing change propagation. Our exercise is a static linear feasibility bound, not their dynamic propagation model.

## Design and source
ADB national Armenian IOT, 35 activities, current USD million, modeled annual matrices, frozen workbook at https://kidb.adb.org/download/mrio-file/185 (2017–2025). Four selected years. The 429 product/year/haircut cases (including an aggregate cap) yield 1,287 rule-specific outcomes and 429 margin-null comparisons. The scenarios cap imported **intermediate** monetary transactions, not imported final goods or a particular trading partner. The model fixes all input coefficients, excludes substitution, caps domestic output and final uses at baseline, and does not model prices or labour. See DESIGN.md. Proportional scaling is mechanical, not an estimated elasticity. Under domestic-use priority the primary objective is unweighted dollars, not need or consumer welfare; tie-break maximizes GVA within USD 0.001m tolerance.

## Findings
2025, 20% all-input cap:

| Objective | GVA retained (%) | Domestic final uses retained (%) | Export final uses retained (%) |
|---|---:|---:|---:|
| Proportional scaling | 80.00 | 80.00 | 80.00 |
| GVA maximum | 85.17 | 75.45 | 93.13 |
| Domestic final-use maximum | 83.90 | 100.00 | 52.15 |

The GVA-max allocation is an optimistic model bound. The domestic-use-max objective preserves more domestic uses, but export retention falls by about 41 percentage points relative to GVA priority, and GVA retention by 1.27 points. These are differences between hypothetical allocation objectives, not measured policy effects. The implied USD value is not a welfare measure.

Topology check: all-input GVA-max retention in 2025 is 85.166% versus 85.122% in the domestic margin-preserving null, a 0.044-point difference. Across 429 scenarios absolute differences have median 0.053 points, 90th percentile 0.277 points and maximum 0.896 points. This challenges claims that the detailed *domestic* topology adds large explanatory value in this particular static aggregate model. The null keeps imported input coefficients; therefore this is not a test of the importance of all network structure. It is not a significance test, and does not rule out firm-level network effects or other shocks.

## Next empirical tests
Validate domestic/imported input coefficients with official supply-use tables or Eora2; measure actual imported input disruption by product and origin; estimate differential exposure with predetermined shares, pre-trend/placebo checks, appropriate shock-level inference and explicit exclusion-restriction analysis. Direct employment effects require compatible employment/output denominators and empirical adjustment elasticities; no employment losses are inferred here. Model results and Armstat SBS observations are displayed side by side, not merged into causal claims.

## Reproduce
Python 3 with numpy, scipy, openpyxl. Run `python analyze.py --workbook /path/to/ARM_IOT_2017_2025.xlsx` to extract derived coefficients and regenerate JSON/CSV; or `python analyze.py` using derived-input.json. Source SHA256 is recorded in that JSON. Baseline row/column identities, zero-output handling, spectral stability, LP success and feasibility are checked. Scenario CSV and interactive JSON are served under site/. Raw ADB workbook not redistributed. The same-year baseline and scenario values are nominal within year; do not infer real time-series growth.
