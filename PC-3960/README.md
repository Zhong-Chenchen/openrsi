# PC-3960: lowest-shell triads and short-time decorrelation

This is a **partial finite-scale result** for [Physics Commons PC-3960](https://openrsi.foundation/openrsi-physics/commons/p/PC-003960/), not a solution of its infinite-scale-separation question. For a target on a unit coordinate axis, six-axis ABC/CBA forcing, and a low-mode sphere of radius $k_f-1$, the low–forced nonlinear term vanishes exactly: the only potentially nonzero direct forced-velocity contributions pair the four transverse forced modes with unforced sidebands of length $\sqrt{k_f^2+1}$. The vanishing of the two-forced-mode term and the broader six-part interaction decomposition were already established in the [2019 study](https://arxiv.org/abs/1812.06294).

An explicit solenoidal finite Fourier example keeps every modal energy and helicity fixed while changing a sideband phase; its squared target acceleration changes from 4.01 to 0.01 through signed interference. It concerns an instantaneous field, not a stationary turbulence correlation. The [complete statement and proof](submission/solution.md), [independent triad derivation](forcing/derivation.md), and [example output](forcing/finite_phase_output.txt) show the precise assumptions and calculations.

We also ran ordinary-viscosity, fully periodic pseudospectral calculations for ABC and CBA forcing at three small forcing wavenumbers. All times below are *finite-window RHS proxies*, $\tau_{RHS}=\sqrt{\langle|u_k|^2\rangle/\langle|\dot u_k|^2\rangle}$, not established stationary autocorrelation times. The denominator is evaluated from the complete spectral equation. The equilibrium prediction is a finite spherical canonical ensemble fitted to the measured window-averaged energy and helicity inside exactly $0<|k|\le k_f-1$. The normalized time is $\Theta=k\sqrt{2E_L}\tau_{RHS}$ with $k=1$.

| Force | $k_f$ | grid | Window | $\tau_{RHS}/\tau_{eq}$ | $\Theta$ | Coherent fraction |
|---|---:|---:|---:|---:|---:|---:|
| ABC | 3 | $24^3$ | 40–80 | 2.040 | 6.230 | 0.807 |
| CBA | 3 | $24^3$ | 40–80 | 0.598 | 1.692 | 0.394 |
| ABC | 4 | $24^3$ | 40–80 | 5.406 | 12.574 | 0.971 |
| CBA | 4 | $24^3$ | 40–80 | 1.045 | 2.448 | 0.693 |
| ABC | 5 | $30^3$ | 40–80 | 5.455 | 12.365 | 0.957 |
| CBA | 5 | $30^3$ | 40–80 | 1.159 | 2.656 | 0.716 |
| ABC | 4 | $40^3$ | 40–80 | 4.779 | 11.097 | 0.945 |
| CBA | 4 | $40^3$ | 40–80 | 0.933 | 2.186 | 0.470 |

The coherent fraction is the squared finite-window mean of the complex target amplitudes divided by their mean square; it need not be a permanent mean. The higher-resolution matched-initial-condition runs give $k_{max}\eta=1.10$ and 1.15 at $k_f=4$, whereas the 24/30 grids range from 0.59 to 0.81. The target-mode variance still changes by 25% between the two halves of the $40^3$ CBA window. Extending the $24^3$ $k_f=4$ CBA run to time 200 shows a much larger window drift; one seed and finite, partly underresolved windows cannot establish statistical stationarity, convergence, or the $k_f/k_{box}\to\infty$ limit. At fixed time-window endpoints, the integration-by-parts boundary correction can also be substantial. The [full results and block sensitivity table](equilibrium/FINAL_TABLE.md) includes all grids, edge energy, half-window drift and boundary diagnostics; the [underlying data](equilibrium/analysis-final-v1/results.json) also include energy balance and positive/negative helicity. [The analysis description](equilibrium/ANALYSIS.md) defines the quantities.

The nontrivial phase control changes one CBA coordinate's relative phase while matching each forced wavevector's energy and helicity and the complete initial field. At $k_f=4,N=24$ the two $\tau_{RHS}/\tau_{eq}$ values are 1.045 and 0.858 over 40–80, but the phase-control run is underresolved and its target variance changes by about 50% between half-windows. It is not evidence of a statistically significant or asymptotic phase effect. A separate common translation of both initial field and force is an exact symmetry check.

## Verify and reproduce

Use Python 3.10, NumPy 2.0 and SciPy 1.14, or compatible versions. No network access or third-party article files are required for the numerical checks. From the repository root:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sh check_all.sh
```

The complete independent suite output is in [check_output.txt](check_output.txt). This problem uses expert review. A [clean replay](verification/README.md) regenerated all 19 trajectories from a committed archive. All 168 stored numerical arrays agreed exactly on this machine, and the comparator rejected three deliberately altered copies. To regenerate all trajectories into a fresh directory, run `sh dns/run_all.sh replayed-runs`. For details see [DATA.md](DATA.md) and [equilibrium/ANALYSIS.md](equilibrium/ANALYSIS.md). The exact finite-sphere equilibrium formula and independent 12,000-sample Gaussian tests are in [equilibrium/DERIVATION.md](equilibrium/DERIVATION.md). The finite-window endpoint identity is in [equilibrium/STATIONARITY.md](equilibrium/STATIONARITY.md).

The published 2017 paper's figures 14–15 use a half-height correlation time as a proxy, so we do not treat its plotted ratio as a direct RHS-curvature benchmark. Its arXiv equations (22) and (23) both print a repeated coordinate in one forcing component; the standard cyclic form used here is supported by the paper's Beltrami/equal-energy statements and by the independently checked [2026 review](https://arxiv.org/abs/2609.28173). The original simulation data and code were unavailable, so their numerical figures are not reproduced. Original articles and fetched full responses are not redistributed; source URLs, hashes, access logs, overlap-search limits and failures appear in [literature/README.md](literature/README.md).

The timestamped [work log](log.md) records the masked-grid error, its correction and the retained failed attempts. Complete local raw source/session snapshots remain in Git-ignored directories because they may include copyrighted or private material; the package contains only the redistributable derived data and public-safe audit material.

The final physical-mechanism test asks whether arbitrary phases of the six forced **velocity** modes could explain the ABC discrepancy while all other observed Fourier coefficients are frozen. The independent audit in [verification/PHASE_CERTIFICATE.md](verification/PHASE_CERTIFICATE.md) reconstructs FH from the saved 18-mode observations, checks the fixed-axis circular phase action and real-field conjugacy, and directly convolves each terminal full field. The $N=40,k_f=4$ ABC ratio changes from 4.77859105 to 3.90375707 when its recorded FH group is removed. More strongly, a Laurent-polynomial triangle envelope over six independently chosen phases at every frame gives ABC lower bounds 1.08735079, 1.93672533, 2.51435280, 2.07802054, 1.98749153 and 2.14773686 for the six ABC windows. Thus frozen forced-mode phase rotations alone cannot restore one in any ABC window. This is a kinematic statement about the saved fields and RHS; it is not a re-integrated changed-forcing result.

For one common six-phase vector over each whole window, the copied exact transverse-projection certificate gives ABC above one in all six windows. It gives CBA below one for $k_f=3,N=24$, $k_f=4,N=32$ and $k_f=4,N=40$; four other CBA windows have a fixed-phase range crossing one. The first integer attempt retained tiny longitudinal components and the final exact run projected them; a 192-bit common-denominator attempt failed and is not used. The independent check output and observed-mode hashes are in verification/.

## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
