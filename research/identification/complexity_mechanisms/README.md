# Mechanisms of the commercial sophistication gap
Extension of the master paper, 27 December 2026. Reproduce from repository root:
```sh
python research/identification/complexity_mechanisms/decompose.py
```
Python standard library only. Inputs: fixed_scores.csv and attribution.csv.gz
in ../complexity_validation, derived from the existing 2017–19 fixed HS2 PCI
construction. This reproduces the extension from derived data, not raw trade.
No new origin or value-added observations are introduced.

Let X be covered gross export value, O the matched trade-overlap value, d
the adjustment fraction, r=dO/X, B the overlap-weighted mean fixed PCI,
A the residual-basket mean fixed PCI and G the gross-minus-adjusted score.
Then G=r(B-A), with exact midpoint identity
Delta G = Delta r*(mean B - mean A) + mean r*Delta B - mean r*Delta A.
The terms measure expansion, overlap-basket mix, and residual-basket mix.
These are accounting effects, not treatment effects or verified reexports.

Across 7 countries, 2012–23 and four positive adjustment fractions, the
script checks all 336 scores against the original published inputs, 308
annual and 280 two-year identities. Armenia's full-adjustment gap rose
0.08706 -> 0.64874 in 2021–23: expansion 0.31039 (55.3%), overlap mix
0.22530 (40.1%), residual mix 0.02600 (4.6%). The largest pre-2022
two-year change was 0.04722 (2014–16); the 2021–23 rise was 0.56169.
This is descriptive, not a significance test. At d=.25,.5,.75,1, total
changes are 0.10332,0.22697,0.37692,0.56169. Both expansion and overlap
mix are positive at each adjustment, but the residual term changes sign.

## Invariant direct sector attribution
The earlier signed contribution q_s*(gross_weight_s-adjusted_weight_s)
sums to G, but an additive change in the PCI origin reallocates its sector
terms, even though their aggregate is invariant. It captures changes in
all normalized export weights, not just screened trade. A complementary
attribution is a_s=d*O_s/X*(q_s-A). This sums to G and is invariant to
a common additive shift in PCI. The script verifies both identities and
invariance to adding 5 to PCI. Changes in a_s include changes to A; they
are not isolated causal effects of sectors.

Under d=1 the three largest positive changes in 2021–23 are HS85 electrical
equipment +0.26697, HS87 vehicles +0.12433, HS84 machinery +0.11115,
together 89.45% of the net gap increase. HS71 (precious stones/metals)
is -0.00389, compared with +0.24301 in the old normalized-weight attribution.
This does not negate the published aggregate gap or show gold trade is
unimportant; it distinguishes direct screened-basket sophistication from
renormalization of the remaining basket.

## Research extension: intermediation-to-capability conversion
Test whether temporary external trade diversion leads to persistent local
production rather than only transitory commercial rents. Hypotheses:
(1) shock-exposed export baskets rapidly gain commercial sophistication;
(2) domestic industrial response is heterogeneous and delayed;
(3) locally retained value, supplier connections, technical employment
and capital formation predict durable conversion. A negative result is
substantive too; do not assume trade intermediation is unproductive.

Proposed design: country × mapped industry × year panel with output,
manufacturing employment, real value added and productivity as independent
outcomes. Fix exposures and HS–ISIC weights before the shock; record
one-to-many mapping uncertainty. Use external legally defined product
restrictions and pre-period trade links to estimate reduced-form event
studies with country-industry, country-year and industry-year fixed effects.
Test pretrends, anticipation, alternate exposure years, spillovers, placebo
destinations, industry composition and concentration. The EU GSP graduation
and 2022 trade redirection are separate shocks with different mechanisms;
do not conflate. An IV for screened trade requires an additional exclusion
restriction: tariff and geopolitical shocks can directly affect domestic
production and investment, so do not claim a conversion coefficient is
identified from such an IV without defending or bounding this channel.
Firm-level customs origin and production records would materially
strengthen the validation. Long-run persistence needs post-shock data and
ideally variation in shock reversal. No such substantive causal results
are claimed in this extension.
