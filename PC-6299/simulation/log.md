# Planar Ewald and Monte Carlo log

Times use UTC+08 on 2027-01-01. All runs use a single process and no parallel
BLAS: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`. Local
Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1; compiler g++ 10.5.0, Linux x86-64.

## 22:06–22:09 — Sources and zero-temperature baseline, before added analysis

Public source actually opened: R. C. Gann, S. Chakravarty and G. V. Chester,
*Monte Carlo Simulation of the Classical Two-Dimensional One Component Plasma*,
NASA report (1978), [full report and tables](https://ntrs.nasa.gov/api/citations/19780021968/downloads/19780021968.pdf?attachment=true).
It explicitly specifies particles in a plane with interaction 1/r, neutralizing
background, a periodically repeated nearly-square rectangular cell, and a
triangular static lattice. Table I gives its static lattice coefficient
−1.106103 in units q²/a. Table II gives corrected thermal energies U_th/NkBT
0.32, 0.61, 0.75 at Gamma = 1, 5, 10, respectively, N=64. The report says its
thermal energy has a factor N/(N−1), using the triangular static energy. An
earlier version of this log incorrectly referred to Eq. (3.23) for the static
triangular energy; Eq. (3.23) is instead the rectangular-cell self constant.
The table is rounded to 0.01. Table VI contains g at Gamma 36 and 90; e.g. its
N=100 Monte Carlo g at Gamma 36 is 1.87 at r/a=1.74 and 0.66 at 2.60. The
values are source data, not new results. Numerical approximation and bin widths
must be taken into account when comparing them. The paper reports roughly 3000
burn-in and 10000 production moves per particle.

Public source actually opened: B. Wood et al., *Coulomb finite-size effects in
quasi-2D systems*, [full paper, appendix A](https://casinoqmc.net/downloads/2d_coulomb.pdf).
Its Eqs. (A.18)–(A.19), evaluated at z=0, show the two-dimensional lattice and
reciprocal sums, background constant and self-energy. At first I misread the PDF
text extraction as omitting the real-space denominator; on checking the
separated OCR lines 592–598, the denominator is present. This was a reading
error, not a demonstrated defect in the published formula.

Public source actually opened: [arXiv:cond-mat/0701219](https://arxiv.org/pdf/cond-mat/0701219),
Eq. (25), matching the planar background-subtracted Ewald potential for a square
cell with alpha=1/(2t), and Eq. (26), matching the self subtraction. The Wood
derivation directly permits rectangular cells.

Command:

```
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B simulation/verify_ewald.py
```

Result: triangular N=64, three alpha values 0.151565290582, 0.227347935873,
0.341021903810 all yield E/N = −1.106102586715; discrepancy from the published
rounded coefficient 4.13e−7. Maximum analytic-force versus central-difference
error 1.16e−11. Periodicity, inversion, Coulomb singularity and 1/r homogeneity
also pass. This is a static crystal baseline and algorithm verification; it is
not an independent liquid-state benchmark or a new scientific result.

The default system Python lacks NumPy (observed `ModuleNotFoundError`); a local
Python containing the packages listed above was used. An initial broad text
search was interrupted after 10 s. Direct system-network access to the official
site had failed in the coordinating process; the references above were actually
opened with the web reader, while official-problem context is the checked local
snapshot. The first disposable short MC build, at 22:11, ran 100 burn-in + 200
production sweeps at N=64, Gamma=1, seed 12345, reporting initial energy
−1.106102586848 and final total-energy drift 1.42e−14; it predates joint-output
instrumentation and is labeled `smoke`.

## 22:12 — Authorization to continue beyond baseline

Coordinator confirmed in the main project log at 14:11 UTC that published
HNC/STLS table/curve data had been reproduced from 38 checksum-verified source
files (not an independently solved HNC result). The present simulation can now
continue, subject to its own baseline checks and the same provenance limits.

## 22:12–22:14 — First published liquid-structure reproduction

Build: `g++ -O3 -std=c++17 -Wall -Wextra -Wpedantic -o simulation/mc simulation/mc.cpp`.
Single process command:

```
simulation/mc 36 10 10 62993601 3000 10000 20 1000 simulation/baseline_g36_n100_s62993601
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B simulation/analyze.py --gamma 36 --n 100 --g36-reference simulation/baseline_g36_n100_s62993601
```

This is the same N=100, Gamma=36 model as Gann Table VI, initialized with the
periodic triangular configuration, 3000 sweeps of burn-in and 10000 production
sweeps (sample every 20; 10 blocks of 1000). For 50 separately transcribed source
points at r/a=1.11–3.91, RMSE = 0.01175; maximum absolute deviation = 0.02341.
Examples (source, this run): r/a=1.51 (1.22, 1.2009), 1.74 (1.87, 1.8505),
2.60 (0.66, 0.6669), 3.51 (1.21, 1.1940). This is a finite-sample reproduction,
not a claim of exact equality; source values are rounded and the source Monte
Carlo uncertainty is not tabulated pointwise. A single seed cannot establish
between-seed uncertainty; additional seeds and sizes are needed.

E/N=−1.07727758 ± 0.00010 (block SEM), corrected Uth/NkBT=1.048182 ± 0.003504
(doubled-block SEM 0.003498), first vs second production halves 1.049037 vs
1.047327, acceptance 0.4991, maximum absolute incremental total-energy drift
6.57e−12. Maximum difference between S from density amplitudes and direct pair
sum is 3.09e−14. The exact disk-pair J0 sum and bin-integrated g differ by at
most 0.00425, consistent with a nonzero binning error. A truncated isotropic
Hankel estimate of S minus direct finite-cell S spans [−0.185, +0.149] across
individual blocks/wavevectors: missing r>R data and cell anisotropy matter, so
they must not be silently identified. The numerical S and g samples are paired
by block; the first run retains full block CSV files.

## 22:15–22:16 — Additional published energy and S(k) checks

Commands (each one process):

```
simulation/mc 1 8 8 62990101 3000 10000 50 1000 simulation/baseline_g1_n64_s62990101
simulation/mc 5 8 8 62990501 3000 10000 50 1000 simulation/baseline_g5_n64_s62990501
python -B simulation/analyze.py --gamma 1 --n 64 simulation/baseline_g1_n64_s62990101
python -B simulation/analyze.py --gamma 5 --n 64 simulation/baseline_g5_n64_s62990501
python -B simulation/check_snapshot.py simulation/baseline_g5_n64_s62990501
```

With the source's N/(N−1) convention, Gamma=1: Uth/NkBT=0.317861 ± 0.003721
(1000-sweep block SEM), versus Table II 0.32 rounded; first and second halves
0.317504, 0.318218. Gamma=5: 0.605434 ± 0.005416 versus Table II 0.61;
halves 0.601990, 0.608878. Doubling the blocks gives SEM 0.004896 and 0.006942,
respectively. Each value is still only one independently seeded chain. Periodic
snapshots and metadata were added after the first two runs; independently
recomputing the Gamma=5 final energy with the Python pair-sum Ewald gives
−64.653166706258 versus the C++ tracked −64.653166710993, a 4.74e−9 total
difference caused by finite cutoff and rounding. The new C++ output is sufficient
to repeat this snapshot check.

Another comparison with 37 directly transcribed source Table VII S(k) values at
Gamma=36, N=100 yields RMSE 0.06737. For each source wave number the simulation
half-plane reciprocal vectors with |k−k_source|≤0.04 are averaged; their angular
weights and k bins need not match the source. Examples: source k=2.55 S=0.23,
simulated shell mean k=2.5481, S=0.2444; source k=3.78 S=2.08, simulated
shell mean k=3.7857, S=2.0923. Since the source table is rounded and its shell
convention was not fully recovered, these values demonstrate broad agreement,
not pointwise equivalence.

## 22:18–22:23 — Seeds, sizes, and inversion conditioning

The source g(r), S(k), and thermal energy values were all transcribed from PDF
OCR; attempted screenshots of source pages 39 and 42 returned `Internal Error`,
so the table-by-table comparisons are provisional. Table VII's out-of-order
OCR row near k=5.75 was not included; the other 37 chosen rows are recorded in
`gann_table_vii_s36.csv`. Nothing here turns a scan-derived number into a
precision benchmark.

Commands:

```
simulation/mc 36 10 10 62993602 3000 10000 50 1000 simulation/baseline_g36_n100_s62993602
simulation/mc 36 8 8 62993603 3000 10000 50 1000 simulation/baseline_g36_n64_s62993603
simulation/mc 10 8 8 62991001 3000 10000 50 1000 simulation/baseline_g10_n64_s62991001
simulation/mc 10 8 8 62991002 3000 10000 50 1000 simulation/baseline_g10_n64_s62991002
python -B simulation/check_snapshot.py simulation/baseline_g36_n100_s62993602
python -B simulation/check_snapshot.py simulation/baseline_g36_n64_s62993603
python -B simulation/check_snapshot.py simulation/baseline_g10_n64_s62991001
python -B simulation/check_snapshot.py simulation/baseline_g10_n64_s62991002
python -B simulation/analyze.py --gamma 36 --n 100 --g36-reference simulation/baseline_g36_n100_s62993601 simulation/baseline_g36_n100_s62993602
python -B simulation/analyze.py --gamma 10 --n 64 simulation/baseline_g10_n64_s62991001 simulation/baseline_g10_n64_s62991002
python -B simulation/compare_sizes.py --small simulation/baseline_g36_n64_s62993603 --large simulation/baseline_g36_n100_s62993601 simulation/baseline_g36_n100_s62993602
python -B simulation/inversion_diagnostic.py --gamma 36 --hnc baseline/results/N2048_R40_a10/G36.npz simulation/baseline_g36_n100_s62993601 simulation/baseline_g36_n100_s62993602
```

The Γ=36,N=100 chains give corrected thermal energies 1.048182 and 1.046976;
the pooled 1000-sweep-block estimate is 1.047579 ± 0.004744 (doubled-block SEM
0.003061). Seed 2's first and second production halves are 1.038121 and
1.055830, so longer runs are warranted. Source g comparison RMSE changes from
0.01175 to 0.01179 with the second chain; S shell RMSE changes from 0.06737 to
0.06024. These are two chains, not a validated uncertainty distribution.

At Γ=36,N=64 the corrected thermal energy is 1.058054 ± 0.006080; half-block
means are 1.047804 and 1.068304. The N=64 versus N=100 g comparison has RMS
0.023221 over r/a=0.5–5.0; at r=1.725, g=1.85507 vs 1.85942, with a combined
block SEM 0.04080. This finite-size comparison is inconclusive about the
thermodynamic limit. Independent Python snapshot energy differences from C++
were 8.73e−9 for N=100 and 4.74e−9 for N=64, in total energy.

Γ=10,N=64 thermal energies for the two chains are 0.734493 and 0.750088; the
pooled block estimate is 0.742290 ± 0.005334 and doubled-block SEM is 0.005252.
Their between-seed SEM is 0.007797 but only two chains are available; neither
an exact Gaussian error nor a convergence guarantee is implied. The source
reports 0.75 to two decimals. At Γ=10 the snapshot recomputations differ from
C++ by 4.61e−9 and 4.58e−9 total energy.

Directly inverting the Γ=36,N=100 S measurements after removing the plane 1/k
Coulomb tail illustrates the ill-conditioning: at k=0.32989, S=0.0049511 ±
0.0001585 and `c_sr=54.3 ± 20.4`; at k=0.38093, S=0.0067772 ± 0.0003365 and
`c_sr=133.4 ± 23.1`. Errors are approximate block jackknife errors, not a
finite-size uncertainty bound. These two directions have different magnitudes,
so their difference is not by itself an anisotropy measurement or a proof of
HNC error. It does show that dividing by a small measured S amplifies noise and
that a reliable bridge inversion needs further constraints and uncertainty
analysis. The independent HNC arrays used only as optional diagnostic input
are supplied by the collaborating baseline calculation, not by this directory.

## 22:24 — Γ=10, N=100 comparison

```
simulation/mc 10 10 10 62991003 3000 10000 50 1000 simulation/baseline_g10_n100_s62991003
python -B simulation/analyze.py --gamma 10 --n 100 simulation/baseline_g10_n100_s62991003
python -B simulation/compare_sizes.py --small simulation/baseline_g10_n64_s62991001 simulation/baseline_g10_n64_s62991002 --large simulation/baseline_g10_n100_s62991003
python -B simulation/check_snapshot.py simulation/baseline_g10_n100_s62991003
```

Corrected thermal energy at N=100 is 0.747014 ± 0.003934 by block SEM,
doubled-block SEM 0.004531, first vs second halves 0.749443 vs 0.744584,
acceptance 0.5019. At N=64 the two-seed estimate was 0.742290 ± 0.005334;
the different system sizes have different seeds and only one N=100 seed.
The RMS difference of their sampled g(r) on 0.5≤r/a≤5 is 0.025173, combining
finite-size and statistical variation. At r/a=1.525 the N=64 mean is 1.19672
and the N=100 mean 1.11475, with combined block SEM 0.03578. This single-bin
difference and the RMS comparison are exploratory; correlations among radial
bins and across MC samples preclude treating them as many independent tests.
The independent Python snapshot energy differs from C++ by 8.56e−9 total.

## 22:25 — Clean short replay

`PYTHON=python3 sh simulation/run_checks.sh` (the local Python satisfying the
stated NumPy/SciPy requirements) compiled from source and ran the analytic
Ewald checks plus a Γ=10,N=64, seed 12345, 100 burn/200 production sweep smoke
calculation. All checks passed; full output is `check_output.txt`. The total
energy agrees with the independent Python pair sum to 4.72e−9, density and pair
definitions of S differ by at most 6e−15, and the disk-J0 histogram binning
difference is 0.00816. This smoke is not a scientifically equilibrated run.

## 2027-01-02T00:18–00:20+08:00 · Frozen-model blind Ewald runs at unseen Γ

The strict-positive λ=0.1 fit was committed as `17d2555` before generating either blind dataset. No coefficients, basis, taper, Γ-scaling, fit region, score region or metric was changed after this freeze. New independent Ewald-MC commands were:

```
g++ -O3 -std=c++17 -Wall -Wextra -Wpedantic -o simulation/mc simulation/mc.cpp
simulation/mc 20 8 8 62992001 3000 10000 50 1000 simulation/blind_g20_n64_s62992001
simulation/mc 60 8 8 62996001 1000 3000 50 500 simulation/blind_g60_n64_s62996001
```

The Γ=20 run has 10 blocks. The Γ=60 run was shortened to 3000 production sweeps after the initial longer command exceeded the local wall-clock window, and has 6 blocks. Both completed with max incremental/direct total-energy drift below 1.2e-12 and density-vs-pair S identity errors below 1e-14. `analyze.py` reports corrected thermal U/NkT 1.194865±0.023407 for Γ=60, with doubled-block SEM 0.016376. These are finite-chain diagnostics, not thermodynamic-limit errors.

`inversion/blind_predict.py` then used only the frozen `inversion/results/positive_fit.json`, with the preregistered operational rule B_G=(G/10)B_10 and ten-step bridge-amplitude continuation when direct closure overflowed. No blind data entered fitting. At unseen Γ=20,N=64, HNC RMSE versus bridge RMSE was 0.0752233→0.0323781 for g and 0.1004179→0.0542260 for S. At unseen Γ=60,N=64, values were 0.1796995→0.0780271 and 0.2478908→0.1442916. Ratios were 0.4304/0.5400 and 0.4342/0.5821. Direct closure failed with `(34, 'Numerical result out of range')` at both couplings; continuation converged with residuals 9.66e-10 and 4.52e-10. The blind simulations and predictions are retained, including the shortened Γ=60 run.

## 2027-01-01T17:14Z · Independent N=100 cross-size blind tests

The frozen positive-grid bridge and all scoring conventions were left unchanged.
I added `inversion/predict_frozen_n100.py`, which reuses the existing frozen
coefficients and operational scaling `B_G=(G/10)B_10` while targeting two new
N=100 Ewald chains. The coupling-specific burn, production, stride and block
settings match the prior blind runs: Gamma=20 used seed 62992101 with
3000/10000/50/1000, and Gamma=60 used seed 62996101 with 1000/3000/50/500.
No test data entered fitting or continuation initialization.

The new Gamma=20 chain has ten blocks, corrected thermal U/NkT 0.906730 +/-
0.007894 by block SEM, doubled-block SEM 0.005014, acceptance 0.5019 and max
absolute total-energy drift 5.51e-12. Gamma=60 has six blocks, corrected
thermal U/NkT 1.200835 +/- 0.015327, doubled-block SEM 0.010306, acceptance
0.5132 and max drift 6.24e-12. Independent Python snapshot sums differ from
the C++ tracked totals by 8.61e-9 and 8.54e-9.

The frozen bridge scores at N=100 are as follows:

| Gamma | observable | HNC RMSE | bridge RMSE | ratio | smallest exact block gain | gain SEM |
|---:|---|---:|---:|---:|---:|---:|
| 20 | g | 0.077031 | 0.027465 | 0.3565 | 0.002842 | 0.000393 |
| 20 | S | 0.100710 | 0.048409 | 0.4807 | 0.004421 | 0.000777 |
| 60 | g | 0.171806 | 0.069049 | 0.4019 | 0.019964 | 0.001764 |
| 60 | S | 0.246489 | 0.123942 | 0.5028 | 0.031869 | 0.005722 |

The independent `inversion/check_transfer.py inversion/results/frozen_n100 --predictions report.json`
replay splits every radial interpolation at its knots and confirms positive
gains in all 32 N=100 observable-by-block comparisons. HNC residuals are
6.39e-10 and 6.36e-10, and fixed continuation residuals are 9.66e-10 and
4.52e-10. Direct bridge closures again fail with the retained numerical-range
error before the ten-stage continuation. These are finite-size, one-chain
per-coupling diagnostics and do not establish a thermodynamic-limit bridge.

The N=64 versus N=100 g RMS differences over 0.5<=r/a<=5 are 0.030786 at
Gamma=20 and 0.045713 at Gamma=60. Combined block SEMs are comparable to some
pointwise differences, so these cross-size checks do not remove finite-size
uncertainty. Reproduction commands are recorded in README and use the new
script without changing `replay.sh`.

## 2027-01-01T17:20:16+00:00 · Consistent annular scores

The first N=100 draft combined midpoint g RMSEs with annular block gains and carried over the N=64 shell count. The displayed table is now generated solely from the annular dictionaries of transfer.json and frozen_n100/report.json. At N=100 there are 232 shells, and the g RMSEs are 0.077236056 to 0.027595574 at Γ=20 and 0.172212382 to 0.069621188 at Γ=60. The separate piecewise-linear integral gives 0.077235348 to 0.027595268 and 0.172218470 to 0.069628358. This supersedes the midpoint labels in the prior transcript. No model parameters changed.
