# Transfer of a positive-grid classical bridge across coupling

We ask whether a single bridge inferred at Γ=10 improves predictions for other couplings of the planar one-component 1/r plasma. The historical soft-penalty fit reached slightly negative values of g. The final fit replaces that penalty with inequalities on the 768-point Fourier–Bessel mesh (R=30). The training data are the ten paired blocks at Γ=10, N=64, seed 62991001. The constrained fit uses only these data and the earlier Γ=10 initialization. The fitted coefficients and conventions were frozen in the local research history before generating the four held-out test trajectories. The original plan named Γ=5 and 36. The choice of 20 and 60 for this additional test was exploratory.

## Construction

Write n=1/π, u_s=Γ erfc(r)/r and c_s=c+u_l with u_l=Γ erf(r)/r. Fit a correction to the Γ=10 HNC c_s consisting of twelve Gaussians of width 0.55, centered at 0.25, 0.75, …, 5.75, times a smooth cutoff from 5.75 to 6.5. The Fourier-space OZ relation gives S=1/(1−n ĉ), with g=1+inverse[(S−1)/n]. For each observable divide the mean squared residual by its squared per-bin block SEM with floors 0.02 for g and 0.04 for S, averaging separately over the two grids. Add 0.1 times the mean square coefficient and 0.1 times the mean square second difference. SLSQP minimizes half this sum subject to g≥10⁻⁸ at r≤6.5 on the mesh. The achieved minimum g is 1.00000184×10⁻⁸ and the smallest OZ denominator is 0.791073. Continuum positivity between grid points is an additional question.

On 1≤r≤5.5 with g≥0.1 set B₁₀=[log g−(g−1)+c_s+u_s] times a smooth onset on [1,1.3] and cutoff on [4.5,5.5]. Set it to zero elsewhere. Every taper uses 3x²−2x³ at a clipped affine argument x. The transferred closure uses BΓ=(Γ/10)B₁₀ in the exponent of g. Both direct solves overflowed. Ten equally spaced amplitudes converged to residuals below 10⁻⁹ at full amplitude. Test labels enter only after solving the closure. Code and coefficients are in [inversion](../inversion/README.md).

## Out-of-training results

We use 94 radial bin centers in 0.8–5.5 for g, with four-point area quadrature in each annulus. For S we average vectors of equal |k| at eight-decimal resolution in 0.5–7, resulting in 152 shells at N=64 and 232 at N=100. Each size and coupling has one independent chain. The gain is HNC MSE minus corrected MSE. The two observables use the same configurations. Block SEMs describe variation and can miss serial correlation.

| N | Γ | observable | HNC RMSE | corrected RMSE | mean gain | block SEM | smallest block gain |
|---|---|---|---:|---:|---:|---:|---:|
| 64 | 20 | g | 0.075442 | 0.032489 | 0.004636 | 0.000350 | 0.002457 |
| 64 | 20 | S | 0.100418 | 0.054226 | 0.007143 | 0.000521 | 0.004753 |
| 64 | 60 | g | 0.180122 | 0.078724 | 0.026247 | 0.001978 | 0.019883 |
| 64 | 60 | S | 0.247891 | 0.144292 | 0.040630 | 0.005643 | 0.030279 |
| 100 | 20 | g | 0.077236 | 0.027596 | 0.005204 | 0.000393 | 0.002842 |
| 100 | 20 | S | 0.100710 | 0.048409 | 0.007799 | 0.000777 | 0.004421 |
| 100 | 60 | g | 0.172212 | 0.069621 | 0.024810 | 0.001765 | 0.019963 |
| 100 | 60 | S | 0.246489 | 0.123942 | 0.045395 | 0.005722 | 0.031869 |

For fixed HNC and bridge predictions h and b on m bins, the gain on a target y is
`(||h||²−||b||²−2(h−b)·y)/m`. It is affine in y. Its minimum on the convex hull of retained block targets occurs at a block. The eight positive minima above therefore cover **all nonnegative normalized block weightings**, including truncation to any nonempty subset. The two observables share configurations. The original N=64 table has 16 blocks across two chains and 32 observable-by-block comparisons. The independent N=100 replication has one chain at each coupling, 16 blocks total and another 32 comparisons.

The N=100 replication uses seeds 62992101 and 62996101 with the same frozen bridge, score windows and coupling-specific burn and production settings. Each of the 64 comparisons also has strictly positive gain under exact spline integration.

The [standalone audit](../inversion/check_transfer.py) reads the raw Ewald CSVs separately, regroups shells and splits the radial integrals at every interpolation knot. Simpson integration of r times each linear piece is exact up to roundoff. Its largest change in any block gain is 2.67×10⁻⁶. The earlier midpoint scoring remains in [the original output](../inversion/results/blind_predictions.json), with all three conventions distinguished in the replay.

## Reproduction and limits

From the study root with BLAS threads set to one, the following commands reconstruct the test from saved blocks.

    python3 -B inversion/positive_fit.py --out .replay/work
    python3 -B inversion/blind_predict.py --out .replay/work/blind_predictions.json
    python3 -B inversion/check_transfer.py .replay/work
    python3 -B inversion/predict_frozen_n100.py --out .replay/n100/report.json
    python3 -B inversion/check_transfer.py .replay/n100 --predictions report.json

The top-level replay compares the refit to the frozen coefficients and requires both new scores. To regenerate the four Ewald runs under fresh prefixes after building the simulator, run

    simulation/mc 20 8 8 62992001 3000 10000 50 1000 .replay/work/g20
    simulation/mc 60 8 8 62996001 1000 3000 50 500 .replay/work/g60

    simulation/mc 20 10 10 62992101 3000 10000 50 1000 .replay/work/g20_n100
    simulation/mc 60 10 10 62996101 1000 3000 50 500 .replay/work/g60_n100

The last two columns before each output prefix control sample stride and block length. At Γ=60 the shorter production gives six blocks. The second inversion scheme differs by 0.2017 RMSE from the earlier soft-penalty operational bridge. Finite-cell effects, the missing low-k sector and choice of basis and taper limit identification of the physical infinite-system bridge. Quantum closures remain open. The [baseline and supporting quantum comparison](solution.md) report separate finite-data diagnostics.
