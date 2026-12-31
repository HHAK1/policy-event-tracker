# Armenia policy decision desk: conditional input-access recovery
31 December 2026. A static feasibility screen, not causal evidence or an operational procurement plan.

## Inverse policy problem
Unlike the earlier allocation stress test (given caps, maximize an outcome), choose jointly specified retention targets of gross value added, domestic final uses and export final uses. For modeled 2025 domestic input matrix A and imported intermediate input matrix B solve

minimize sum(r)
subject to x = Ax + d + e; Bx <= m(1-h)+r; 0 <= r <= mh;
0 <= x <= x0, 0 <= d <= d0, 0 <= e <= e0;
v'x >= g * GVA0, 1'd >= p * domestic0, 1'e >= q * exports0.

r is restored import availability valued in baseline USD million. For a single-category case h is zero elsewhere. It is not actual spending or required public money. Joint floors have USD 0.00001m numerical slack. Amounts and outcomes may have multiple optimal solutions. One solution's largest restored categories are displayed, not ranked policy recommendations. An aggregate monetary target does not protect particular households or essential services.

## Experiment
ADB national Armenian 2025 IOT (modeled current USD; derived inputs from research/allocation_stress). 10 cases: aggregate + top five imported intermediate categories by monetary value + additional selected modeled sensitivity categories (deduplicated); 10/20/30% constrained availability; 6 retention levels independently for three targets (70,80,85,90,95,100); 6,480 target combinations. All validated for feasibility, bounds, 100% joint floors requiring full restoration within numerical tolerance, and monotonicity of minimum recovery as targets increase.
 
For an aggregate 20% cap (USD 1,896.04m imposed shortfall), conditional minimum modeled access restoration:
- illustrative Domestic priority 85/90/70: USD 0m
- illustrative Export continuity 90/80/90: USD 69.42m
- illustrative Balanced 90/90/90: USD 280.41m

For Balanced, 10/20/30% cuts require USD 0m, 280.41m and 1,132.26m respectively. This is not evidence that such a disruption is occurring or that restoring a monetary amount is achievable. It demonstrates the conditional trade-off under these assumptions.

No calibrated prices, alternative suppliers, storage inventory, firm links, financing, policy costs, labour elasticities or causal policy effects. Next steps: verify an actual disruption using product-level customs quantities, source concentration, lead times and firm inventories; use observed fiscal/administrative costs and physical substitution constraints to assess implementable measures. Distinguish GVA retention, essential services, household welfare and jobs.

## Replication
Python, NumPy, SciPy (HiGHS). Run
`python research/policy_decision/solve.py --input research/allocation_stress/derived-input.json --out /tmp/decision`
Outputs JSON and CSV matching site files. Workbook identified by source SHA256. The UI provides a scenario brief, locally editable implementation checklist and notes; it does not transmit those inputs.

## Evidence-to-decision standards
The policy desk includes a verified source matrix (seven peer-reviewed studies, four Armenian institutional diagnostics). These establish mechanisms and contextual considerations, not causal calibration for this optimizer. Pichler & Farmer (2022) DOI 10.1080/09535314.2021.1926934; Barrot & Sauvagnat (2016) DOI 10.1093/qje/qjw018; Baqaee & Farhi (2019) DOI 10.3982/ECTA15202; Amiti & Konings (2007) DOI 10.1257/aer.97.5.1611; Criscuolo et al. (2019) DOI 10.1257/aer.20160034; Juhász (2018) DOI 10.1257/aer.20151730; Juhász, Lane & Rodrik (2024) DOI 10.1146/annurev-economics-081023-024638. Local contextual evidence: World Bank Armenia Trade Competitiveness Diagnostic (2024), Armenia Economic Pulse (Fall 2025), IMF Country Report 25/152 (2025) §22, and OECD Armenia trade facilitation country profile (2026). IMF staff counsel horizontal reforms rather than costly targeted incentives; this is a competing policy view, not a local program evaluation. Distinguish external validity, local causal identification, costs and implementation. Compare no action and broad reforms with targeted intervention. Do not rank policies by the optimizer alone.
