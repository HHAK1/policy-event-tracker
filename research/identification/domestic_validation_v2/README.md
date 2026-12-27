# Domestic validation and persistence — Papers II, IV and V
27 December 2026. A descriptive research extension, not a causal origin or capability estimate.

## Reproduce

From repository root:

```sh
python research/identification/domestic_validation_v2/validate.py
```

Pure standard library. Input: frozen data/sector_trade.json.gz, Git blob
d109c5cb51aa74303090606dbb056e90764aba24 (SHA-256
0f92751a598f3366bc626d23daa8bfd31f685b13ac79f5413b28c5145077e6b7);
the script rejects a nonmatching blob. The trade source was retrieved
2026-12-20, provider UN Comtrade, Armenia reporter, annual AG2, X flow,
World and Russia partners. See SECTOR_TRADE.md for source coverage and audit.
Trade units current USD, revision H5 in 2019–21 and H6 in 2022–25. HS2
comparisons are coarse; within-chapter revision/composition effects remain.
Do not splice these reporter values with the earlier harmonized BACI series.
Inputs for real output: prior armstat_recovery/priority_industry_indices.csv;
employment and VA: prior unido_panel/armenia_growth.csv. No new confidential
microdata. The transcribed official values and source links are included;
the limited public table extracts contain factual numeric values only.

### New official source verification and acquisition

- Armstat, Statistical Yearbook of Armenia 2025, Industry, tables 12.2
  (nominal production, million AMD), 12.3 (volume indices), 12.7 (mean
  annual employees, **rounded to thousands with one decimal**) and 12.8
  (industrial production capital assets at **original cost**, million AMD).
  https://www.armstat.am/file/doc/99563688.pdf ; selected divisions and
  dates transcribed from the published tables, no unobserved values imputed.
  Yearbook 2023 vehicle volume index displayed as 2.5 times; Statbank
  gives 252.8. The official methodological note and 2026 quality declaration
  confirm year-on-year volume indices and chain construction:
  https://www.armstat.am/file/Qualitydec/eng/16.2.pdf .
  Statbank matrix IC-ind-y-02:
  https://statbank.armstat.am/pxweb/en/ArmStatBank/ArmStatBank__3%20Industry%2C%20Construction%2C%20trade%20and%20services__32%20Industry__321%20Industry%2C%20RA__3211%20Yearly%20indicators/IC-ind-y-02.px/
- Armstat, Socio-Economic Situation of Armenia, January–December 2025,
  real sector, annual production in current AMD, volume indices and
  vehicle subactivities. https://www.armstat.am/file/article/sv_12_25e_121.pdf .
  Earlier release than the 2026 yearbook/updated Statbank snapshot; it
  materially disagrees with some archived 2025 volume indices. Report both
  chains, treating the January–December release as a vintage sensitivity,
  not mixing its volume index with the later one without disclosure.
- Annual exchange rates: Armstat National Accounts, 2025 yearbook,
  https://armstat.am/file/doc/99563683.pdf ; 2025 annual rate in
  https://www.armstat.am/file/article/f_sec_4_2025_1.pdf ; 2020 from
  https://www.armstat.am/file/article/hah_2025_2.pdf .
  Conversion using annual average rate approximates USD output values,
  not a direct currency conversion at each transaction date.

## 1. Domestic source reconciliation

54 of 55 audit checks pass; one already-known inconsistency in recorded 2023
electronics nominal VA vs output is explicitly flagged. Audit includes
19 available index comparisons (yearbook vs Statbank; tolerance 3 points
for rounded 2023 vehicle index), 12 nominal output, 12 rounded employment
checks (UNIDO vs yearbook), and 12 VA <= output consistency flags.
UNIDO and Armstat publications may share primary reporting data, so agreement
is publication consistency, not independent surveys. This resolves the
previous-year=100 interpretation, but not official HS-to-industry mapping.
The UNIDO employment means reconcile to rounding; zero shown in a rounded
thousand-person cell does not establish zero employees. We use observed
UNIDO employee counts for 2021–23; no 2025 employment inferred.

## 2. Level diagnostic rather than only growth rates

Construct three disjoint baskets: HS85+90 vs NACE26+27; HS84 vs NACE28;
HS87 vs NACE29. Combined HS84/85/87/90 vs NACE26–29 sums disjoint baskets.
NACE25,32,33 added to the combined production comparator is a deliberately
wide sensitivity check, not an official concordance or exhaustive plausible
producer set. It includes other goods and services. Trade value and industrial
production (current AMD, converted to USD) differ in coverage, valuation,
stocks, timing and trade margins. The ratio is a scale discrepancy — not
a bound on reexports, a utilization rate, or actual local content. In
particular, reported exports may be produced in different divisions, sold
from stocks or imported for resale.

| Year | Selected exports, USD m | NACE26–29 production, USD m equivalent | Ratio |
|---|---:|---:|---:|
| 2020 | 76.1 | 78.8 | 0.97 |
| 2021 | 117.6 | 89.8 | 1.31 |
| 2022 | 1147.8 | 101.4 | 11.32 |
| 2023 | 2034.3 | 124.6 | 16.33 |
| 2024 | 1572.3 | 156.7 | 10.04 |
| 2025 (early release output) | 1584.6 | 155.6 | 10.18 |

Under the wide comparator the ratio is 0.53 in 2021, 4.77 in 2023 and
4.29 in 2025. Thus the mismatch persists even when deliberately expanding
the production denominator. No subtraction of this ratio from 100% to infer
domestic share is scientifically valid. Changes in nominal USD also include
FX, prices and product mix; the separate real volume index is required.

## 3. Persistence and genuine domestic change

| Division | Real output 2021–23 | Real output 2021–25, Statbank chain | Alternative early-release 2025 chain | Employment 2021 to 2023 |
|---|---:|---:|---:|---:|
| 26 Electronics | -28.5% | +62.5% | +22.8% | 1092 to 538 |
| 27 Electrical equipment | -14.5% | +1.0% | +9.0% | 1323 to 1301 |
| 28 Machinery | +35.8% | +80.1% | +81.9% | 878 to 975 |
| 29 Vehicles | +1091.4% | +767.6% | +1143.1% | 2 to 23 |

The later electronics volume rise and machinery growth remain positive
using either 2025 index vintage; the precise magnitude differs materially.
The early-vintage chain combines the common 2021–24 Statbank series with
the early 2025 increment; it is a sensitivity scenario, not a fully
vintage-consistent published series. Vehicle production grew from a tiny
baseline; 2020–25 Statbank chain increases 136.8% instead of 767.6% using
2021 baseline. In the 2025 early release, all reported division 29 output
(318.7m AMD) is accounted for by NACE29.20 vehicle bodies/trailers (281.1m)
and 29.32 other parts/accessories (37.6m). This is not evidence that
Armenia manufactured the imported/exported vehicles themselves.

| Disjoint export basket | 2023 USD m | 2025 USD m | Change 2023–25 | 2025 Russia share |
|---|---:|---:|---:|---:|
| HS85+90 | 1119.5 | 1323.5 | +18.2% | 88.4% |
| HS84 | 359.7 | 201.0 | -44.1% | 84.9% |
| HS87 | 555.1 | 60.1 | -89.2% | 41.4% |

Absolute 2024 yearbook capital stock nominal historical cost relative to
2021 falls 24.1% in 26 and 28.1% in 27, rises 93.5% in 28. Historical-cost
capital stock is not a real capital measure or a gross investment flow;
depreciation, asset disposals, reporting scope and valuation matter.
Real gross output per reported worker is a provisional *gross-output*
labor productivity proxy, not real VA productivity; hours, intermediate
input use, composition and worker-reporting coverage may change.

These patterns distinguish persistent commerce without comparable early
production growth (electrical), commercial contraction alongside domestic
industrial expansion (machinery), and the collapse of vehicle commerce
from its peak despite small domestic activity. Electronics recovery is
consistent with later productive growth, not proof this growth was caused
by trade. No causal inference that a shock expired or induced learning;
2025 exposure remains substantial in several baskets.

## 4. Next identification gates

Verify an authoritative product/activity concordance (HS vintage through
NACE/ISIC), not numeric chapter matching. Obtain origin and customs
procedure, producer–trader linkage or published domestic-origin exports
and local VA by industry. Official product-level physical output tables
can provide additional targeted checks. Reconcile 2025 vintages with
the Statistical Yearbook 2026 industry table and metadata; this extension
does not establish the reason for discrepancies. Construct matched
real value added rather than interpreting inconsistent nominal VA or
gross output per worker as true productivity. Only after these steps
estimate a reduced-form shock response with frozen exposure, independent
outcomes and pre-trend/placebo checks.

Results are reproducible from archived derived series and published numeric
transcriptions. No independently replicated full econometric analysis,
confirmed legal treatment, or actual reexport classification is claimed.
