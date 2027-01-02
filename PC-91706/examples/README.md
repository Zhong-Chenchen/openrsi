# Numerical examples for the distinct-profile construction

This directory checks the initial-energy construction in `../submission/rearrangement.md` and the energy normalization in `../submission/impulse.md`. The calculation concerns initial data only. It does not compute an Euler evolution, a median drift, or a rigorous error bound. Exact equality of energies for appropriate radii follows from continuity and the analytic bracketing argument in the proof, not from the computed approximate roots.

## Profiles and one-dimensional energy

For `j = 1, 2`, let `A_j = integral_0^1 exp(-j/(1-t)) dt` and

```
f_j(U) = exp(-j/(1-|U|^2)) / (pi A_j),  |U| < 1,
f_j(U) = 0,                              |U| >= 1.
```

The squared radius `t = |U|^2` has probability density `q_j(t) = exp(-j/(1-t))/A_j`. The angular identity

```
mean_theta log(1/|r - s exp(i theta)|) = -log(max(r,s))
```

gives the one-dimensional integral

```
Q_j(t) = integral_0^t q_j(s) ds
H_j = -integral_0^1 q_j(t) Q_j(t) log(t) dt.
```

Nested adaptive quadrature gives `H_1 = 0.579870877243` and `H_2 = 0.724968715903`. We choose `H0 = max(H_1,H_2) + log(8) = 2.804410257583`, which is strictly greater than `max(H_j) + log(4)`. The scaled densities `f_{j,b}(U) = b^-2 f_j(U/b)` have logarithmic energy `H_j - log(b)`. Their limiting matching radii and brackets are

| j | b_j^0 = exp(H_j-H0) | [b_j^0/2, 2 b_j^0] |
|---|---:|---:|
| 1 | 0.108117208079 | [0.054058604039, 0.216234416157] |
| 2 | 0.125000000000 | [0.062500000000, 0.250000000000] |

With `c = log(8)-2`, the predicted `2 pi E` is `L+c+H_j-log(b)`, while the target is `L+c+H0`. Consequently the limiting residuals at the left and right bracket endpoints are exactly `+log(2)` and `-log(2)`, respectively. The profiles are radial decreasing, so their rearrangement deficits are zero. They are distinct even after dilation, as their radial logarithms have different nonlinear curvature after any dilation.

## Direct initial-energy check

For each pair of points sampled from `f_j`, set `U_i = b(x_i,y_i)`, `r_i = sqrt(1+2 epsilon b x_i)`, and `z_i = epsilon b y_i`. This is the inverse of the proof's coordinate transformation. Then `dmu = f_j(Y) dY`, so the exact initial moments satisfy `M0 = 1` and `M2 = 1 + 2 epsilon b mean(x) = 1` by radial symmetry. For every computed case, `epsilon <= 0.2` and `b <= 0.25`; the inverse map is regular, and `|(r-1,z)| <= epsilon b * 2/(1+sqrt(1-2 epsilon b)) < epsilon`. The physical density is `w = r f_{j,b}/epsilon^2`, with a finite common amplitude bound over the displayed intervals.

Let `p = sqrt(r1*r2)`, `s^2 = ((r1-r2)^2+(z1-z2)^2)/p^2`, and `q = s^2/(s^2+4)`. We evaluate the exact angular kernel using complete elliptic integrals with parameter `m = 1-q`:

```
F(s^2) = [2(1+s^2/2) K(1-q) - (s^2+4) E(1-q)] / sqrt(s^2+4)
2 pi E = integral integral p F(s^2) dmu_1 dmu_2.
```

This expression follows by writing `cos(alpha) = 1 + s^2/2 - [s^2+2(1-cos(alpha))]/2` in the angular integral. `ellipkm1(q)` evaluates `K(1-q)` accurately near `q=0`. The variables for two independent radial samples are generated with independently scrambled four-dimensional Sobol sequences. A tabulated inverse CDF uses 65,537 points. Eight independently scrambled sequences of `2^18` points give the displayed mean and replicate standard error. The log singularity is integrable but there is no deterministic certification, and the inverse-CDF discretization is an additional approximation.

The full output records the predictions, energies, residuals, uncertainty estimates and roots for each shape, radius and epsilon. For all six shape/epsilon combinations, the computed endpoint residuals are about `+0.69316` and `-0.6931`, with standard errors about `2.2e-5`. The computed corrections at the centers approach the QMC noise floor as epsilon decreases, so the printed digits do not establish a convergence rate. The root solver uses the same finite QMC samples at each radius, and its roots inherit the quadrature uncertainty even though its numerical tolerance is smaller.

## Reproduction log

Working directory is the repository root. All three calculation commands completed with exit code 0, and their unedited stdout and stderr are kept in the indicated files. One documentation-edit command failed: invoking `python` could not import `pathlib` (ImportError: No module named pathlib). Repeating the edit with the scientific Python interpreter succeeded. No numerical run failed.

```
python3 PC-91706/examples/kernel_check.py > PC-91706/examples/kernel-output.txt 2>&1
python3 PC-91706/examples/radial_energy.py --power 16 --replicates 4 > PC-91706/examples/smoke-output.txt 2>&1
python3 PC-91706/examples/radial_energy.py --power 18 --replicates 8 > PC-91706/examples/output.txt 2>&1
```

The output records Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, inverse-CDF grid size 65,537 and initial scramble seed 91706. Each replicate increments that seed by one. The same seeds are used for both shapes and all radii, so estimates across those runs are correlated.

The kernel check compares direct adaptive integration over the azimuth with the elliptic formula at five values of `s` from 0.001 to 3. The recorded differences are at most `8.9e-16` in absolute value.
