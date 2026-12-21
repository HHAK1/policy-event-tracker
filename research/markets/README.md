# When trade totals agree but partners differ

**Armenia Policy Watch · 21 December 2026 · Exploratory research note**
No peer review. AI assisted collection, code, testing, drafting and translation.

## What does a trade link identify?

A government deciding where to support its exporters needs to know where their buyers are. A customs partner can instead identify the destination recorded at export or the country recording an import. We test how sensitive the ranking is to which side supplies the data.

For Armenian rolled aluminium foil (HS 760711) in 2025, Armenia recorded 18.239 million kg of exports to EU27 countries. Eurostat recorded 18.434 million kg of imports from Armenia. That is a 1.06% shortfall relative to Eurostat. The agreement in tonnes hides a concentration problem. Germany accounted for 71.09% of Armenia's EU-bound mass but 23.10% of the EU total reported by importers. Belgium accounted for 64.20% in the latter. These figures describe the distribution **within the EU**, distinct from country shares of global exports in current USD.

Let x and m be the two vectors of shares normalized separately over EU27 mass. Each product and year defines a weighted star graph from Armenia to member states. Its Herfindahl index H = Σ xᵢ² measures concentration. Total variation D = ½ Σ |xᵢ − mᵢ| equals 1 − Σ min(xᵢ,mᵢ). This is the smallest share of normalized weight needing reassignment to reconcile the distributions. It does not measure goods transshipped, firms switching or errors in a particular ledger.

In 2025, D was 65.78% for foil. Pooling Germany and Belgium into one node reduces it to 17.79%. We chose this diagnostic after seeing the rankings and recomputed it for every one of the 351 unordered country pairs. A merge reduces distance whenever discrepancies have opposite signs. The best merge is therefore a diagnostic of offsetting differences and cannot identify the actual route. Customs clearance, trade via intermediaries, partner definitions, confidentiality and different recording dates need investigation. See [Eurostat's methodology](https://ec.europa.eu/eurostat/cache/metadata/en/ext_go_agg_esms.htm).

In eight of nine years from 2017 through 2025, Germany led on the Armenian side and Belgium led on the EU side. In each of those eight years pooling those countries minimized the distance among the 351 pairings. In 2024 both sides put Germany first and pooling Belgium with the Netherlands minimized distance. The discrepancy predates 2022. This rules out the loss of preferences as its sole origin. The [country shares](results/lanes.csv) retain blank shares for unreported observations and omit countries absent from both sides. For distance calculations those missing cells contribute zero recorded mass after reconciliation. Ties in the best pair field are broken alphabetically and have no substantive meaning.

A contrasting case is ferro-molybdenum (720270). Both systems put the Netherlands first in 2025. The distributional gap was 1.14%, yet Armenia reported 2.947 million kg and the EU 1.930 million kg, a 52.66% difference relative to EU imports. This shows why validating country weights and total volume separately matters. We cannot identify final consumers or firm-level market power.

## Changing destinations and sensitivity to the baseline

Using Armenian-reported current-dollar exports, the EU share of rolled foil rose from 83.37% to 94.00% in 2021–25. The EU-bound value fell by $21.07 million, while non-EU sales fell by $14.70 million. The denominator matters. Against 2019, EU-bound sales instead rose $11.79 million. The German share of worldwide value rose from 32.43% in 2021 to 66.90% in 2025. Worldwide country H increased from 0.163 to 0.472. The EU share of ferro-molybdenum fell from 94.25% to 66.51% over 2021–25. Non-EU sales grew $38.22 million against an EU decline of $80.48 million. This is coincident change, with no evidence that specific orders moved.

The [six-product pilot](../eu_access) motivated these two examples. The choice of products and this follow-up comparison are exploratory. [Initial scope](DESIGN.md) and [full comparisons](results/changes.csv) include the less prominent results. Only foil and ferro-molybdenum received member-level checks. No independent random sample, welfare estimate or causal impact is claimed.

## Tariff evidence

The [Commission and High Representative, SWD(2023) 367, pp. 5–7](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=celex%3A52023SC0367) report €234.00m of GSP+ use from €243.18m eligible in 2021, a reported 96.2% utilization. The €376.67m reference universe has customs-procedure and confidentiality restrictions in footnote 5. Figure 4 attributes approximately €4.1m and €5.5m of savings respectively to iron/steel and other base metals. Those are broad groups, not product-specific rates. The report notes rising 2022 trade. The missing quantity is how much trade would have occurred absent graduation.

We extracted all 14 CN8 lines under five selected HS6 codes from both the [2021](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=celex%3A32020R1577) and [2022](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=celex%3A32021R1832) schedules. Conventional rates were unchanged. [Regulation 978/2012](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=celex%3A32012R0978), Article 12 and Annex IX, provides the GSP+ suspension for qualifying origins. We checked the original and January 2022 consolidated product lists. [Regulation 2021/114](https://eur-lex.europa.eu/eli/reg_del/2021/114/oj/eng) removed Armenia from eligibility on 1 January 2022.

| HS6 | Product | CN8 lines | Conventional rate | Interpretation |
|---|---|---:|---:|---|
| 260300 | Copper ores | 1 | Free | No ad valorem preference margin |
| 720270 | Ferro-molybdenum | 1 | 2.7% | Heading 7202 in Annex IX |
| 760711 / 760719 | Foil | 3 / 2 | 7.5% | Chapter 76 excluding 7601 |
| 620342 | Cotton garments | 7 | 12% | Chapter 62 covered |
| 220421 | Wine | excluded from calculation | varies by line | Annex IX excludes the relevant range. Do not assign a uniform rate |

The four positive-margin headings show potential percentage-point exposure conditional on prior qualification and subsequent conventional treatment. Actual duties require customs preference claims, origin compliance, autonomous suspensions, quotas, trade remedies and other measures. Do not impute 96.2% to each product. The EU schedules and GSP report are distinct evidence sources. A single zero-rate product like copper cannot serve as a credible general control. No regression is fitted.

## Reproduction and safeguards

Use Python 3.12 without optimization, pycountry 24.6.1 and Poppler pdftotext. Review [UN Comtrade use terms](https://uncomtrade.org/docs/policy-on-comtrade-data-use/) before collecting. Source records stay outside Git. Run here in order, using a fresh local cache. Retain the accompanying repository's eu_access/results/annual.csv.

    python -m pip install pycountry==24.6.1
    python acquire.py /tmp/arm-dest
    python measure.py /tmp/arm-dest /tmp/arm-results
    python mirror.py /tmp/arm-dest /tmp/arm-results
    python schedule.py /tmp/arm-dest /tmp/arm-results
    python checks.py /tmp/arm-dest /tmp/arm-results
    diff -qr results /tmp/arm-results

Data extracted 21 December 2026. Compare the manifests for revised responses. UN Comtrade public preview, Armenian annual exports, single partner dimension, HS as reported. Eurostat Comext DS-045409, quantity in 100 kg converted to kg. EU27 membership is fixed. HS revisions H5/H6 are recorded and code continuity alone cannot eliminate classification changes. The EU and Armenia series are compared in kg to avoid currency and valuation differences. The annual EU total for 2018 ferro-molybdenum was missing and excluded. AM mass comparisons require positive net weights with no estimate flag for every recorded EU lane.

For current USD, unassigned mass u is the nonnegative difference between world and identified country shares (rounding below $0.05 ignored). H is bounded by the observed sum of squares and that value plus 2u times the largest share plus u². TV bounds allow half the sum of residual shares in either direction. The within-bloc field is excess country-level TV over the two-bloc distance. Only when reported totals reconcile do we use absent lanes as zero recorded mass in that distribution. We make no claim of economic impossibility or physical absence. EU member comparisons require reported member masses to reconcile with the EU aggregate within 0.05 kg. The member comparison is an extension after inspecting data, with annual, not transaction-level, matching.

For the next study, validate partner definitions using customs-procedure information, pair shipments or importer identifiers if authorized, and test whether the same reporting discrepancy arises across a broader pre-specified foil basket. The 2025 comparison alone cannot establish that the loss of preferences caused any network change.
