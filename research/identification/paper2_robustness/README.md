# Paper II — robustness of commercial sophistication under uncertain trade origin
27 December 2026 research extension.
Working evidence extension of the monograph, not peer-reviewed or causal. 

## Reproduce

From repository root:

```sh
python research/identification/paper2_robustness/robustness.py
python research/identification/paper2_robustness/check_lp.py  # optional independent verification, numpy and scipy
```

Input: existing complexity_validation/attribution.csv.gz and fixed_scores.csv.
The main script uses only the standard library, computes 420 score checks (7
countries × 12 years × 5 discounts), 392 benchmark/discount/country comparisons
and 707 heterogeneous scenarios on a 1 percentage point grid. The separate
HiGHS LP independently verifies 168 lower/upper extrema, using 7 countries,
2 years, and 6 positive removal budgets. Outputs are machine-readable CSVs.
These are checks of derived data, not a reconstruction of raw trade or origin records.

## Research question and estimand

Can the observed increase in overlap-sensitive commercial sophistication be
explained by an arbitrary complexity reference, one influential chapter, or an
assumption that a uniform fraction of screened trade should be removed?
The primary descriptive estimand is the change between 2021 and 2023 in
G = gross fixed-PCI weighted score minus overlap-discounted score. The adjusted
score change is a *separate* estimand and can be positive despite a rising G.
Use fixed weights in both years; no annual PCI recalibration after the shock.

## 1. Reference robustness and historical comparisons

Construct 14 pre-2022 fixed references: each annual global HS2 PCI vector
2012 through 2021, and four averages (2017–19, 2012–16, 2012–19, 2019–21).
Individual annual PCIs are archived, shared across all seven countries;
the script verifies their 2017–19 average exactly matches the existing reference.
For each reference, recompute scores for 4 discounts (.25,.5,.75,1).
Armenia ranks first in all 56 resulting cross-country comparisons of the
2021–23 gap increase. It exceeds its own maximum 2012–21 two-year increase
on all 56 specifications (eight prior overlapping windows). References are
correlated and this is not 56 independent tests, a p-value or a prospective
forecast. Some reference vectors postdate early historic windows: a retrospective
fixed-yardstick comparison, not a real-time test.

| Discount | Armenia gap change range | Residual score change range |
|---|---:|---:|
| .25 | .0884 to .1114 | +.1968 to +.3546 |
| .50 | .1945 to .2448 | +.0693 to +.2293 |
| .75 | .3238 to .4068 | -.0853 to +.0771 |
| 1.00 | .4837 to .6064 | -.2756 to -.1105 |

The gap is robust to reference choice. The sign of adjusted upgrading is
robustly positive at .25 and .50, mixed at .75, and negative at full discount.
Reported score units are fixed PCI weighted averages, not normalized ECI.

## 2. Chapter exclusions (primary 2017–19 reference)

Recompute both gross and adjusted denominators after excluding each chapter
individually or the three largest direct centered contributors jointly.
The full-discount 2021–23 gap change is positive in all 96 single-chapter
exclusions; range .3438 (excluding HS85) to .7102 (excluding HS71).
With HS84,85,87 jointly excluded the gap increase falls to .0987
from .5617: the three chapters are important but not the entire signal.
The gross score change turns negative (-.0810) in that reduced universe.
Without HS71, adjusted change is +.3446 (instead of -.1333), showing the
residual score's sensitivity to large low-PCI shifts. These are restricted
baskets, not counterfactual removal of industries from the economy; effects
cannot be added because denominators change. The direct centered attribution
in the previous module is a different decomposition.

## 3. Sharp scenario bounds without uniform sector discounts

Let x_s be gross exports, o_s the existing screened overlap, q_s fixed PCI,
X = sum x_s, O = sum o_s, N = sum q_s x_s. Rather than impose common d_s,
impose only total removed mass D = d O and 0 <= u_s <= o_s.
The score is A(u) = (N - sum_s q_s u_s)/(X-D).
For fixed D, denominator is fixed, so the sharp minimum of A is obtained
by filling removal capacity in descending q_s order and the sharp maximum
in ascending q_s order. This is fractional knapsack / linear optimization;
the greedy solution has an exchange proof (reallocate any positive removal
from lower to higher q where capacity remains to increase the removed
weighted sum). Fractional chapter removal models scenario uncertainty, not
discrete customs transactions. Verify against HiGHS.

With the same total share d of screened value removed in both years, but
allowing different feasible sector allocations by year, sharp change bounds
are [A_min,2023 - A_max,2021, A_max,2023 - A_min,2021]. Gap-change bounds
reverse the adjusted-change interval around the known gross-score change.
Extrema are attainable *within the stated scenario set*. They are not
statistical confidence intervals, bounds on actual domestic origin, or
optimal transport estimates. No independent information verifies that the
screen contains all reexports or only reexports, and true domestic VA is
not the residual score. Allowing independent allocations by year is deliberately
conservative; a common chapter-specific discount would be a different set.

| d | Adjusted change min | Adjusted change max | Gap change min | Gap change max |
|---|---:|---:|---:|---:|
| .25 | .2095 | .5212 | -.0928 | .2189 |
| .50 | .0080 | .3948 | .0336 | .4204 |
| .75 | -.1761 | .1841 | .2443 | .6045 |
| 1 | -.1333 | -.1333 | .5617 | .5617 |

At d=.50 the gap increases under every admissible allocation, *and* the
residual score improves under every admissible allocation. At d=.75 its
sign is ambiguous while the gap increases throughout. On the 1pp grid the
first strictly positive lower bound of gap change is at .45, the last
strictly positive lower bound of residual change is .51, and the first
strictly negative upper bound of residual change is .91. These are grid
diagnostics, not estimated discount thresholds or uncertainty probabilities.

## 4. How much screened value has to be removed to erase upgrading?

Given A_2021 as a specified target, 2023 A(u) <= A_2021 iff
sum_s (q_s-A_2021)*u_s >= N - A_2021*X. Sort by descending q to find
the smallest amount of 2023 screened trade whose removal *can* cross
the target, ascending q to find the smallest total mass at which even
the least favorable allocation crosses it. Both endpoints are sharp given
the scenario restrictions and the positive residual denominator. Baseline
year uses a uniform discount d0 as indicated, not a free allocation.
The crossing calculation checks the minimum allocation by recomputing the target.

| 2021 uniform discount | Minimum 2023 fraction enabling reversal | 2023 fraction guaranteeing reversal |
|---|---:|---:|
| 0 | 51.39% | 83.16% |
| .25 | 53.68% | 84.97% |
| .50 | 56.04% | 86.78% |
| .75 | 58.49% | 88.57% |
| 1 | 61.02% | 90.35% |

At .50 baseline discount, between 56.04% and 86.78% of screened value
in 2023 may or may not erase the apparent improvement depending on how
removal is allocated across chapters. Uniform 2023 threshold is 78.82%
(from the previous monograph). These thresholds are scenario parameters
not empirical estimates of a reexport share.

## What this establishes and what next

A sizable, historically unusual overlap-sensitive gap is robust to
pre-shock PCI reference and any individual chapter exclusion. The existence
and direction of even a moderate adjusted improvement must be distinguished
from the widening gap. A claim of actual domestic productive decline is
not established. The useful new contribution is a chapter-heterogeneous
sensitivity envelope and explicit origin-data requirements rather than
assuming all screened flows are reexports or choosing a preferred uniform
discount. The next measurement target is matched customs procedure/origin
and domestic manufacturing data, ideally at HS6 with a verified revision
and HS–ISIC concordance. Assess within-chapter mix and permit externally
calibrated sector-specific restrictions on removal; benchmark against actual
domestic VA and input-output data. No causal inference or first-in-literature
claim follows from the accounting/optimization identities.
