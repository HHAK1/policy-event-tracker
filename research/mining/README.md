# Who financed the recovery?

[Working paper](Zangezur_Cash_and_Credit.pdf) · [Armenian and English summary](https://hhak1.github.io/policy-event-tracker/publications.html?lang=en#mining)

Zangezur Copper Molybdenum Combine, consolidated FY2023–25. The 2025 cash-flow statement shows a large fall in payments for royalty components 2 and 3. Current charges rose. The separate reconstruction of all three components disagrees with the sustainability series in 2023 by USD 46.91m. This unresolved result is preserved by the tests. No causal effect of the June 2026 facility is estimated.

## Run locally

From this directory with Python 3.12 and assertions enabled, no network or external packages are required for the calculations.

```sh
python -m unittest test_study
python study.py /tmp/zcmc-replica
diff results.csv /tmp/zcmc-replica/results.csv
diff mix.csv /tmp/zcmc-replica/mix.csv
```

For optional source verification install Poppler. Files are listed in sources.txt in order of retrieval below. The originals remain with the issuer.

```sh
D=$(mktemp -d)
for name in 25 24 23 esg; do
  read -r url
  curl -fLsS "$url" -o "$D/$name.pdf" || exit 1
done < sources.txt
python study.py "$D/run" "$D"
diff results.csv "$D/run/results.csv"
```

For charts and typesetting use Matplotlib and TeX Live with Latin Modern, fancyhdr, booktabs, tabularx and microtype.

```sh
python -m pip install matplotlib
python charts.py
pdflatex -halt-on-error paper.tex
pdflatex -halt-on-error paper.tex
```

## Audit trail

- inputs.csv records manual transcriptions. page24 maps 2023 to the FY2024 comparative. page25 covers 2024 and 2025 in the FY2025 filing. Page numbers count the cover. The opening net royalty balance is minus 6,106,168 from FY2023 p. 5. USD royalties are from sustainability PDF p. 10. Counts are words in the reports. The source check verifies file hashes and nonzero numeric tokens on cited pages. It cannot validate line labels, signs, word counts or zero entries. Absent separate unsecured loans in 2023 are entered as zero against the reported total.
- Units are AMD thousands, except dry metric tonnes (dmt), percent, debtor counts, AMD per dollar and USD millions (usd_reported, usd_m, gap_m). Payments are positive magnitudes. Other lenders are all organisations outside the bank rows. See paper p. 6 for the 2024 discrepancy across loan schedules.
- results.csv reports possible overlaps of foreign balances with metal customers or large debtors. The second requires a common denominator. Rounding checks vary the disclosed percentage by half the last digit. min_large_foreign is a lower bound assuming each debtor belongs to one geography. related_scale divides common-control sales including services and property by revenue for scale only. This is not a customer share.
- cap covers tangible assets, intangibles and stripping. after_cap and after_dividend subtract successive cash outlays. royalty_accrual covers current components 2 and 3. charge adds component 1 and prior underprovisions. Closing net payable is payable minus receivable. gap_m equals reconstructed less published USD millions.
- mix.csv splits revenue growth symmetrically between volume and unit value where both quantities exist. The remaining lines are left unallocated. The LaTeX narrative and tables are hand-edited and should be reviewed after changing inputs.

AI-assisted working paper. The [EDB announcement](https://eabr.org/en/press/detail/eabr-podderzhit-uvelichenie-dobychi-i-pererabotki-rudy-na-zangezurskom-medno-molibdenovyy-kombinate-/) establishes signing only.
