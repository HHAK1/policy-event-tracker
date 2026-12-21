# Recovery without diversification?

[Working paper (22 pages, v2)](Armenia_Industrial_Policy.pdf) · [Bilingual summary](https://hhak1.github.io/policy-event-tracker/publications.html?lang=en#industry)

Armenia declared 20.75% more rolled foil exports by value in 2025 than in 2024. The nine importers in our panel reported a fall of 63.77% combined outside Germany. The two comparisons use different reporters and geographic coverage. The increase in concentration ranks first among 22 qualifying external suppliers, falling to 13th without Germany. Read the paper for the earlier selection year, alternative thresholds, demand adjustments and programme timing.

These are descriptive trade statistics. Destinations can be distribution hubs. National imports cannot identify a mill's suppliers. The financial examples are conditional calculations. No payment, sales contract or bank loan is inferred from eligibility. The paper and code were developed with AI assistance and await independent review.

## Reproduce

Run from the repository root or the extracted bundle. Use a disposable environment. TeX Live with Latin Modern, microtype and the packages listed in paper.tex is needed only for typesetting.

```sh
cd research/industry
python -m venv /tmp/foil-env
. /tmp/foil-env/bin/activate
python -m pip install numpy==2.3.5 pandas==2.2.3 matplotlib==3.10.8 pycountry==24.6.1
python -m unittest test_industry
python plot.py
pdflatex -halt-on-error paper.tex
pdflatex -halt-on-error paper.tex
```

This offline analysis check and figure build use the included tables after installation. The narrative and typeset tables are edited by hand. Recheck them if data change. To independently rebuild the estimates from provider responses, use fresh directories with network access.

```sh
D=$(mktemp -d)
python fetch.py "$D/wide"
python ../buyers/fetch.py "$D/buyers"
python ../markets/acquire.py "$D/exports"
python analysis.py "$D/wide" "$D/buyers" "$D/exports" "$D/replica"
python windows.py "$D/replica"
diff -qr results "$D/replica"
```

The shared exporter collector also retrieves five other products. Respect UN Comtrade rate limits. Collectors cache downloads. Provider revisions and formatting can change hashes. The manifest covers the additional World Bank and Comtrade calls in fetch.py. Raw provider responses are excluded. Prior project inputs are included as derived CSVs in the bundle. See the [full research tree](https://github.com/HHAK1/policy-event-tracker/tree/main/research) for upstream methods.

## Reading the files

- metal.csv transcribes [IMF via FRED, PALUMUSDA](https://fred.stlouisfed.org/data/PALUMUSDA) in USD per metric tonne. Dividing exports by the benchmark gives a price sensitivity measure, never physical foil tonnage.
- chain.csv joins exporter totals to national HS 7601 inputs and annual macro series. scope.csv compares HS 7607 and 760711. The two upstream annual files are foil_drivers/results/trade.csv and summary.csv.
- macro.csv follows the World Bank indicator order in fetch.py and KEYS in analysis.py. Rates and GDP shares are in percent, exchange rates in local units per dollar, REER as an index, GDP in current dollars. Missing observations remain empty.
- peers, arm_detail, markets, fixed_cohort, ranks and leave_out describe importer comparisons. Concentration is the sum of squared destination shares. Growth and shares use fractions unless indicated. The baseline requires at least USD 10 million in 2024 panel sales, positive 2025 sales and origin outside the nine importers.
- windows.csv uses eu_access/results/foil_monthly.csv. Volumes are kg, values euros, growth fractional and gaps in percentage points. stress.csv holds scenario calculations. See the paper for historical policy documents and the proposed evaluation design.

## Revision 2 • Company filings

Sections 12A–12C replace the earlier uncertainty about programme participation. FY2025 note 8 names Decision 98-N. The remaining unknowns include bank settlement dates, individual customs declarations, customer identities outside the note and the counterfactual. The May input measure is documented by the [agenda](https://www.e-gov.am/sessions/archive/2025/05/08/) and [memorandum](https://www.e-gov.am/ajax/gfn_mul.php?file_id=3795610&inst=1050799).

From research/industry, regenerate the accounts results offline with Python 3 and compare them against the included file.

```sh
python accounts.py > /tmp/firm-check.csv
diff firm_results.csv /tmp/firm-check.csv
```

For source checks install Poppler and save the two public PDFs as shown. Run with assertions enabled.

```sh
D=$(mktemp -d)
curl -fLsS https://gorcntac.am/public/files/27f08a3028f7cbd74c80fdf4386b0264.pdf -o "$D/24.pdf"
curl -fLsS https://gorcntac.am/public/files/207d19bd53fc8aef89b53b6bfea6f30e.pdf -o "$D/25.pdf"
python accounts.py "$D" > "$D/firm.csv"
diff firm_results.csv "$D/firm.csv"
```

[2024 notice](https://azdarar.am/hy/public-announcement/view/d5ce4173-3bd6-4605-b051-9199d548fe2c) · [2025 notice](https://azdarar.am/hy/public-announcement/view/033e40f3-0a27-4808-b2a0-87648f2c9408)

accounts.csv is a manual transcription in AMD thousands. Costs, outlays and deficits are positive magnitudes. Named goods edges are zero for a dash or absence from the corresponding list. Blank years are uncollected. Page numbers include covers. The optional check verifies SHA-256 and the presence of nonzero magnitudes on cited text pages. It cannot verify labels, signs, zero values or the scanned income statement (FY2025 PDF p. 7), which was read visually. The results file records shares as fractions, indices on [0,1] and money in AMD thousands. The necessary share is calculated against the 2024 lower limit, treating the residual as separate buyers. Common ownership or overlap with the named buyers changes the estimand.
