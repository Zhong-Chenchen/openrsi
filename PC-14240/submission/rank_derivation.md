# Exact finite-sample rank sensitivity

## Target and assumptions

This result is conditional on the events listed in Table 1 of the pinned
HEL1OS paper. Let x_i be the reported GOES M subclass, y_i the reported
8–11, 11–14, 14–17, or 17–20 keV P1 relative modulation depth, and let
w_i > 0 be a possible event weight. For a set of n different events define

    T(w,y) = sum_{i<j} w_i w_j sign(x_i-x_j) sign(y_i-y_j)
             / sum_{i<j} w_i w_j.

This is a weighted Kendall tau-a-type score with **all unordered distinct
event pairs in the denominator**: a tie in x or y contributes zero to the
numerator but still contributes its pair weight to the denominator. The
normalization makes the statistic invariant to common rescaling of weights.
For Gamma >= 1 we allow 1 <= w_i <= Gamma, equivalent to one global bound
max_i w_i/min_i w_i <= Gamma across the entire chosen set of events. This is
not the separate within-group Gamma of the earlier geometric-mean sensitivity
calculation in [derivation.md](derivation.md), and no numerical relation between
their tipping values is implied. We do not estimate these weights or claim
that they are the inverse detection probabilities.

For every event that lacks a reported P1 measurement in the band under study,
we allow its hypothetical y rank to be placed anywhere relative to the
reported ranks and the other missing ranks. When we include the event explicitly
labelled No QPP, assigning it a depth at all is purely a counterfactual stress
test, not a measurement or a claim that a physical QPP exists. Therefore we
also report the 17 events with at least one P1 in any band. The sensitivity
intervals below are deterministic finite-sample bounds; they are not
confidence intervals for an unobserved population. They cannot be extrapolated
to unlisted flares, a nonexistent physical observable, or a common flare phase.

## Exact observed-sample bounds

At Gamma=2, the sharp minima and maxima for the two low-energy bands are:

| Band | Sample | Missing depths | Exact minimum | Exact maximum |
|---|---:|---:|---:|---:|
| 8–11 keV | 18 listed | 2 | −101/171 | −1/19 |
| 11–14 keV | 18 listed | 2 | −105/184 | −13/293 |
| 8–11 keV | 17 with any P1 | 1 | −41/73 | −29/269 |
| 11–14 keV | 17 with any P1 | 1 | −85/158 | −20/247 |

Every possible assignment in those finite-data sensitivity classes therefore
has a negative score. These are two bands of overlapping events, not two
independent experiments. For the 13 flares with reported P1 depths in **all
four bands**, the respective Gamma=2 depth-score maxima are −6/37, −5/74,
−4/33 and −13/37. The P1 measurements are not demonstrated to describe the
same physical mode or flare phase in all bands.

The negative **sign** can also be stated without assuming that the No-QPP
event has a physical depth. Start with the 16 published depths in one low
band and include any subset of the two other listed events for which the
depth is genuinely defined, subject to the same global weight bound. If its
signed numerator were nonnegative, add each omitted event with a purely
fictitious rank either below or above every existing value. One of those two
choices changes the numerator by a nonnegative amount, because the changes
are opposite in sign; any allowed weight may be used. Repeating this would
produce an admissible 18-row completion with nonnegative numerator, contrary
to the exact upper bound above. Thus the sign remains negative for any such
subset, assuming the 16 reported ranks are valid; the numerical 18-row upper
bound does not automatically apply to the smaller subset.

Allowing all 18 listed events and Gamma=3 makes the maximum 46/537 in the
8–11 keV band and 8/95 in the 11–14 keV band. Each is a separate bandwise
optimization and is a positive witness; it does not assert that the two
maxima occur under the same weights or that either completion is physically
realized. An independent search also found a single shared Gamma=3 weight
assignment and hypothetical missing-rank completion for which the two scores
are simultaneously positive, 20/417 and 28/417; see
`baseline/rank_independent_review.md`. The two higher-energy all-18 maxima at Gamma=2 are 37/135 and 7/45,
so their signs are not fixed once missing ranks are allowed. The P1-period
scores do not inherit the depth result: for all 18 and Gamma=2 the four
period-score intervals are [−137/395, 11/38], [−119/368, 5/18],
[−86/171, 154/317], and [−78/293, 171/317].

## First sign-change thresholds

Set t=Gamma−1. The exact first Gamma at which a nonnegative score is possible,
optimizing all missing ranks and globally bounded weights, is:

| Band | Sample | Equation for first t >= 0 | Gamma* |
|---|---:|---:|---:|
| 8–11 keV | 18 listed | 18t² + 3t − 38 = 0 | 2.37202076638 |
| 11–14 keV | 18 listed | 15t² + 9t − 38 = 0 | 2.31967074843 |
| 8–11 keV | 17 with any P1 | 13t² + t − 41 = 0 | 2.73786203673 |
| 11–14 keV | 17 with any P1 | 15t² − 37 = 0 | 2.57056253192 |

Strict negativity holds for every smaller Gamma >= 1. At the stated root a
particular allowed corner and rank completion attain zero. These are sharp
sample tipping points, not estimated physical completeness, statistical
confidence limits, or tests of an intrinsic solar population. The exact
rational brackets, Gamma=2 witnesses, and retained polynomial counts are in
[solar-threshold.json](solar-threshold.json).

## Derivation and verification

Fix the ranks and all weights except w_k. Both numerator and denominator are
affine functions of w_k; the denominator is positive, so their ratio is
monotone or constant in that coordinate. Repeating for every coordinate shows
that minima and maxima occur at vertices w_i in {1,Gamma}. For rational Gamma,
the implementation scales those endpoints to integers; it identifies a
candidate using division and then verifies every candidate by exact integer
cross-multiplication and checks an explicit pairwise witness.

For fixed weights, sort observed y values. If a missing event i is inserted
after g of the observed values, its interaction with observed event j sums to

    w_i [ 2 sum_{j <= g} w_j sign(x_i-x_j)
          - sum_j w_j sign(x_i-x_j) ].

Only gaps before, between, or after distinct reported values are needed. The
difference between this expression at a later and an earlier gap is monotone
nondecreasing as x_i increases. Thus the leftmost maximizing gap can be chosen
nondecreasing in x_i for all missing events. Ordering missing events by x_i
within a common gap also maximizes every missing–missing contribution, so the
separate gap maxima can be attained jointly. Reversing the order gives the
minimum. Placing a missing value exactly on an observed or another missing
value contributes a tie; its score is an average of strict adjacent placements
and cannot exceed their extrema. This proves the rank-completion reduction
used by [verify14240_rank.py](verify14240_rank.py).

The independent [verify14240_threshold.py](verify14240_threshold.py) does not
use the gap-optimality result or the first parser. For the two low bands it
enumerates 17 missing positions for 17 events, or all 18×17=306 ordered
positions for 18 events, and respectively 2^17 or 2^18 endpoint weight
vectors per position. Writing each endpoint as w_i=1+t e_i makes the numerator
an integer quadratic A t²+B t+C. For identical (B,C), only the largest A is
needed when t>=0. The code checks every retained polynomial at the candidate
root using integer comparisons of u+v sqrt(D), after multiplication by the
positive factor 2a², and encloses the root in a rational interval. At Gamma=2
it also verifies the entire search by integer cross-multiplication against the
reported fraction and constructs a witness. At any smaller Gamma, a weight
vector is a positive multi-affine interpolation of the vertices of the root
box; the all-one vertex has strictly negative numerator for every completion,
so the numerator is strictly negative throughout the smaller box. Tied ranks
are covered by averaging neighboring strict completions.

Run both verifiers, the independent small-case checks, and their expected
numerical assertions via the package's full verification script. Input PDF and
versions are hash-checked; neither verifier needs an issue draft or outer
project files. Neither formula assumes that an unknown selection ratio has
been measured.

The supplied threshold implementation is deliberately limited to the two
actual low-energy columns: it asserts that their 16 observed depths are
distinct, and its root verifier assumes the winning polynomial is quadratic
and its root does not land exactly on a chosen rational bracket endpoint.
Independent synthetic examples show that valid other datasets can have a
linear tipping polynomial or an exact bracket-grid root and then cause that
routine to assert rather than return a result. The rank verifier likewise
requires at least one observed value. These limitations do not invalidate
the four verified data-specific certificates, but the scripts are not
general-purpose missing-rank or quadratic-root libraries; see
`survey/rank_review.md` for the examples and small-case checks.
