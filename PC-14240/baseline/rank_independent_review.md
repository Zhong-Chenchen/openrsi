# Independent rank-bound review

2027-01-01T12:51:55Z. All 128 maximum bounds independently computed here
agree exactly with the corresponding outputs of the coordinator's
`verify14240_rank.py`: 4 energy bands × 2 quantities × 4 samples ×
Γ ∈ {1, 3/2, 2, 3}. The 18/17-event sign-change results also agree with
`verify14240_threshold.py`; four separate exact algebraic certificates are
included in this independent implementation. There were no numerical or
assertion failures in the final run.

## Assumptions and samples

For one band and one measured quantity, let `x_i` be the table's nominal
M-subclass and `y_i` the listed P1 depth or period. The score is

`tau_a = sum_{i<j} w_i*w_j*sign(x_i-x_j)*sign(y_i-y_j) / sum_{i<j} w_i*w_j`.

One positive weight per event is shared by every pair containing that event,
with the common constraint `max(w)/min(w) <= Γ`. Tied classes or tied reported
values contribute zero to the numerator, and **all** pair masses remain in
the denominator. This is the weighted τ-a specified here, not τ-b or
Spearman rho. Reported two-decimal period/depth values are treated as exact;
the effects of rounding or measurement error are not included.

The author table contains 18 events, 17 with P1 in at least one band, and
13 with P1 in all four bands. Their common IDs are
`2,3,4,5,6,9,10,13,14,15,16,17,18`. P1 counts per band are 16, 16, 13,
14. In the low two bands event 7 is missing in the 17-event sample; the
18-event sample also supplies a hypothetical missing rank for event 11,
which the authors explicitly mark **No QPP**. The latter is a mathematical
counterfactual stress test, not a measured or necessarily meaningful latent
period. A P1 absent in a particular band need not physically exist there
even if another band has a detected component.

## Independently checked exact upper bounds

In this table, the 13-event sample has a measurement in all four bands;
the 17- and 18-event samples allow every absent rank to vary freely. Each
entry is the **maximum**, not the observed unweighted statistic.

| Quantity and band | 13, Γ=2 | 13, Γ=3 | 17, Γ=2 | 17, Γ=3 | 18, Γ=2 | 18, Γ=3 |
|---|---:|---:|---:|---:|---:|---:|
| depth 8–11 | −6/37 | −1/33 | −29/269 | 13/388 | −1/19 | 46/537 |
| depth 11–14 | −5/74 | 2/33 | −20/247 | 23/444 | −13/293 | 8/95 |
| depth 14–17 | −4/33 | 0 | 55/247 | 157/444 | 37/135 | 220/537 |
| depth 17–20 | −13/37 | −25/119 | 9/113 | 73/336 | 7/45 | 124/417 |
| period 8–11 | 29/132 | 29/81 | 57/226 | 169/444 | 11/38 | 226/537 |
| period 11–14 | 25/74 | 31/66 | 21/79 | 28/71 | 5/18 | 83/201 |
| period 14–17 | 43/165 | 56/141 | 126/269 | 333/568 | 154/317 | 408/673 |
| period 17–20 | 9/22 | 59/119 | 143/269 | 277/444 | 171/317 | 382/603 |

Thus Γ=2 forces a strictly negative depth score in both low bands under each
of these finite-sample scenarios, even if the same event weights are imposed
across bands. It does not force negative scores in the high bands with the
17/18 completion, and it does not force a nonpositive period score. Γ=3
does not preserve low-band negativity for the 17/18 scenarios. In the
14–17 keV common sample at Γ=3 the upper bound is exactly zero, so the
guarantee there is nonpositive rather than strictly negative.

The entries in the table optimize each band separately; their maximizing
weight vectors need not be the same. An explicit **single shared** Γ=3
weight vector for the 18-event counterfactual gives both low-band scores
positive: set `w=3` for event IDs `3,5,7,11,16,18` and `w=1` for the
others. Put the hypothetical event 11 below all 16 observed depths and event
7 in the gap after 8 observed depths in both bands. The resulting scores
are `20/417` (8–11 keV) and `28/417` (11–14 keV). This is a feasible
stress-test witness, not a fitted selection model. An exhaustive corner
search found no shared positive endpoint witness in the 17-event Γ=3
scenario, but that alone does **not** exclude an interior joint witness.

## Exact sign-change thresholds

The following are the first Γ ≥ 1 where the corresponding upper bound is
zero; they have distinct meanings because the 18-event calculation assigns
a hypothetical rank to the No-QPP event. With `t = Γ−1`:

| Band | 17-event Γ* | 18-event Γ* | Witness equation for 17; 18 |
|---|---:|---:|---|
| 8–11 | 2.737862036731614 | 2.372020766381082 | `13t²+t−41=0`; `18t²+3t−38=0` |
| 11–14 | 2.570562531918633 | 2.319670748434179 | `15t²−37=0`; `15t²+9t−38=0` |

For each candidate root, the implementation compares all 2¹⁷ or 2¹⁸
event-weight endpoints at that root by **integer arithmetic in its quadratic
field**, while optimizing the unobserved placements exactly. Every candidate
is nonpositive and at least one is exactly zero. A second independent
integer check brackets the crossing to 10⁻⁶. The feasible set grows with Γ,
so the maximum score is nondecreasing. Since the finite collection of
endpoint/completion numerator polynomials is strictly negative at Γ=1,
none is identically zero; hence it cannot have a zero plateau before the
certified root. This establishes that the listed crossing is the first one.

## Why missing-rank optimization is valid

For fixed weights, sort the observed values into their actual tie blocks.
Moving one missing `y_i` upward across an observed tie block changes its
score contribution by `2*sum_j w_j*sign(x_i-x_j)` over that block. This
increment is nondecreasing as `x_i` increases. Consequently the leftmost
maximizing gap is nondecreasing in class: all missing values can take their
own maximizing gaps while appearing in class order. Their mutual unequal-
class pairs can then all be concordant, and class-tied pairs contribute zero.
An exact tie with an observed block cannot exceed both adjacent placements.
For fixed ranks, the score is a linear-fractional function of any one weight
with positive denominator; an endpoint is optimal. Repeating coordinatewise
shows it suffices to enumerate event-level corners.

As a separately structured check, the code implements a dynamic program
over all missing-event weak orders: a transition may append any subset of
missing events tied with each other or with the next observed tie block.
It agreed with the optimized completion on 384 weight configurations,
including each reported endpoint witness, all-equal weights and independent
random endpoint weights. This is a complement to the general argument, not
a claim that 384 configurations exhaust all possible continuous weights.

## Reproduction and limitations

From `baseline/`, with Python 3.10+, NumPy, and Poppler `pdftotext`:

```sh
mkdir -p .local
curl -L --fail -o .local/downloaded-2610.39866v1.pdf https://arxiv.org/pdf/2610.39866v1
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 rank_independent.py --pdf .local/downloaded-2610.39866v1.pdf
```

The script accepts a locally supplied copy of the same PDF and checks its
SHA-256. It depends on the neighboring local `analyze.py` parser, not on
`issue.md`, the coordinator's algorithm, a research snapshot or a reference
results file. Its output is `rank_independent_results.json`. The table
parser was separately checked against all 79 component rows and 18 event
records in the author's source. The run used NumPy 1.26.4 and one BLAS/OpenMP
thread. Cross-comparison with the coordinator's separately run results was
performed after independent computation, not as an input to it.

These are deterministic, sample-conditional sensitivity bounds. They do not
estimate or validate detection probabilities, assert phase comparability,
establish a population relation, correct arbitrary sample selection, or prove
that unobserved band-specific QPPs or their ranks physically exist. In
particular, Γ is an assumed weight-ratio bound, not a measured property of
the HEL1OS selection process.

## Shared two-band weight certificate

A separate `joint_ratio.py` check studies one event-weight vector shared by the
8--11 and 11--14 keV depth scores. At `Gamma=5/2`, weights were represented by
integer units 2 and 5. For every one of the `2^18` event-weight corners, each
band's missing ranks were optimized over the admissible gaps. The maximum of
the scalarized numerator `2*N_8-11 + N_11-14` was exactly `-5` in these integer
units. Each interior weight vector is a multi-affine interpolation of the same
corner values, so the scalarized numerator is also at most `-5` throughout the
box. Therefore no single vector with ratio at most 2.5 can make both low-band
scores nonnegative, even when the two bands use independent missing-rank
completions.

An explicit shared witness at `Gamma=51/20=2.55` upweights events
`2,3,7,11,15,16,18`, puts event 11 below all reported depths, and puts event 7
above all reported depths in both bands. Its exact scores are
`331/155161` and `9/155161`. The verified common-weight threshold is therefore
strictly above 2.5 and at most 2.55. This interval is a shared-vector result,
not the separate bandwise tipping thresholds. The exact minimum is left open
because multi-objective feasibility need not be attained at a single corner.

Reproduction from `baseline/` uses
`PYTHONPATH=/tmp/work OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 joint_ratio.py`.
