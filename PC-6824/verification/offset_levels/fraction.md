# A common energy per H atom cannot account for the published reversal

Suppose a model adds a constant to every H site before taking the crystal average. Its output shift has the form kZ where Z is the H atom fraction. Using only the 92 isolated histogram bars, the allowed support of the remaining eight bars, the number outside the window, the full-size absolute-error moment and the recovered Z frequencies, we obtain

    E |X − kZ| > 0.2966 eV/atom   for every real k.

Here X is the full-size prediction minus the reference. The expectation is over the empirical H panel, with arbitrary coupling between X and Z. The smaller 8,036-source model's raw MAE is at most 0.29292284 with the stated plot-reading tolerance. Thus a uniform per-H readout change alone cannot restore that accuracy. For any coupling on the same crystals the MAE of approximating the actual prediction change by kZ is greater than 0.003677 eV/atom by the triangle inequality. An additional free intercept or an environment-dependent per-H term is outside this test.

The earlier [fraction calculation](../../evidence/affine-fraction.md) gave 0.231349 with the weaker bar readings and 0.311322 when both endpoint counts of each wide stroke are trusted. The new certificate closes the former gap by using the **union** of the eight possible bins for 890 records, both exterior half-lines for 428, and the full moment in the same inequality. It makes no assignment of error ranks to chemical formulas.

## Assumptions and inputs

Use the [same full-size S19/S20 interpretation](README.md) as the multi-level test, 13,863 uniformly weighted H cases, 13,435 in the displayed window, 12,545 assigned to 92 isolated bars and 890 in the other eight bins. Write A = 1.64356649 and η = 0.000001. Assume |E|X| − A| ≤ η. The empirical Z distribution must also match the historical panel. The checker recovers it from the hydrogen and site-count columns of [the complete structure table](../../results/frozen/all.csv). The second program uses the earlier [frequency file](../../results/h_fractions.json). There are 278 distinct fractions with mean m = 0.4371868022… . Historical identities of individual structures and their order are unnecessary for the MAE exclusion. [Published figures and data lineage](../../evidence/baseline.md) · [Source data and reconstruction](../../evidence/protocol.md)

## Inequality

For any 1-Lipschitz function φ, |X−kZ| ≥ φ(X)−φ(kZ). For any scalar λ with |λ| ≤ 1 the following is a lower bound on E φ(X)

    λA − |λ|η + Σ_j (n_j/13863) inf_{x in S_j} [φ(x) − λ|x|].

The sets S_j are the 92 closed intervals of width 0.05, the union of the other eight intervals, and the exterior of (−1,4). Their counts n_j are respectively the 92 bar counts, 890 and 428. Endpoint inclusion relaxes the constraints. Apply the pointwise inequality on each set and use the range for the first absolute moment.

For k ≤ 0 the positive residuals alone give at least 1.43119. For 0 ≤ k ≤ 3.07 or k ≥ 4.46 the reverse triangle inequality gives |E|X|−km|, at least 0.30140 or 0.30628 respectively. For the remaining compact interval use nine different pairs (φ,λ). Each φ is piecewise linear with knots every 0.01 on [−1,4] and extends outwards at unit slope. Verify Lipschitz continuity by bounding every adjacent difference by 0.01. The infimum in each bin is attained at a knot because zero is a knot. On each unbounded tail it occurs at the window edge because |λ| ≤ 1.

For a block [a,b] subtract the largest E φ(kZ) over the block. The first independent program evaluates at k values spaced by 0.001 including the endpoints. E φ(kZ) is m-Lipschitz, so adding m/2000 to that maximum is sufficient. The second program sweeps all breakpoints k = j/(100 Z) for integer 0 ≤ j ≤ 400 within each block, summing the jumps in derivative with exact integer and rational arithmetic. These algorithms establish the following conservative lower bounds over all real k in their blocks, with decimal results truncated downward.

| k interval | Grid with Lipschitz allowance | Exact breakpoint sweep |
|---|---:|---:|
| [3.07, 3.28] | 0.318839 | 0.319030 |
| [3.28, 3.38] | 0.302537 | 0.302755 |
| [3.38, 3.45] | 0.297735 | 0.297933 |
| [3.45, 3.50] | 0.296782 | 0.297001 |
| [3.50, 3.55] | 0.296623 | 0.296842 |
| [3.55, 3.60] | 0.297519 | 0.297737 |
| [3.60, 3.70] | 0.298066 | 0.298268 |
| [3.70, 3.90] | 0.302454 | 0.302656 |
| [3.90, 4.46] | 0.319974 | 0.320155 |

## Reproduction

From PC-6824 run

~~~sh
python3 -I -B verification/offset_levels/check_fraction_dual.py
python3 -I -B verification/offset_levels/sweep_fraction.py
~~~

Both programs need only the standard library. The [certificate](fraction_dual.json) stores integer ordinates and λ in units of 10⁻⁷, each block's endpoints in integer thousandths, and no predicted labels. [Grid output](fraction_check.txt) · [Breakpoint output](fraction_sweep.txt)

To search for the functions again, run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B verification/offset_levels/find_fraction_dual.py > /tmp/pc6824-fraction-dual.json` with NumPy 2.0.1 and SciPy 1.14.1. For each block, the LP maximizes the above lower bound at the finite grid, using one variable per ordinate, one lower bound per support, λ and one upper bound on the correction term. The rounded functions are individually checked. Optimality and uniqueness of the optimizer output play no part in the proof.
