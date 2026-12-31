# Input, outputs and reproducibility

The original physical input is the autonomous, periodic TTSH equation in [SOLUTION.md](SOLUTION.md); no experimental or proprietary data are used. The stochasticity below specifies only initial conditions, not stochastic forcing.

The two prior-result files `sources/pc8619/c.npz` and `d.npz` are Qian's published and licensed data, with attribution and fixed provenance in [ATTRIBUTION.md](../sources/pc8619/ATTRIBUTION.md). They contain shell densities and cumulative budgets, not the original full DNS trajectories. `budget[t,0,m]` is shell energy density, `budget[t,1,m]` cumulative advective work into the low side without $\lambda$, and `budget[t,2:4,m]` cumulative linear and cubic work. `dk` is the shell width; `shells[1:-1]` is the prior author's main fitting interval. The input files, their license and code are preserved unmodified. The delivered numerical inputs, outputs and plot have checksums in [SHA256SUMS.txt](../results/SHA256SUMS.txt), verifiable from this directory's parent with `sha256sum -c results/SHA256SUMS.txt`.

The new trajectories use `src/ttsh.py` with initial pseudo-random, projected Gaussian velocity in the physical wavenumber band 7–17, scaled to RMS speed 0.2; seed 2519, NumPy's `default_rng`. Unless explicitly changed, $\beta=0.5$, $\lambda=3.5$, $\Gamma_0=0.045$, $\Gamma_2=0.045^3$, and the domain is $[0,L)^2$. The exact Galerkin active square is $|n_x|,|n_y|<N/4$; zero Fourier mode is kept and a solenoidal, real field is enforced after every time step. The three-step-size restart checks begin from the very same final state. All times are in the equation's simulation units.

| Output | $N,L,\alpha$ | $\Gamma_2$ | step | stored time | sample interval | comment |
|---|---|---|---|---|---|---|
| `strong256-fixed.npz` | 256, 20, −6 | $0.045^3$ | .004 | 4–16 | .020 | under-resolved baseline |
| `weak256-fixed.npz` | 256, 20, −1 | $0.045^3$ | .004 | 4–16 | .020 | weak-activity comparison |
| `strong384-fixed.npz` | 384, 20, −6 | $0.045^3$ | .004 | 4–12 | .020 | larger grid; drifting low modes |
| `default2026.npz` | 256, 20, −6 | .00009 | .004 | 4–12 | .020 | exact 2026 coefficient values; our box |
| `strong256-timefine.npz` | 256, 20, −6 | $0.045^3$ | .002 | 16–22 | .002 | restart; Eulerian time correlations |
| `reference8-strong.npz` | 256, 8, −6 | $0.045^3$ | .002 | 4–12 | .010 | stronger physical cutoff, finite box |
| `reference8-weak.npz` | 256, 8, −1 | $0.045^3$ | .002 | 4–12 | .010 | matching weak comparison |
| `reference8-strong-extended.npz` | 256, 8, −6 | $0.045^3$ | .002 | 16–24 | .010 | continued after four more burn-in units |
| `strong384-extended.npz` | 384, 20, −6 | $0.045^3$ | .004 | 16–24 | .020 | continued after four more burn-in units |
| `dt-0.004/0.002/0.001.npz` | 256, 20, −6 | $0.045^3$ | as named | 16–16.1 | step × 5 | common-state time-step test |

`results/*.log` stores stdout/stderr including retained early failures; `results/analysis/*-summary.json` contains averages and correlations, and `*-shells.csv` contains every shell's averaged terms. Each new `.npz` contains JSON parameters, `time`, shell energy, advective/cubic/linear shell power, spatially computed global identities, selected complex velocity and advective Fourier modes, their indices, and the final Fourier field. `probe_shell` gives six physical-shell labels (3, 5, 7, 9, 11, 13), with at most 64 reproducibly selected positive-$k_y$ modes per shell. Different grids use the same seed number but their grid-generated initial fields are not the same physical realization.

Shell labels in the new solver are nearest integers in **physical** $k$, so shell width is 1 and cumulative cut $K$ lies at $k+1/2$; the prior files use width $2\pi/L$. Negative cumulative $\Pi$ in our files is upscale transfer; the prior files' $F=-\Pi/\lambda$ is positive for the same flux. Use these conventions before comparing time ratios. `src/analyze.py` outputs signed flux, $\tau_\Pi=kE/|\Pi|$, $\lambda\tau_\Pi$, turnover/geometric/IK candidates, and first $1/e$ Eulerian decorrelation times of velocity, advective Fourier forcing, and fluctuating cumulative flux. Correlations are demeaned, averaged over available time origins, truncated at one third of the record, and linearly interpolated; results with a crossing near a single sample spacing are poorly resolved. These are not Lagrangian or phase-resolved triad measurements.

`results/smoke.npz` and the `benchmark*.npz` are preserved short development runs. Failed solver and test stdout was redacted for local private paths in public-facing copies; original unredacted local copies are held in ignored `.private/`. The original Codex session is retained separately; the coordinating session is responsible for any redacted trajectory export and fixed public links.
