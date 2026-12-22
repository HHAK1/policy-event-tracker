# The price of an outside option

[Paper](Armenia_Gas_and_Leverage.pdf) · [Research platform](https://hhak1.github.io/policy-event-tracker/publications.html?lang=en#leverage) · 22 December 2026

A physical disruption, a bargaining instrument and a policy concession are three different outcomes. The paper traces the first two in Armenia. It finds insufficient evidence for the third. The UN test examines a broad alignment hypothesis. An effect on a single negotiation could coexist with zero change on recurring votes.

## Replication

From this directory within the repository, using Python 3.12 with the standard library and assertions enabled, run

```sh
python study.py rebuilt
diff -qr results rebuilt
python -m unittest test_study
```

For typesetting use pdfLaTeX with Latin Modern, microtype, booktabs, fancyhdr, tabularx and hyperref. Run pdflatex paper.tex twice. Tables are manually typeset. References and the source of the gas input appear on page 6.

- [UN roll calls](https://digitallibrary.un.org/record/4060887) are frozen in ../../data/un_votes.json.gz. The primary comparison uses 2010–12 and 2015–17. The raw mean pools joint substantive votes. Matching averages within title and then equally across titles. Annual matching requires one record and two recorded choices per calendar year. Both periods must be complete. Repeated titles may differ substantively. Recurrence itself can be affected by political events.
- [matched.csv](results/matched.csv) and [annual.csv](results/annual.csv) identify each ballot. Codes give Armenia first, then Russia. Y, N and A mean yes, no and abstention. For a pair of earlier and later ballots, change one country's vote at a time and average over both orders. Average all cross-period pairs per title. These two components sum exactly to the agreement change. They do not measure pressure.
- [windows.csv](results/windows.csv) reports proportions, three-year windows, a pre-period check, alternative start dates and peer comparisons. Leave-one-out ranges describe sensitivity, without a sampling interpretation. The strict Russia comparison was −1.71 percentage points for 2007–09 versus 2010–12. The reference distribution changes with the window.
- [contrast.csv](results/contrast.csv) holds the ballot sample common to three countries. Fixed split requires distinct stable votes by Russia and the comparator throughout. The result depends on the comparator. On 13 Russia–France titles the agreement change with Russia is zero. On 29 Russia–US titles it is +6.90 points and on eight Russia–China titles +25 points. In both latter sets the entire relative shift comes from the same two Palestinian committee resolutions in which Armenia changed from yes to abstention. France also abstained. No country acts as an untreated control. The contrast is exploratory.
- [gas.csv](results/gas.csv) gives hypothetical annual costs at 2.229 billion cubic metres and fixed delivered quantities. The source is [Interfax reporting PSRC](https://interfax.com/newsroom/top-stories/116554/). The 2025 HS 2711 customs category in the separate trade study includes other gases. Its value cannot be converted into pipeline volume using a single price.

No independent observations of the terms of a replacement contract, Kremlin intent in 2006 or cabinet preferences absent pressure are assumed. AI-assisted research, code and translation. No peer review.

## Comparator sensitivity addendum, 22 December 2026

[Khachaturyan (2017)](https://journals.rudn.ru/political-science/article/view/15725) already compares Armenia with Russia, France and the US at the UN. [Amanov (2021)](https://ideas.repec.org/p/osf/osfxxx/6xfyu.html) studies EAEU cohesion. [Earlier research](https://doi.org/10.1177/0192512115616540) uses recurring resolutions. Our contribution is a specific attribution and selection check.

Requiring both foreign countries to take fixed, opposing positions through 2017 excludes nuclear disarmament because Russia switched. This mechanically excludes the only title with declining Armenian–Russian agreement in the 36-title panel. Screening their disagreement using only 2010–12 restores that title. For France, the sample rises from 13 to 14 and the mean change moves from zero to −7.14 percentage points. The completed six-year Armenia–Russia panel still conditions on later attendance and recurrence. This is not a prospective causal test.

Among 194 comparator codes, 121 supply at least ten titles under the earlier screen. Agreement with Russia rises on 59 of those comparator-defined sets, is flat on 24 and falls on 38. The sets overlap heavily. They are neither independent trials nor votes on a hypothesis. Across all 36 titles the change is +2.78 points for exact agreement, +0.93 giving half credit for abstention versus yes or no, and zero when only common yes or common no count, retaining all observations in the denominator.

Run python specificity.py results and python -m unittest test_specificity here. [Comparator rows](results/comparators.csv) · [Scoring rules](results/coding.csv). These are exploratory checks prompted by the original results.
