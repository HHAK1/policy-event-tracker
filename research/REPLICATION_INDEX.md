# Research replication index

This is a preliminary index, not a certification of full reproducibility. Use the main branch and record the exact commit before running. Workflows are under .github/workflows; inspect their source for inputs, versions, output locations and sample definitions. Existing outputs are snapshots, not substitutes for independent reruns.

| Study | Workflow / entry point | Archived outputs |
|---|---|---|
| Historical bilateral trade | long-baci.yml | research/identification/long_baci |
| Global sector networks and demand | long-global-network.yml | research/identification/long_global |
| Historical demand shocks | historical-shocks.yml, historical-fixed-shocks.yml | research/identification/historical_shocks, historical_fixed_shocks |
| Network heterogeneity | historical-network-heterogeneity.yml | research/identification/historical_network_heterogeneity |
| Shock-level diagnostics | shock-level-identification.yml | research/identification/shock_level_identification |
| Integrated disruptions | integrated-disruptions.yml | research/identification/integrated_disruptions |
| Competing exposure | competing-exposure-equivalence.yml | research/identification/competing_exposure |
| Intermediation | intermediation.yml | research/identification/intermediation |
| Export survival | export-survival.yml | research/identification/export_survival |
| Sector complexity | complexity-sector.yml | research/identification/complexity_sector |
| Fixed complexity and domestic validation | complexity-validation.yml | research/identification/complexity_validation |
| Sector attribution and checksums | sector-attribution-audit.yml | research/replication and complexity_validation |
| UN votes | UN_VOTE_RESEARCH.md, un_vote_research.py | data/un_votes.json.gz |
| EU preference withdrawal | research/eu_access/REPRODUCTION.md | research/eu_access |

## External inputs and known blockers

- BACI HS92 V202501: https://www.cepii.fr/DATA_DOWNLOAD/baci/legacy/202501/BACI_HS92_V202501.zip ; archived derived inputs permit sector complexity replay without redownloading. Detailed HS6 complexity download returned HTTP 403. Cite CEPII and Gaulier/Zignago. Check source audit hashes.
- WITS/UNCTAD TRAINS: obtain original registered bulk download independently, following research/eu_access/wits_bulk/README.md. Historical archive name 3242340_C641AC73-6.ZIP, SHA256 fe56c7b068418f17725473d74c5b9aac9481276955615668df0ab17a91333957 (previously recorded, not reverified here). Do not commit raw restricted data without written permission. Terms https://wits.worldbank.org/data/public/UNCTAD_TermsofUseandDisclaimer.pdf . Harmonized tariff inputs and local-only outputs require separate audit; do not claim they are present.
- WDI raw responses for complexity validation are archived alongside the estimates. Other sources may change over time; prefer archived vintages and recorded hashes.
- Never commit credentials or tokens. Review redistribution permissions for existing source snapshots as well as new files.

## Verification

The sector attribution audit checks the exact decomposition and independently recomputes contributions from archived inputs. It inventories tracked research/data/workflow files and SHA256 hashes at a specified commit. This does not independently reproduce every regression, validate all source licenses, or establish that all inputs are present. Full clean-checkout replay, dependency locking and missing-input reconciliation remain required.
