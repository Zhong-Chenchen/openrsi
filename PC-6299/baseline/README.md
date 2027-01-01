# Classical 2D 1/r OCP: HNC baseline

This directory reproduces published **classical HNC**, and compares it with the published classical Monte Carlo (MC) calculation. It does not determine a physical bridge function, fit one, implement a quantum dielectric closure, or claim a solution of PC-6299. The direct external table access available here was indexed OCR of a scanned report, not a visually checked scan; values below are provisional OCR transcriptions.

## Source and model

R. C. Gann, S. Chakravarty, G. V. Chester, *Monte Carlo Simulation of the Classical Two-Dimensional One Component Plasma*, NASA-CR-157467 (1978; as listed in NASA-indexed record metadata), [NASA record](https://ntrs.nasa.gov/citations/19780021968), [report PDF](https://ntrs.nasa.gov/api/citations/19780021968/downloads/19780021968.pdf?attachment=true); published *Physical Review B* **20**, 326 (1979), [doi:10.1103/PhysRevB.20.326](https://doi.org/10.1103/PhysRevB.20.326). The authors explicitly study plane-confined point charges with a 1/r potential and a uniform neutralizing background. Their Tables VI and VII separately tabulate Γ=90 HNC and MC. The description identifies N=100 for the Γ=90 MC g(r). The corresponding thermodynamic and infinite-system limits, resolution of quoted coordinates, and finite-size effects must not be conflated. The NASA search-index result also identifies this report as NASA-CR-157467 (not NASA-CR-157457); the NASA landing page itself subsequently returned a tool error. Accessed 2027-01-01 through a web tool. A direct PDF download failed (sandbox DNS failure, escalated retry timed out). The web tool returned searchable OCR, but image screenshots also failed. Several rows are corrupted; visually verify the scan before treating individual OCR values as definitive.

In particular, Table VI OCR reads the HNC row `r=1.70, g=2.20`. Our well-converged HNC value is 2.02406; many other nearby HNC rows agree within coordinate/value rounding. Do not silently correct the OCR or assert which is right; that row is included but flagged in `comparison.json` and excluded from the other-row max discrepancy. For all other HNC g rows selected in the script, maximum difference is 0.02270. For the 42 selected HNC S(k) rows the largest difference is 0.01193 and RMSE is 0.00466; entries and coordinates are rounded to two decimals, and those differences are not formal confidence intervals. The 1978 report may have numerical errors and finite discretization too.

## What was calculated

Lengths are measured in `a=(πn)^(-1/2)` so `n=1/π`; wave numbers are in `1/a`, and `βv=Γ/r`. Isotropic transforms obey

```
f_hat(k) = 2π ∫₀∞ r f(r) J₀(kr) dr,
f(r)     = (1/2π) ∫₀∞ k f_hat(k) J₀(kr) dk,
S(k) = 1/[1 - n c_hat(k)].
```

For numerical stability we split `βv = u_s + u_l`, where `u_s = Γ erfc(αr)/r`, `u_l = Γ erf(αr)/r`, and `u_l_hat = 2πΓ erfc(k/(2α))/k`. Defining `c_s=c+u_l`, `γ_s=h-c_s`, the B=0 closure becomes `c_s=exp(-u_s+γ_s)-1-γ_s`. An Anderson-accelerated fixed point iterates this closure and OZ using a Bessel-zero quadrature. The uniform background removes the infinite k=0 Coulomb term; its small-k limit gives `S(k)~k/(2Γ)`. No logarithmic 2D Poisson potential is used.

With N=2048 Bessel points, R=40a, α=1 and residual tolerance 1e-9, the converged quantities are:

| Γ | max fixed-point residual | βU_ex/N | min sampled S(k) |
|---:|---:|---:|---:|
| 1 | 6.16e-11 | -0.78079520 | 0.02976 |
| 10 | 3.76e-10 | -10.21041638 | 0.003082 |
| 36 | 1.47e-10 | -38.46591872 | 0.0008605 |
| 90 | 6.18e-10 | -97.68351787 | 0.0003448 |

`βU_ex/N = Γ∫[g(r)-1]dr` in these units, with the neutralizing background included. The values are finite-R numerical integrals, not certified infinite-domain energies. At Γ=90, smooth interpolation gives HNC peak `g≈2.05967` at `r/a≈1.74779`, and `S≈2.26985` at `ka≈3.70356`. Exploratory MC values transcribed from the OCR are retained in `results/comparison.json`, but individual entries have not been checked visually and should not be used as high-confidence MC benchmarks or as support for quantitative accuracy claims. The historical MC results also have finite-size and sampling uncertainties. This calculation does not provide evidence of an improved closure.

## Numerical checks and limitations

* A Gaussian on the N=768, R=30 Bessel grid matches the analytic two-dimensional transform within 1.34e-15 absolute; its finite-grid forward/inverse round trip differs by 7.11e-15.
* Refining from N=1024 to 2048 at R=40 changes Γ=90 g on 0.5≤r≤8 by at most 2.49e-5 and S on 0.5≤k≤8 by 2.11e-10 (different α=0.7 and 1 were also used). The g difference is dominated by interpolation on the coarser grid. Changing R from 40 to 60 with grid spacing roughly constant and α=1 to 1.4 changes the sampled/interpolated Γ=90 g by ≤2.51e-5 and S by ≤7.58e-5. See all states and exact comparisons in `results/comparison.json`. The separation of cutoff, discretization, and splitting sensitivity is therefore suggestive, not a formal independent bound.
* As a second quadrature, `compare.py` interpolates the converged short-range c onto a logarithmic grid and transforms it with SciPy FFTLog. Over 0.2≤k≤12 at the Bessel-grid nodes, maximum Γ=90 difference in S is 1.44e-7; across the four states it is ≤1.44e-7. This independently checks the **forward transform**, not the nonlinear solution, since it starts from the same c(r). The low-r continuation is an even quadratic in r² fit to the first 12 Bessel nodes, and c_s is set to zero above the Bessel-grid end. FFTLog transforms the Gaussian over the same k window with max absolute error 1.2e-8 at the selected log grid.
* A full FFTLog HNC re-solve with naive endpoint handling failed: at Γ=1 the residual stalled at 0.0594 for (N,r_min,r_max)=(4096,1e-5,500), and 0.00483 for (2048,0.001,100), each after 3500 iterations. Logs and unsuccessful result arrays are retained. This is **not** an independent FFTLog re-solve; do not cite it as one. Endpoint artifacts in inverse transforms remain an open numerical task.
* For the R=40 grid, k_min=0.0601206 and Γ=90 `S(k_min)/(k_min/180)=1.0323`; this is compatible with approaching the exact small-k slope as R increases, but is not itself the k→0 limit. Exact behavior is imposed analytically through the 1/k singularity of `c_hat`, not verified by measuring an inaccessible k=0 node.
* The HNC model has B=0 by construction. Its small iteration residual does not imply accuracy relative to exact fluid physics. No bridge inversion was performed; inversion of noisy S is sensitive to small S because `c_hat=(S-1)/(nS)`.

## Reproducibility

Tested 2027-01-01 in an existing conda environment: Python 3.11.13, NumPy 2.2.6, SciPy 1.16.1. The system Python used during the run lacked NumPy. Use an environment with NumPy and SciPy installed. All runs set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. Logs preserve solver status, iteration counts, timing, parameters, and failure traces. Commands from the `PC-6299` directory:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
PYTHON=${PYTHON:-python3}
"$PYTHON" baseline/hnc.py --N 768 --R 30 --states 1 10 36 90 --tol 1e-9 --out baseline/results/N768_R30
"$PYTHON" baseline/hnc.py --N 1024 --R 40 --alpha 0.7 --states 1 10 36 90 --tol 1e-9 --out baseline/results/N1024_R40_a07
"$PYTHON" baseline/hnc.py --N 1536 --R 60 --alpha 1.4 --states 1 10 36 90 --tol 1e-9 --out baseline/results/N1536_R60_a14
"$PYTHON" baseline/hnc.py --N 1536 --R 30 --alpha 1 --states 1 10 36 90 --tol 1e-9 --out baseline/results/N1536_R30_a10
"$PYTHON" baseline/hnc.py --N 2048 --R 40 --alpha 1 --states 1 10 36 90 --tol 1e-9 --out baseline/results/N2048_R40_a10
"$PYTHON" baseline/compare.py > baseline/results/comparison.json
```

For failed FFTLog attempts, see `hnc_fftlog.py` and `results/fftlog*.log`. Record the trajectory, retain the session and rerun as needed. No publication, posting, or message to third parties was made.
