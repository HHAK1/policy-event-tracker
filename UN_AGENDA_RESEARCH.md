# Recurring UN resolutions: what explains a diplomatic alignment shift?

## Question and scope

The previous [UN roll-call study](UN_VOTE_RESEARCH.md) found that Armenia's observed same-vote rate with Russia relative to France narrowed. Does the difference also appear on recurring resolutions, or is it sensitive to the changing composition of the recorded-ballot agenda?

This is a **descriptive accounting decomposition**, not an identification strategy for the effect of an administration, country preferences, or an invariant policy position. The frozen UN v6 extract, source permissions, vote codes, date coverage and extraction audit are unchanged. The universe is recorded adopted decisions, not all UN business.

## Exact construction

Select two nonoverlapping calendar windows, an optional metadata topic filter, and two distinct comparison countries A and B. Use only ballots on which Armenia, A and B all cast yes (Y), no (N) or abstain (A). The ballot score is

```
g_r = 1[v_ARM = v_A] - 1[v_ARM = v_B]
```

It is +1 for A-only agreement, -1 for B-only agreement and 0 for both or neither. Its mean, G_t, is exactly the difference in the two same-vote rates. Units below are percentage points when multiplied by 100. This is not a sentiment score.

Group ballots by the *whole original title*, normalized by Unicode NFKC, lowercasing and whitespace collapse, with no fuzzy matching or assumed topic equivalence. Let F be the set of normalized titles observed in both windows on the three-country cast subset. Each family f has count n_ft and mean gap g_ft. On this matched domain, w_ft = n_ft / sum_{j in F} n_jt, and M_t = sum_f w_ft g_ft. Thus:

```
Delta G = G_1 - G_0
W = sum_f ((w_f0+w_f1)/2) * (g_f1-g_f0)
C = sum_f ((g_f0+g_f1)/2) * (w_f1-w_f0)
R = (G_1-M_1) - (G_0-M_0)

Delta G = W + C + R
```

W is the relative voting-gap change within recurring title families at a symmetric average mix. C is the contribution of changing title-family frequencies within shared support at symmetric average gaps. R is the residual from comparing the complete sample with the matched sample: it includes titles observed in only one period conditional on joint cast participation, and changing matched coverage. R cannot be interpreted as a pure agenda effect or as solely new topics. Matching and weighting are exact under this definition, but differently worded titles are not matched, unchanged titles may accompany altered texts, and participation changes can select different ballots. No causal inference or significance tests.

The decomposition is symmetric under reversing the periods. It uses no imputation for unsupported title families. If the intersection is empty, W, C and R are undefined rather than zero. A sensitivity calculation gives each recurring title equal weight, averaging g_f1-g_f0. Coverage reports n_matched / n_cast separately for each side. The interface flags fewer than ten matching families or under 50% matched ballot coverage on either side as a practical descriptive warning, not a significance threshold. The 2026 source is incomplete through September 17.

## Observed results

Armenia versus Russia (A) and France (B), all recorded issues, frozen UN v6 extract. Values are rounded for display; full-precision values sum exactly.

| Baseline → comparison | All shared cast n | Matched n | Recurring titles | Full gap change | Within titles W | Recurring mix C | Outside coverage R |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2008–17 → 2018–21 | 731 → 372 | 590 → 273 | 96 | -4.90 pp | -1.22 pp | +4.39 pp | -8.06 pp |
| 2018–21 → 2022–25 | 372 → 436 | 283 → 257 | 94 | -12.83 pp | -3.18 pp | +1.26 pp | -10.91 pp |
| 2008–17 → 2022–25 | 731 → 436 | 538 → 234 | 89 | -17.73 pp | -5.04 pp | +1.17 pp | -13.86 pp |

The full gap narrows from +18.88 pp to +1.15 pp in the last comparison. The recurring-title sample has matched coverage 73.60% and 53.67%, respectively. Its gap moves from +22.68 pp to +18.80 pp. Equal-family weighting gives -5.02 pp, similar to the within-family component. The large outside-coverage residual makes it especially important not to describe the entire raw gap narrowing as a change in Armenia's stance on unchanged resolutions.

For example, the recurring title concerning internally displaced persons and refugees from Abkhazia and the Tskhinvali region/South Ossetia contributes -2.34 pp to W: the gap is +100 pp in the eight eligible baseline ballots and -100 pp over two eligible comparison ballots. The website shows each country's actual votes with links to the original UN records; the change may reflect any of the three countries, and the number of comparable observations is small. This is **not** a claim about ideological alignment, territorial status or identical resolution text.

A partial 2026 comparison against 2008–17 has only two common titles and two matched comparison ballots out of 36; it is deliberately flagged as fragile.

## Replication

```sh
node tests/test_un_votes.cjs
python -m unittest discover -s tests -p test_website_un_votes.py
python build_site.py
python -m http.server 8000 --directory dist
```

Open the UN votes workspace, select 2022–25, Russia, France and all decisions; choose 2008–17 in the recurring-resolution baseline. The browser recomputes from the same verified compact dataset used for signed networks. Each title row shows raw family gaps and counts, weighted within-family contribution and the original source records. No new external data or personal rating is introduced.
