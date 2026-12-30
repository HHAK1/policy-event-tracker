# Real economy: national accounts, prices and labour denominator audit

## Sources
Frozen October 30, 2026 Open Data Armenia mirror of Armstat Statbank annual matrices EF-NA-08AP01 (current prices, million AMD, 2012–2025) and EF-NA-08AP03 (annual volume relatives, 2013–2025). Source resources:
- https://data.opendata.am/en/dataset/armstat-ef-na-08ap01-8424a42ca5
- https://data.opendata.am/en/dataset/armstat-ef-na-08ap03-f33a944770
- https://armstat.am/en/?nid=836&pid=0502 (Armstat GDP compilation: previous-year prices and double deflation).
- https://www.armstat.am/file/doc/99563643.pdf#page=24 (Statistical Yearbook 2025, pp. 99–100: employed by economic activity, 2022–2024, annual-average thousand persons).
- https://armstat.am/en/?nid=837&pid=0901 (LFS methods and usual-resident household scope).

The October mirror reports GDP of AMD 10,193,415.3m in 2024 and 11,317,508.7m in 2025, while the subsequent Statistical Yearbook 2026 general description reports 10,249.8bn and 11,342.7bn. These are different vintages; do not silently splice. The national accounts layer is not claimed to be the latest vintage. All source rows are kept, 24 x 14 current-price values, 24 x 13 annual volume relatives; 20 sections displayed, 280 section-years. 2022–24 LFS includes 21 categories A–U; sums differ from published totals by 0.0, -0.3, +0.1 thousand, consistent with rounded reporting. 2025 disaggregated LFS data not retrieved, despite newly published 2026 Labour Market handbook.

## Method
For each NACE section, normalize current prices to 100 in reference year b and chain annual volume relatives: R_t = R_(t-1) * q_t / 100, with R_b=100. Nominal index N_t=100*V_t/V_b; implied price index D_t=100*N_t/R_t. This index uses same-snapshot national accounts only; it is not consumer inflation or an observed producer price. Chain-linked components cannot generally be summed to aggregate GVA. No real SBS GVA is created because populations and data vintages differ. For survey-based productivity, growth = [(q_t/100)/(E_t/E_(t-1))-1]*100. LFS is a resident household survey; national accounts are domestic production and the ratio is a broad descriptive proxy, not hours-based productivity. There is sampling error and territorial coverage mismatch; real estate imputations warrant particular caution.

## Evidence
Manufacturing from 2023 to 2025: nominal national GVA +27.99%, chained real GVA +3.22%, implied price index +23.99%. SBS manufacturing GVA in 2025 is AMD 960.6bn, vs national GVA AMD 1,244.0bn (SBS/NA 77.22%). SBS nominal GVA decreased 1.17%, while the national series increased 27.99%; these are separate statistics with scope and revision differences, not contradictory estimates of the same population. No transfer of price indices to SBS. The manufacturing LFS estimate decreases from 121.5k to 113.9k between 2023 and 2024 while real national manufacturing GVA grows 1.9%; implied real GVA per employed increases +8.70%. SBS persons engaged increase over that interval. Both definitions must be kept separate. 2025 real productivity cannot be calculated from this LFS snapshot.

## Future bridge
Join real national-account growth to customs export exposure only after freezing a documented HS–NACE crosswalk, comparing industry scope and price bases, and distinguishing foreign demand from realized exports/re-exports. Existing modeled ADB input-output sectors require their own many-to-one mapping, never a naive merge by names. Long national accounts series provides outcomes for pre-trends and event studies; causal shocks still require identification and inference. Do not rank activities by a combined score. Obtain same-vintage annual Statbank tables and the full 2026 LFS publication to update these results.
