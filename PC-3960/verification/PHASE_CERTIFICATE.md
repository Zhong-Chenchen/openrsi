# Independent FH phase certificate audit

This audit was performed locally on 2027-01-01 after the coordinator's commit `748129a`. The coordinator's replay report is copied in `coordinator/report.json`; it records the clean `MODES_DIR=observed PYTHON=... sh dns/run_all.sh rebuilt` replay finishing at `20270101T093826Z`, verdict `PASS`, with all 19 trajectory comparisons and 12 analysis CSV/JSON comparisons successful. The 18-mode observations used below are copied under `observed_modes/`. Their hashes and the coordinator-artifact hashes are in `phase_certificate_sha256.txt`.

The coordinator's three scripts and outputs are copied under `coordinator/` for provenance. They are not treated as the independent implementation. `phase_certificate_independent.py` reimplements the FH reconstruction, the phase action, the Laurent triangle bound, and a terminal direct Fourier convolution without importing `forcing.triad` or any coordinator verification script.

## Coordinates and phase action

For target `k=e_i`, the observed 18 vectors are exactly the six forced vectors `±kf e_j` and the twelve sidebands `e_i∓kf e_j` for `i != j`. The saved sideband set is a target-oriented subset, so its negative partners are not all present in the 18-vector file; conjugacy is therefore checked for every pair that is present, especially all six forced pairs. Each coefficient is transverse to its saved wavevector. The maximum transverse residual in the independent check is `1.43e-17` and the maximum available-pair conjugacy residual is below `2e-15`.

For a forced pair on axis `j`, let `h=±1` label the fixed-axis circular component. At `p=s kf e_j`, the physical helical projector used in the saved decomposition is

```text
a_{s,j,h} = (u_p + i h (s e_j) × u_p)/2.
```

The same fixed-axis component at `-p` receives the conjugate phase. Thus six independent angles `theta_{j,h}` act as `z_{j,h}=exp(i theta_{j,h})` on `+p` and `conj(z_{j,h})` on `-p`; the transformed coefficients satisfy `u_-p=u_p*`, remain transverse, and leave every forced-mode energy and helicity unchanged. This is a relative velocity-phase transformation of a frozen observed field. It is not a changed forcing followed by a new Navier–Stokes integration.

On three frames per window, independent numerical invariance checks gave maximum forced-mode energy/helicity error `1.11e-16` and phase-model RHS error `6.51e-18`.

For the two transverse forced axes in target `i`, direct substitution in

```text
N_k = -i P_k sum_{p+q=k} (u_p · q) u_q
```

gives the six FH columns. The independent implementation reconstructs the stored FH group for every one of the 13 analysis windows with maximum absolute error `7.11e-18`. Three random phase vectors on each window (including first, middle and last frames) were applied to the actual 18-mode field; direct FH recomputation and the Laurent model agreed with maximum error below `2e-12` in every window.

As a separate coordinate check, the final full Fourier field of every trajectory was convolved by an independent integer-wavevector loop. In this local loop all six saved groups for all three unit-axis targets matched with maximum error `0` in the stored floating arrays; the concurrent outer audit's independent direct sum over all observed frames reports a conservative maximum `5.82e-18`. This catches a sign, axis, pressure-projection or class-label error that a reconstruction from the saved FH group alone would miss.

## Arbitrary time-dependent phases

For each frame write the frozen complete target RHS after removing its recorded FH group as `b`, and write the six positive and six negative FH columns as `a_j,c_j`. The transformed three-target, three-component RHS is

```text
b + sum_j (a_j exp(i theta_j) + c_j exp(-i theta_j)).
```

The squared norm is a finite Laurent polynomial. I merge equal frequencies first and take the sum of the moduli of all merged coefficients. The triangle inequality then bounds every possible choice of all six phases independently at every frame. Summing these per-frame upper bounds gives a rigorous upper bound on the window acceleration variance for the frozen observed fields, and therefore a lower bound on `tau_RHS/tau_eq`.

The table reports the six downward-rounded lower bounds from [the integer calculation](phase/exact-local.json). The separate floating-point reconstruction agrees within 1.01e−8 on every window.

| window | observed `tau/tau_eq` | FH removed | arbitrary-frame phase lower bound |
|---|---:|---:|---:|
| ABC `kf=3,N=24,40–80` | 2.04026403 | 1.87681217 | **1.08735079** |
| ABC `kf=4,N=24,40–80` | 5.40609525 | 4.26179099 | **1.93672533** |
| ABC `kf=5,N=30,40–80` | 5.45540512 | 5.22174008 | **2.51435280** |
| ABC `kf=4,N=32,40–80` | 5.08197708 | 4.20690045 | **2.07802054** |
| ABC `kf=4,N=40,40–80` | 4.77859105 | 3.90375707 | **1.98749153** |
| ABC `kf=4,N=24,80–200` | 4.99901107 | 4.16005043 | **2.14773686** |

All six lower bounds exceed one. Therefore, for each fixed recorded trajectory and its recorded `tau_eq`, no arbitrary frame-by-frame choice of the six forced velocity phases can restore the equilibrium ratio to one. The `N=40,kf=4` ABC algebraic subtraction requested in the task is independently reproduced: `4.77859105` becomes `3.90375707` after removing FH from the recorded `duk`.

This certificate concerns the frozen observed fields and the directly measured RHS. It does not say that changing phases of an external force and reintegrating the dynamics would leave the trajectory fixed, nor does it address phase changes of unforced modes.

## Fixed phases over an entire window

For one common six-angle vector across a window, I additionally formed the real 13×13 Gram matrix using columns

```text
[b, a_1+c_1, ..., a_6+c_6, i(a_1-c_1), ..., i(a_6-c_6)].
```

Independent BFGS searches from zero and 32 random starts reproduce the coordinator's constant-phase witnesses to about `1e-8`; the phase gradients are at most `6e-8` in the normalized quadratic. The coordinator's exact transverse-projection run (`exact-20270101T094549Z.json`) then certifies the rounded values with half-angle rationalization, integer dual matrices and Bareiss principal minors. The first `exact-20270101T094455Z.json` attempt retained tiny longitudinal components; the final run explicitly projected them and gave the same displayed bounds. A 192-bit common-denominator construction was attempted and failed; it is not used as evidence.

The fixed-phase classification is:

| family | windows with all fixed phases above 1 | windows with all fixed phases below 1 | windows whose fixed-phase range crosses 1 |
|---|---|---|---|
| ABC | all six | none | none |
| CBA | none | `kf=3,N=24`; `kf=4,N=32`; `kf=4,N=40` | `kf=4,N=24`; `kf=5,N=30`; mixed-phase CBA; `kf=4,N=24,80–200` |

For example, the exact fixed-phase upper ratio is `0.61743073` on `kf=3,N=24`, `0.95034318` on `kf=4,N=32`, and `0.98338464` on `kf=4,N=40`; those windows cannot reach one even with one common set of allowed forced-mode phases. The other CBA windows have an attainable fixed-phase range crossing one, so this phase-only test does not exclude the equilibrium value there.

All numerical residuals above are separated from the exact certificate: floating observed coefficients and direct sums are checked at the stated residuals, while the final fixed-phase endpoint values come from the copied integer-dual output. No claim is made that the frozen-field phase bound is a dynamical or asymptotic turbulence theorem.

## FH subtraction, cross terms and half-window sensitivity

For all 13 windows, the following table uses the recorded complete RHS duk and subtracts the recorded FH group algebraically while freezing every other velocity coefficient. FH^2/D is the FH self-square divided by the original total derivative variance; 2Re(base,FH)/D is the signed cross term, and without-FH is the resulting frozen-field RHS ratio. First/second values split the saved window by sample order (the continuation has its own saved time interval). The exact closure residual |D-D_base-D_FH-cross|/D is below 5e-16 in every row. Full machine-readable values, including both half-window self/cross terms, are in [fh_subtraction.csv](fh_subtraction.csv) and [fh_subtraction.json](fh_subtraction.json).

| Window | observed ratio | without FH | FH^2/D | 2Re(base,FH)/D | without FH first / second | cross first / second |
|---|---:|---:|---:|---:|---:|---:|
| abc-k3-n24-t80.npz | 2.040264 | 1.876812 | 0.4314 | -0.6131 | 2.095129 / 1.715650 | -1.0413 / -0.3937 |
| cba-k3-n24-t80.npz | 0.598065 | 0.600052 | 0.5211 | -0.5145 | 0.524516 / 0.712624 | -0.4878 / -0.5622 |
| abc-k4-n24-t80.npz | 5.406095 | 4.261791 | 1.0418 | -1.6509 | 4.687070 / 3.936298 | -1.9273 / -1.4516 |
| cba-k4-n24-t80.npz | 1.045387 | 1.009172 | 0.4767 | -0.5497 | 0.865156 / 1.116511 | -0.3953 / -0.7026 |
| abc-k5-n30-t80.npz | 5.455405 | 5.221740 | 0.8625 | -0.9540 | 4.932189 / 5.433352 | -1.2684 / -0.7321 |
| cba-k5-n30-t80.npz | 1.158953 | 1.131978 | 0.3038 | -0.3521 | 0.984899 / 1.293612 | -0.2589 / -0.4885 |
| abc-k4-n32-t80.npz | 5.081977 | 4.206900 | 0.8748 | -1.3341 | 4.137552 / 4.273747 | -1.5121 / -1.1816 |
| cba-k4-n32-t80.npz | 0.909443 | 0.914103 | 0.4053 | -0.3951 | 0.814332 / 1.013088 | -0.7168 / -0.1413 |
| abc-k4-n40-fixed-t80.npz | 4.778591 | 3.903757 | 0.7776 | -1.2760 | 4.129139 / 3.713521 | -1.6748 / -1.0059 |
| cba-k4-n40-fixed-t80.npz | 0.933486 | 0.904822 | 0.2211 | -0.2855 | 0.784380 / 1.049290 | -0.3967 / -0.1640 |
| cba-mixedphase-k4-n24-t80.npz | 0.857683 | 1.130106 | 0.3307 | 0.0933 | 1.155974 / 1.090732 | 0.0225 / 0.1694 |
| abc-k4-n24-t80to200.npz | 4.999011 | 4.160050 | 0.7108 | -1.1548 | 4.110160 / 4.204425 | -1.0442 / -1.2668 |
| cba-k4-n24-t80to200.npz | 1.185727 | 1.140347 | 0.5141 | -0.5953 | 1.342411 / 0.682611 | -0.5278 / -0.7149 |

The N=40 ABC row reproduces the requested 4.77859105 -> 3.90375707 subtraction; its signed FH cross contribution is -1.27598428 D. The same row has first/second frozen ratios 4.12913918 / 3.71352101. These are kinematic frozen-field diagnostics and inherit the original window drift and stationarity limitations.
