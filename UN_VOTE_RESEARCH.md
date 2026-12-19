# Diplomatic alignment through recorded General Assembly votes

**Research question:** has Armenia's observed multilateral voting alignment changed, and how sensitive is a simple same-vote statistic to common voting preferences and issue composition?

## Source and universe

United Nations Dag Hammarskjöld Library, *United Nations General Assembly Voting Data: resolutions 1 (11 December 1946) to 81/1 (17 September 2026)*, version 6 (15 October 2026), [dataset and metadata](https://digitallibrary.un.org/record/4060887). Non-commercial use, with attribution. Source CSV SHA-256: `8c2e1c6aaf427c685835e7fdf74833375ed711a28d1ee9e393163903e99e11a5`.

The input comprises 954,382 country-vote rows globally. We retain every recorded adopted decision in the source dated from Armenia's UN membership (2 March 1992) through 17 September 2026 for which Armenia has a recorded row, including non-voting rows. The compact extract contains 2,838 ballots, 541,273 country-vote rows and 196 country codes observed at some point in the period, including historic state codes. No duplicate (record ID, country) observations were found. Every retained ballot has its Y/N/A/X counts and total member rows independently reconstructed and exactly reconciled against the totals provided by the UN. Published vote codes are not altered; a dash is used for a country not listed on a given ballot. The source does not cover failed drafts or individual paragraphs, and many adopted resolutions have no recorded vote. This frozen release is not a live tally of the current UN session.

The compact record is `[date, resolution symbol, UN Digital Library record ID, title, topic tags, vote string in country-code order, [yes,no,abstain,non-voting totals]]`. The source's titles have only the standard adoption suffix removed. Direct links use the official record ID. The original source includes vote notes; users should inspect the linked record for such qualifications.

No country outside the UN vote universe is inferred to have voted. Nonparticipation X is distinct from an affirmative abstention A, and neither should be confused with explicit opposition N. The full dataset is available at the original UN source; this platform publishes a derived compact research extract.

## Method

For countries i,j, define shared cast ballots S_ij as the votes for which both countries are observed with a Y, N or A. Let M be the three-by-three contingency table on S_ij. Let n = sum(M).

- Observed agreement p_o = trace(M)/n.
- Expected agreement p_e = sum_k (sum_l M_kl)(sum_l M_lk)/n², using the pair's observed marginal distributions.
- Cohen's kappa κ = (p_o − p_e)/(1 − p_e); undefined if n = 0 or p_e = 1. This is chance-adjusted observed agreement, not a significance test. High agreement on a dominant category can produce small κ. Negative κ is not equivalent to direct yes-no conflict.
- Direct opposition = (M_YN + M_NY)/n.
- Abstention disagreement = (M_YA + M_AY + M_NA + M_AN)/n.
- Coverage = n and number of cast/non-voting/absent-from-source rows.

The three-category approach preserves abstention instead of imposing a binary ideology or ordering abstention halfway between yes and no. All results are descriptive within the recorded adopted-ballot population. Different topics, repeated resolutions, agenda-setting and participation can change the observed pattern.

For a matched comparison of Armenia with two references F and R, restrict to S_ARM,F ∩ S_ARM,R. The relative alignment gap is exactly (count of Armenia matching R alone − count of Armenia matching F alone)/n. The comparison controls for the ballot denominator; it does not control for changing agenda composition over time. The historical windows are descriptive calendar intervals (not causal estimates of a leader's effect). Annual points require at least five common cast ballots. In the network, edges require at least 20 shared cast ballots and an interactive threshold |κ| ≥ t. Positive and negative edges encode chance-adjusted agreement signs; thickness encodes |κ|. The 17 focal state codes are selected for Armenian regional, security and diplomatic relevance; rankings are available for the full state-code universe. A fully connected signed triple is structurally balanced if the product of its signs is +1. The dashboard reports balanced and all closed triangles for the focal-state graph, not a significance result or structural assertion about diplomatic alliances. Neutral/weak edges are filtered out, not treated as negative.

Topic filters are reproducible, overlapping keyword matches over UN title, agenda title and official subject strings. The separate Ukraine emergency-session filter identifies exactly symbols prefixed `A/RES/ES-11/`; it does not rely on textual guesses. Rules are stored in the extract. These are simple source metadata filters, not validated NLP classifiers or mutually exclusive issue categories.

## Empirical results

### A matched Russia–France comparison

Every number below is derived using common Armenia/Russia/France cast ballots. Percentage-point gaps are exact consequences of counts.

| Window | Shared ballots | Armenia–Russia match | Armenia–France match | Russia only | France only | Russia minus France gap |
|---|---:|---:|---:|---:|---:|---:|
| 2008–17 | 731 | 72.9% | 54.0% | 212 | 74 | +18.9 pp |
| 2018–21 | 372 | 69.1% | 55.1% | 99 | 47 | +14.0 pp |
| 2022–25 | 436 | 63.3% | 62.2% | 88 | 83 | +1.1 pp |
| 2026 through Sep 17 | 36 | 69.4% | 94.4% | 0 | 9 | −25.0 pp |

The narrowing of the first three windows is informative. It is not a finding of alliance change or a causal judgment of a government. The 2026 result is based on a much smaller incomplete-year set; issue composition matters.

### Why simple agreement alone can mislead

Pair-specific (not necessarily common-to-three) denominators, 2022–25: Armenia–Azerbaijan match 81.6%, κ 0.074, n=348; Armenia–Russia match 63.3%, κ 0.244, n=436. The difference between raw and chance-adjusted measures matters because the frequent affirmative category can inflate raw agreement. These measures are about UN votes, not bilateral relations.

### A tightly defined Ukraine case

On the ten ES-11 resolutions in the source (2022–26), Armenia recorded eight abstentions, one yes and one non-vote; Russia recorded ten no votes, France ten yes votes, Azerbaijan ten non-votes. Armenia's one affirmative was [A/RES/ES-11/8](https://digitallibrary.un.org/record/4076673), on 24 February 2025. All ten are available through the ballot explorer, not just selected examples. The sample is too small to generate a signed edge under the 20-vote network threshold, while the actual ballot table remains visible. This illustrates why identical voting, abstention and opposition are kept distinct.

## Reproducibility

```bash
curl -fL 'https://digitallibrary.un.org/record/4060887/files/2026_10_15_votes_ga.csv' -o votes.csv
python un_vote_research.py votes.csv data/un_votes.json.gz
python un_vote_research.py data/un_votes.json.gz votes.csv --verify
node tests/test_un_votes.cjs
python -m unittest discover -s tests -p test_website_un_votes.py
python build_site.py
```

The website build and deployment verify the full compact row reconciliation each time. Reproduction against the original CSV additionally validates the source hash and complete extraction. The selected dataset release is fixed for reproducibility; future UN releases need deliberate source/schema validation before incorporation. The official Armenian National Assembly archive provides individual ballots but returned HTTP 403 to the available research connection during this iteration. Domestic MP-level voting networks therefore remain separate from this international graph: no faction or individual-level record has been synthesized from aggregate parliamentary totals.

## Methodological references

- Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, 20(1), 37–46. DOI: 10.1177/001316446002000104.
- Cartwright, D. and Harary, F. (1956). Structural balance: a generalization of Heider's theory. *Psychological Review*, 63(5), 277–293. DOI: 10.1037/h0046049.
- Bailey, M. A., Strezhnev, A., and Voeten, E. (2017). Estimating dynamic state preferences from United Nations voting data. *Journal of Conflict Resolution*, 61(2), 430–456. DOI: 10.1177/0022002715595700.
- Carroll, R. and Poole, K. T. (2014). Roll-call analysis and the study of legislatures. *Oxford Handbook of Legislative Studies*. DOI: 10.1093/oxfordhb/9780199653010.013.0026.
