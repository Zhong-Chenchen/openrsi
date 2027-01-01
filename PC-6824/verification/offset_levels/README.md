# How many different additive corrections can explain the OQMD reversal?

The published H-out curve gives MAE 0.29292184 at 8,036 source rows and 1.64356649 at 803,669. Allow ±0.000001 eV/atom for coordinate extraction. For the larger model, suppose an oracle can choose a different correction for every crystal, subject only to using at most three distinct real values across all its choices. Even with access to the true errors, it cannot recover the smaller model's mean absolute error under the histogram assumptions below. The result applies to an arbitrary division into three chemical groups with one common offset per group. A continuously varying correction, such as an arbitrary scalar times each crystal's H fraction, lies outside that restriction.

A [separate per-H result](fraction.md) also excludes every shift proportional to the H fraction under the matching fraction-marginal assumption. It uses the same 92 single-bin readings and the full-size absolute moment. These two classes of corrections test different proposed mechanisms.

## Inputs and scope

We use the H-out panel of Li et al., Supplementary Figures 19 and 20, preprint v1. The coordinates, provenance, integer-denominator check and earlier constant-offset result are in the [extraction notes](../../evidence/baseline.md), [independent audit](../../evidence/drift-review.md) and [extracted data](../../results/paper.json). The two programs here read only this last JSON file. [Li et al., PDF](https://arxiv.org/pdf/2406.06489v1) · [Source archive](https://arxiv.org/src/2406.06489)

The target quantity is the absolute error of a uniformly drawn H crystal from the full-size experiment. We assume that its signed residual distribution produced the full-size plotted histogram, normalized within [−1,4] with 100 bins of width 0.05. In the count version the common H population has 13,863 records, 13,435 in range and 428 outside. Of the in-range records, 12,545 belong to 92 individually drawn bins. The remaining 890 belong to eight bins on four longer strokes. Each trusted bin contributes its recovered mass at arbitrary unknown positions in the closed bin. Closing the edges favors the oracle. The results are conditional on these readings and the correspondence of the plots to the reported experiments. The historical run weights and ordered IDs are unavailable.

## Result

All entries are lower bounds on the corrected MAE in eV/atom, truncated down to six decimal places. The first row allows the oracle to correct all 890 unallocated observations perfectly. The second row requires them to lie somewhere in the eight remaining bins. The third additionally trusts both endpoint counts on each double-width stroke.

| Histogram constraints | 1 level | 2 levels | 3 levels | 4 levels |
|---|---:|---:|---:|---:|
| 92 bins and exterior only | 0.848560 | 0.424507 | 0.305099 | 0.235587 |
| 92 bins, remaining support and exterior | 0.851904 | 0.449783 | 0.325272 | 0.236965 |
| All 100 counts and exterior | 0.890820 | 0.463586 | 0.336258 | 0.255273 |

For the first row, the exact three-level floor is 84592/277260, above 0.29292284. The one-level computation recovers the earlier 235272/277260. In particular, for any coupling of the earlier and later predictions with the same crystal and common reference, the MAE of approximating their change by **any three-valued function** is at least 84592/277260 − 0.29292284 > 0.012177 eV/atom by the triangle inequality. Under the second row this difference exceeds 0.032349. This excludes an explanation in which all changes consist of at most three additive shifts.

## Proof

Write the full residual as x and the correction levels as c₁,…,cₖ. Even an unrestricted assignment cannot do better than the nearest level for each x. For a trusted interval I with weight w the absolute error contribution is at least w times the smallest distance from any level to I. Use units of 0.05 and grid indices from 0 (−1) to 100 (+4). We may clamp all levels to that window for the distance lower bound. This weakly reduces all in-window distances and preserves a zero distance to the relevant exterior half-line for a level originally outside.

For fixed levels the unknown exterior contribution can be bounded by placing all exterior mass at whichever window edge is closer to a level. The unknown in-window portion can likewise all go to its cheapest eligible interval. Minimizing over choices of those supports commutes with minimizing over levels. For each such choice the remaining cells occur in order, with two adjacent intervals sharing at most an endpoint. Coalesce repeated cells. There is an optimal assignment of cells in consecutive blocks to sorted levels. Indeed, choose one best representative point in each interval, then its nearest level, breaking ties by the lower level. The points are ordered and the nearest level index is nondecreasing. This argument also works for point masses on the edges.

For a block with intervals [aᵢ,bᵢ] and weights wᵢ the objective for a center c is

    sum_i w_i (|a_i − c| + |b_i − c| − (b_i − a_i)) / 2.

A weighted median of the endpoints minimizes this expression, so there is an optimum with all centers on the integer grid. If L(s,t) is this minimum on cells s through t−1, the optimum for k consecutive groups through cell t−1 is

    D(k,t) = min_{s<t} [ D(k−1,s) + L(s,t) ],   D(0,0) = 0.

Splitting blocks may repeat a center, hence this also covers fewer than k distinct levels. The calculations minimize the relaxed objective. Real residuals are also constrained by the published raw MAE, so imposing that additional constraint can only increase these floors.

## Stress test without an exact pool size

Let p be the retained fraction. Keep only the 92 conditional masses, allow the remaining in-window mass in the other eight bins and put all out-of-window mass anywhere outside. For fixed levels and support choices the objective is affine in p. Its minimum over levels and support choices is concave, so the minimum over 0.82 ≤ p ≤ 1 occurs at an endpoint. The three-level floors are 394297/1343500 and 40333/134350 respectively. If each of the 92 conditional masses differs by at most 10⁻⁸ from the recovered proportion, treat the other eight bins as one unknown group. The total variation distance over these 93 categories is at most 92 × 10⁻⁸. Since every clamped distance is at most 5 eV/atom, the error allowance is at most 0.0000046. The lower bound remains at least **0.293480**, above the smaller model's upper reading. This calculation requires the indicated retention and mass accuracy. The 82% value is a retrospective sensitivity choice. At p = 0.80 the relaxed three-level floor alone would be insufficient.

## Four levels are compatible with the aggregates

Place each of the 13,435 displayed observations at 40% of its bin width from the endpoint nearest zero, using the full endpoint counts. Put the remaining 428 at the common value that gives exactly the printed full MAE, namely 171811225087/42800000000 = 4.01428095998, outside the window. With offsets {0.35, 1.05, 2.10, 3.20} and nearest-error assignment, the MAE is 129176075029/462100000000 = **0.2795413872**. Thus the reported aggregates alone permit a four-level oracle to beat the 1% error. This is a synthetic compatibility example. It uses residuals to demonstrate the logical limit of the exclusion argument. The deployable, prediction-only intervention is evaluated separately in the [locked study](../../evidence/scoring-results.md).

## Reproduction

From the PC-6824 root, with Python 3.10+ and the standard library, run

~~~sh
python3 -B verification/offset_levels/levels.py
python3 -B verification/offset_levels/enumerate_three.py
~~~

The first script uses the median and partition recursion above. The second computes distances directly for all 166,650 distinct triples of the 101 grid points, permitting unused extra levels, then rebuilds the four-level witness as individual rows. Both exact checks are in [check_output.txt](check_output.txt). The [log](log.md) records exploratory choices and failed candidate witnesses. The published figure extraction can be rerun with the instructions in the [main README](../../README.md).
