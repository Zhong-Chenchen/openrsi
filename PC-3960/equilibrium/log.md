# Absolute-equilibrium work log

Times are UTC; commands run from the problem directory with one numerical
library thread. The baseline was calculated and recorded before the forced-flow
increment. The interpreter is Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1 on
x86_64 (Intel Xeon Silver 4210R). `python` below denotes that interpreter.

## 2027-01-01T07:49:09Z — source inspection

Opened the locally cached source PDFs using `pdftotext -layout`: Cameron,
Alexakis and Brachet, arXiv:1705.05281v1 (2017), pages 11, 13–16, including
Figs. 14–15, eqs. 17, 22–29, and Appendix IX; Alexakis and Brachet,
arXiv:1812.06294 (2018), section 2 and Appendix B eqs. B1–B7. The figure
correlation time is the half-height time; equation 17 is the parabolic
curvature time, not automatically the same. The figure forcing wave number
is 20. The printed final component of both ABC and CBA equations contains
`A cos(k_f y)`: this is divergence-free but does not have the stated ABC
Beltrami property or cyclic symmetry. We infer `A cos(k_f x)` from those
properties and from the text saying that CBA switches the sine factors to
cosine. This is not a verified publisher correction. Original sources:
<https://arxiv.org/abs/1705.05281>, <https://arxiv.org/abs/1812.06294>.
Cached PDFs SHA-256: 1705.05281 `c7a467768b0abdfb25361f8184e6d5480cee58ba513f3e330c5d2a8dd5fdcfbd`;
1812.06294 `f11a646bd38b344001a23893a5962c8d03780231ec953af07a28e297b10e664a`.

## 2027-01-01T07:51:13Z — first baseline attempt and correction

Independent finite-lattice Wick summation for spherical Euler truncation,
zero mean, E=1, H=0, k=(1,0,0). The matrix covariance is
`C_ij(p)=E P_ij(p)/M` where M counts all nonzero signed wave vectors
inside |p|<=K. The output is `D/(E*k^2*U)`, where
`D=<|d u_k/dt|^2>` and `U=<|u_k|^2>`.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python equilibrium/nonhelical_attempt01.py | tee equilibrium/nonhelical_attempt01.csv
```

The initial attempt mistakenly compared this ratio directly with 14/15.
Preserved as `nonhelical_attempt01.py` and `.csv`; it converged toward
approximately half of that target. Inspecting 1812.06294 Appendix B carefully,
its B7 uses an acceleration spectrum with no factor 1/2 but an energy spectrum
with a factor 1/2. The directly comparable ratio is therefore 7/15. Indeed its
preceding formulas give `D=(56/45)*pi*C^2*K^3*k^2`, `U=2C`,
`E=(4*pi/3)*C*K^3`, hence `D/(E*k^2*U)=7/15`.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python equilibrium/nonhelical_baseline.py | tee equilibrium/nonhelical_baseline.csv
```

At K=4, 8, 16, 32, 48 the finite-lattice coefficients are 0.380852480852,
0.426924742827, 0.447030222231, 0.456908256511 and 0.460151933284, versus
continuum 7/15 = 0.466666666667. The corresponding relative errors are
-18.39%, -8.52%, -4.21%, -2.09%, -1.40%. Finite-K discrepancy is expected;
it is retained in comparisons. There is no random seed in this deterministic
calculation. See code and CSV for the full input and output.

## 2027-01-01T07:55:39Z — helical finite-lattice baseline and independent sampling

Extended the baseline to all `|Kr|<1` via the covariance projectors in
`equilibrium.py`, retaining exact signed integer triads and fitting `Kr`
to supplied spherical-band `E,H`. The independent argument is in
`DERIVATION.md`. Confirmed the zero-helicity K=4 coefficient above. For a
further check generated canonical Gaussian real fields using a matrix
square-root and enforced `u_{−k}=u_k*`; independently evaluated the
unsymmetrized projected Fourier convolution without integrating a trajectory.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python equilibrium/monte_carlo_check.py | tee equilibrium/monte_carlo_check.json
```

Parameters: K=4, E=1, k=(1,0,0), 12,000 independent realizations per case,
batch 200. For Kr=0 seed 3960001, the exact total `(U,D,τ)` is
`(0.0078125, 0.00297541000666, 1.62039765326)`; sampling gives
`(0.00781850752, 0.00294933004, 1.62817184928)`. For Kr=0.7 seed 3960002,
the implied H is 1.74745443595 and exact total `(U,D,τ)` is
`(0.00559474108, 0.00220398144, 1.59325771594)`; sampling gives
`(0.00559107568, 0.00219269603, 1.59682921622)`. The Monte Carlo comparison
tests total, plus and minus channels; all individual U and D values lie within
2.58 estimated Monte Carlo standard errors of the exact result. The six-sigma
assertions passed. This checks the arithmetic and normalization, not the
physical relevance of Gaussian equilibrium to a forced flow. Raw output,
sample standard errors and every tested channel are retained in the JSON.

## 2027-01-01T07:57–08:00Z — independent solver audit

Read the actual 1812.06294 PDF pp. 5, 22–25. In addition to prior six-mode
forcing and nonlocal transfer, its Appendix C already derives the O(k_low)
helical interaction coefficient and discusses phase alignment; neither is
claimed as new here. Source-opening commands:

```sh
pdftotext -f 5 -l 5 -layout <cached-source>/1812.06294.pdf -
pdftotext -f 22 -l 25 -layout <cached-source>/1812.06294.pdf -
```

The first audit script `check_solver_attempt01.py` failed on import because an
unrelated installed `dns` package shadows the local directory. It produced
`ModuleNotFoundError: No module named 'dns.solver'` and no numerical results.
It was retained; `check_solver_independent.py` uses an explicit module path.
The traceback contained a local path and is not reproduced in public files.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python equilibrium/check_solver_independent.py | tee equilibrium/check_solver_independent.json
```

Input is the retained ABC pilot snapshot: N=24, kf=4, ν=0.025, forcing
amplitude 0.32, initially seeded 3960 at E=0.6, t=2. Independent direct
integer convolution for six target modes including high-cutoff modes matches
the rotational FFT RHS within 1.35e−16 in absolute vector norm. Parseval
energy, helicity, injection and viscous loss match independently computed
physical-space values. Instantaneous energy and helicity budget residuals
are −2.78e−17 and 7.77e−16. Over T=0.4 the relative spectral-state errors
at dt=0.08,0.04,0.02,0.01 against dt=0.0025 are 1.176e−5, 6.985e−7,
4.254e−8, 2.615e−9, with ratios 16.84,16.42,16.27. This is a short-time
verification, not long-time or spatial convergence.

## 2027-01-01T08:02:49Z–08:09:32Z — finite-flow analysis

`analysis-20270101T0805Z` was actually completed 08:02:49Z and
`analysis-20270101T0810Z` at 08:04:33Z: the labels were initially used as
versions, not accurate timestamps. Both are retained alongside
`analyze_runs_v1.py` and `analyze_runs_v2.py`. A temporary command to print a
source-sign matrix failed because of a quoted newline and was immediately
repeated with valid quoting; no input or data file changed.

Version `analysis-v3` was generated at 08:07:22–08:07:35Z from the eight
N24/N30/N32 runs, using `analyze_runs.py` and one numerical thread.
`analysis-v3.stdout` is the complete console output and the directory holds
the JSON, block values, all complex cross matrices, sample-by-sample
equilibrium fits, and summary CSV. Window `[40,80)` excludes t=80 for the
statistics; the trapezoidal energy-budget integral includes the t=80
endpoint. `grid_compare.py` produced `grid_compare.jsonl` at 08:08:17Z.
The explicitly matched initial target coefficients agree exactly on N24/N32.
The target-mode phase-sensitive L2 differences over the window are 0.850
(ABC) and 1.146 (CBA); deterministic chaotic divergence prevents treating
these numbers alone as truncation error estimates.

`analysis-phase-v1` was generated at 08:08:59Z from the nontrivial
mixed-phase CBA trajectory, and `phase_compare.py` produced
`phase_compare.json` at 08:09:32Z. The six forcing-mode energies agree
individually, all modal helicities are zero to floating precision, and
identical initial fields are reconstructed. For the z-axis forcing wavevector
the minimum normalized residual after allowing any scalar complex factor is
1: the two vector forcings cannot be related by a spatial translation.
Both the mixed and standard CBA trajectories nevertheless have large
target-mode drifts and poor cutoff-resolution indicators, so their
differences are exploratory, not a causal or converged conclusion.

Common thread-control prefix for each analysis and check is
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`; the Python
environment is given above. Recorded source-sign products sum to FH at the
corresponding samples, and the six triad classes plus viscosity sum to the
full target RHS. FH sign order is advecting p then advected q; FH combines
both source-class orders and a sign must not be labeled uniquely as
"forced" or "sideband". Real off-diagonal matrix entries represent
interference and can be negative. The unequal physical units and unequal
sample counts of the dense and source-sign records are not mixed.

## 2027-01-01T08:10–08:13Z — integer-grid bug and time-step check

The primary researcher identified noninteger roundoff in `fftfreq(n)*n`,
possibly changing the strict mask and the low-energy sphere. Enumerated all
grid points independently using `grid_mask_audit.py` and recorded the exact
axis values, membership counts and missing vectors in `grid_mask_audit.json`:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python equilibrium/grid_mask_audit.py | tee equilibrium/grid_mask_audit.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python equilibrium/initial_band_audit.py | tee equilibrium/initial_band_audit.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python equilibrium/timestep_compare.py | tee equilibrium/timestep_compare.json
```

For N24 kf3/kf4, N30 kf5 and N32 kf4 there are zero differences in low,
dealias and edge sets compared with exact integer definitions. For N40 kf4
six low-sphere axial points `(±3,0,0)` and permutations were wrongly excluded
because `3` was represented as 3.0000000000000004. Dealias and edge masks
had no membership differences. N40 runs with the old diagnostic have invalid
low-band E,H and equilibrium comparisons; they were stopped and preserved.
At the matched initial field, the missing points carry 6.23% of low energy and
raise the fitted predicted τ by 3.27%; later biases are not implied by that
initial-state calculation. The primary researcher changed the solver to round
the axis to integers and reran N40.

The saved ABC N24 kf4 trajectory at dt=0.04 was compared with the independent
dt=0.02 run over 0≤t≤20. Target-field window relative L2 difference is
5.26e−6; RHS difference is 2.01e−5; energy difference is 5.89e−7; target
endpoint difference is 1.10e−5. This does not bound errors on t=40–80.

## 2027-01-01T08:14Z — finite-window endpoint diagnostic

`stationarity_audit.py` evaluates the exact endpoint term in integration
by parts on the saved t=40 and t=80 vectors, and evaluates D with trapezoidal
quadrature over the closed window. It was run with all nine retained
N24/N30/N32 and mixed-phase `.npz` inputs; the full command is the script
name followed by those paths, and output is `stationarity_audit.jsonl`.
As a fraction of D, the endpoint term is −0.657 for ABC N24 kf4, −0.116
for ABC N32 kf4, +0.102 for CBA N24 kf4, −0.064 for CBA N32 kf4, and
+0.219 for the mixed-phase CBA N24 kf4. See `ANALYSIS.md` for the precise
fixed-start autocorrelation convention and limitations. This is a diagnostic
of the finite record rather than a test proving or disproving stationarity.

## 2027-01-01T08:16:45Z–08:18:33Z — final data and uncertainty tables

At 08:16:45Z, `analysis-final-v1/` and `analysis-final-v1.stdout` were
generated by `analyze_runs.py` on the 11 listed runs, using the thread
settings described above and the default window [40,80). The inputs are the
eight listed in `ANALYSIS.md`, plus both integer-corrected N40 runs and
`cba-mixedphase-k4-n24-t80.npz`. At 08:17:42Z the two N24 restart trajectories
were analyzed together on [80,200) into `analysis-continuation-final/` and
its `.stdout` using:

```sh
python equilibrium/analyze_runs.py --start 80 --end 200 --output-dir equilibrium/analysis-continuation-final dns/runs/abc-k4-n24-t80to200.npz dns/runs/cba-k4-n24-t80to200.npz
python equilibrium/stationarity_audit.py dns/runs/abc-k4-n40-fixed-t80.npz dns/runs/cba-k4-n40-fixed-t80.npz
python equilibrium/stationarity_audit.py --start 80 --end 200 dns/runs/abc-k4-n24-t80to200.npz dns/runs/cba-k4-n24-t80to200.npz
python equilibrium/final_table.py
```

The last three commands wrote `stationarity-n40.jsonl`,
`stationarity-continuation.jsonl`, and `FINAL_TABLE.md` respectively, via
`tee`; the table generation completed at 08:18:33Z. All are independently
reproducible from recorded `.npz` inputs. The N40 ABC/CBA endpoint terms
B/D are +0.1911/−0.0132; for N24 ABC/CBA [80,200] they are +0.0772/+0.0067.
The table contains 4,5,10,20-block variability and displays indicators of
significant slow dynamics and incomplete grid resolution. Block results,
source-helicity matrices and the raw per-sample equilibrium fits are
retained in the JSON and CSV outputs. These finite records do not justify
claims of asymptotic scale separation, independence, stationary convergence
or fully resolved turbulence.

## 2027-01-01T08:19:43.723114+00:00 — private session snapshot

The current session file was uniquely located via the session identifier and copied in full as it stood at export time into the Git-ignored private directory. The original was preserved; neither its contents nor its identifier are published here.
