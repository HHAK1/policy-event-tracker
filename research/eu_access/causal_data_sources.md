# Causal data acquisition: GSP graduation and network exposure

## Verified legal event
Source: https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32021R0114
Adopted 2020-09-25; published 2021-02-02; applied 2022-01-01.
Recital 5 specifies upper-middle-income classification in 2018, 2019, 2020.
Anticipation window begins no later than adoption; earlier expectations possible.
Income graduation is not random assignment.

## Acquisition registry
- UN Comtrade monthly HS6 exports: Armenia, 2017-2025, EU27 and non-EU destinations. https://comtradeapi.un.org/ . Public preview is capped; reject truncated queries; bulk access preferable.
- Eurostat Comext monthly CN8 imports by EU member and origin Armenia, including value, quantity and supplementary units. https://ec.europa.eu/eurostat/web/international-trade-in-goods/database . Mirror data, not interchangeable with exporter declarations.
- WITS TRAINS historical MFN and preferential tariffs: https://wits.worldbank.org/witsapiintro.aspx?lang=en and https://wits.worldbank.org/dataproviders.html . Obtain 2020-2022 EU tariff lines and Armenia eligibility. Preserve specific/mixed duties separately; no zero imputation.
- EU legal tariff schedules and preference utilization: https://taxation-customs.ec.europa.eu/ . Statutory preference loss is intention-to-treat, not necessarily duty actually paid.
- Global pre-treatment trade network: CEPII BACI https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=37 . Freeze 2017-2019 network; annual HS6 bilateral values. Access and version pending verification.
- Sanctions: EU legal acts https://eur-lex.europa.eu/ ; product-level effective dates, exemptions, direction and target. Distinguish sanctions from export controls.
- Macro controls: World Bank https://data.worldbank.org/ ; CBA https://www.cba.am/ ; IMF https://data.imf.org/ .
- Existing monthly aggregate bilateral trade and UN voting files: available in repository; not substitutes for product-level outcomes.

## Identification safeguards
Primary outcome nominal exports; quantity robustness. Harmonize HS revisions and fixed EU27 geography. Use pre-treatment product universe and distinguish structural zero from missing report. Baseline 2017-2019; anticipation 2020-2021; treatment from 2022. PPML product-destination, product-time and destination-time fixed effects. Treatment intensity based on pre-announcement preference margin; verify against actual 2022 tariff change. Non-EU trade diversion can contaminate controls; add other exporter comparisons and estimate diversion separately. Cluster at treatment assignment level, assess few-cluster inference. Sanctions overlap requires product-specific sensitivity. Network heterogeneity is not causal effect of connectivity. No causal estimates yet.

## Status
Legal event verified. All new product-level datasets pending acquisition and validation.
