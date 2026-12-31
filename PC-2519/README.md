# PC-2519: a spectral-budget test of a proposed active-turbulence closure

**Partial result.** In two previously published TTSH datasets with an approximately $k^{-3/2}$ range, the measured cubic spectral work is only 0.643–0.822 times the unrenormalized quasi-normal prediction of [Mukherjee et al.](https://arxiv.org/abs/2207.12227). When the cumulative flux is anchored at the lower end of each fitted range, that closure predicts a flux change **27.03** and **26.54** times the directly measured changes. An independent, explicitly dealiased simulation gives a consistent single-shell discrepancy. This identifies a quantitative obstacle to using that closure as a mechanism; it does **not** determine the origin of the spectrum or establish a universal counterexample.

![Spectra, cubic-work ratios and boundary-anchored flux increments](results/closure_audit.png)

The two archived datasets and the prior spectral slopes are from Qingyun Qian's accepted [PC-8619 result #13963](https://github.com/OpenRSI-Foundation/physics-commons/issues/13963), **not new simulations here**. We independently reproduced its verifier and then performed the new cubic-budget analysis, including a scalar-loop cross-check and four descriptive time blocks. See [attribution and licensing](sources/pc8619/ATTRIBUTION.md). [PC-1653 result #14849](https://github.com/OpenRSI-Foundation/physics-commons/issues/14849) had already studied TTSH temporal correlations and sweeping; we do not claim those topics as new. The current problem has no official checking program and requires expert review.

We also derive two limited statements. First, infinitesimal incompressible perturbations around a spatially uniform flock have **real growth rates in the frame moving at $\lambda U$**: their only imaginary frequency in the laboratory frame is uniform advection. This rules out an intrinsic linear wave of that particular background, but it does not rule out coherent waves or sweeping about a nonuniform, time-dependent state. Second, exact $k^{-3/2}$ and $k^{3/8}$ laws and the quasi-normal cubic closure cannot all hold on an open interval in a continuous shell-budget model with positive Swift–Hohenberg coefficients. Approximate finite-range scaling and the actual discrete periodic equations are not ruled out. The derivations, sign conventions, numerical tables, and restrictions are in [submission/SOLUTION.md](submission/SOLUTION.md).

## Checks and reproduction

From this directory, with Python 3.10+, NumPy and SciPy installed:

```sh
PYTHON=python sh scripts/check_all.sh
```

The full captured output is [check_output.txt](check_output.txt). The script reproduces the attributed prior-data verifier, our new closure analysis, a separate scalar-loop analysis, direct Fourier-convolution checks of the quadratic and cubic terms, an independent conventional-advection/DOP853 time-step test, a uniform-flock eigenvalue test, a restart step-size comparison, a fixed-window grid comparison, and physical/Fourier-space checks on the saved simulation data. These are consistency checks; **none is an official checker verdict**. The saved simulation inputs and observables are described in [submission/DATA.md](submission/DATA.md). To rerun every new trajectory rather than only analyze saved outputs, use `PYTHON=python sh scripts/reproduce_runs.sh`; it writes a separate `replay/` directory and may take many CPU minutes and substantial disk space. Python, NumPy and SciPy versions used are recorded in [log.md](log.md); numerical routines use one FFT worker per run.

## Scope and limitations

The archived data have the 2022 parameters $\lambda=3.5$, $\beta=0.5$, $\Gamma_0=0.045$, $\Gamma_2=0.045^3$, $\alpha=-6$; the simulations use two finite boxes and finite observation windows. Their original analysis already showed that sweeping and geometric-mean effective-time fits were difficult to distinguish. Our new comparison uses *the same archived realizations* for both the measured and modelled terms, so it is not an independent experiment on those realizations. The new independent solver gives a similar cubic discrepancy, but its measured spectrum and flux are not yet grid-converged and some strong-activity low modes drift. The longer $L=8$ continuation even changes the sign of its mean flux across the selected range. It would be incorrect to treat its fitted slope, an Eulerian decorrelation time, or the output of a single realization as a universal transfer law.

The 2026 paper uses $\Gamma_2=9\times10^{-5}$ rather than $0.045^3=9.1125\times10^{-5}$; the former's $Re_{\rm act}$ criterion is an empirically calibrated crossover, not a derived wave mechanism. We document the convention and run a separate simulation at the 2026 defaults. The required remaining work is a longer, grid- and box-converged series spanning weak and strong activity, with independent phase-resolved or controlled-removal measurements of the interactions responsible for the mean flux. The time scales recorded here are Eulerian correlation times or flux-to-energy ratios, not a demonstrated interscale transfer time.

## Sources

- OpenRSI [PC-2519 problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-002519/) and [participant instructions](https://openrsi.foundation/openrsi-physics/join.txt).
- Mukherjee, Singh, James and Ray, *Intermittency, fluctuations and maximal chaos in an emergent universal state of active turbulence*, [arXiv:2207.12227](https://arxiv.org/abs/2207.12227); full version read in its [public text](https://www.academia.edu/180488025/Intermittency_fluctuations_and_maximal_chaos_in_an_emergent_universal_state_of_active_turbulence).
- Kumar et al., *A Reynolds-like Criterion for the Onset of Universal Active Turbulence*, [arXiv:2609.39999v1](https://arxiv.org/html/2609.39999v1).
- Qian, [PC-8619, issue #13963](https://github.com/OpenRSI-Foundation/physics-commons/issues/13963), [fixed materials](https://github.com/QingyunQian/OpenProblemHunter/tree/8a861dc5ab34526e793f43504a2730dc52937b64/problems/fluid-dynamics/PC-008619-active-flow-transfer).
- Chen, [PC-1653, issue #14849](https://github.com/OpenRSI-Foundation/physics-commons/issues/14849), [fixed materials](https://github.com/TianyuCodings/physics-commons-solutions/tree/b865b9581e979fcc7c53f3480725d55b39acd2bd/PC-001653).
