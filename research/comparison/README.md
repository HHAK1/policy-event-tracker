# The diversification paradox

[Seven-page working paper](Diversification_Paradox.pdf) · [Interactive comparison](https://hhak1.github.io/policy-event-tracker/publications.html?lang=en#comparison) · 22 December 2026

Can spreading new import orders force a government to deepen a relationship it could otherwise avoid? In eight of twelve annual scenarios, minimising the largest new country allocation raises the minimum assigned to Russia following a simulated interruption of Chinese supply. At identical product requirements, imposing the cap cannot lower any partner's minimum. The reported magnitudes and sensitivity to modest relaxation are the substantive tests. These are exploratory exercises, not observed procurement decisions or causal estimates.

## Reproduce from a repository checkout

Use Python 3.12 with assertions enabled. Retain the sibling multiplex directory and repository data folder. The core calculation requires no network access.

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0 matplotlib==3.10.8
python run.py inputs results
python sensitivity.py
python -m unittest test_comparison
python plot.py
pdflatex -halt-on-error paper.tex
pdflatex -halt-on-error paper.tex
python display.py
```

The LaTeX source uses Latin Modern, microtype, booktabs, tabularx, fancyhdr, graphics and hyperref. The chart uses primary.csv. Paper tables are manually typeset. The optional dashboard test needs Playwright and a Chromium executable on PATH. After building the site, run python check.py /path/to/publications.html.

## Input audit

The [query manifest](inputs/manifest.csv) records 40 UN Comtrade public preview requests, 7,724 records including totals, and raw response SHA-256 digests. The JSON files store derived world totals in USD millions and shares rounded to twelve decimal places by reporter, year and HS code. No API keys. Collection date 22 December 2026. Data follow the classifications reported in [coverage.csv](inputs/coverage.csv). The analysis assumes continuity of broad product definitions across HS revisions. Unknown origin stays unallocated. We exclude domestic partners and non-ISO codes. Missing flows contribute no recorded share.

To collect a separate vintage use python collect.py /tmp/new-trade, install pycountry==26.2.16 and run python prepare.py /tmp/new-trade /tmp/new-inputs. Verify the manifest and coverage before re-estimation. Provider revisions and response metadata can change hashes. Missing chapters are excluded from affected windows. Georgia's HS 2711 was absent in 2024. The common basket uses HS 84, 85 and 87. The wider study adds HS 1001, 2711, 3004 and 31. Every included product-year must have at least 95% recorded foreign ISO coverage.

## How to read the files

- [Primary](results/primary.csv) uses the prior two years and replaces 90% of maximum feasible proportional recovery in each country and year. Dollar columns are in current USD millions. The cap applies to each country's total new orders, holding previous orders with remaining suppliers fixed. Slack5 and slack10 are new Russia minima with a 5% or 10% larger ceiling. Cap_no_extra is blank where avoiding new orders is infeasible.
- [Common](results/common.csv) compares 10%, 25% and 50% of lost Chinese value within each product. Infeasible cases remain explicit. Increase_pct is a percentage of the replacement target. Slack5_pct measures the increase remaining at a 5% looser ceiling.
- [Scenarios](results/scenarios.csv) contains 414 combinations including reverse removals, baskets, scales, windows and targets. [Exclusions](results/excluded.csv) lists 38 unavailable specifications before the three target levels. Eligible counts suppliers with positive recorded headroom. Also_increase counts positive minimum changes. Ties use a tolerance of one dollar. Tiny numerical residuals below ten cents are treated as zero.
- [Bridge](results/bridge.csv) uses the earlier Armenia-only seven-product data and 2021–24 limits for a same-dollar comparison. [Universe](results/universe.csv) compares ISO partners with the project voting-code list and the earlier inputs. The previous $860m target is feasible only with a flexible mix in this test.
- [Historical check](results/holdout.csv) reports observed shares above trailing three-year peaks for each chapter in 2024–25. The 24 checks measure breaches of a historical envelope, not accuracy under a shock.
- The independent linear programmes in test_comparison.py verify proportional maxima, caps and minimum orders using the same trade matrices as the enumerated cuts. They cannot validate economic assumptions. Repeated years and scenarios overlap.

AI assisted research, implementation and writing. No peer review or preregistration. The earlier [flexible-mix study](../multiplex/FRONTIER.md) remains available.
