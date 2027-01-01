# Exploratory inversion and held-out test: preregistered plan

Recorded before implementing the new inversion, 2027-01-01 (Asia/Shanghai). This is an exploratory numerical experiment, not a determinate bridge function, an exact solution, or a quantum closure. Inputs under `baseline/` and `simulation/` are read-only. Outputs go under `inversion/`.

## Definitions and assumptions

Use `a=1`, `n=1/π`, the exact Coulomb split `u_s=Γ erfc(r)/r`, `u_l=Γ erf(r)/r`, `u_l_hat=2πΓ erfc(k/2)/k`, `c_s=c+u_l` and `S=1/(1-n(c_s_hat-u_l_hat))`. The sampled finite-box data are provisionally modelled with isotropic infinite-plane S and g. This is an assumption: periodic boundaries, long-wavelength sampling and anisotropy can bias the fit. MC g and S are measurements of the same trajectories and must not be called independent observations.

1. Validate transform/OZ inversion using a *synthetic* HNC S(k) and g(r), obtained from the already-tested B=0 output on the identical Bessel grid. Calculate `c_s_hat=(1-1/S)/n+u_l_hat` and inverse Hankel transform. On the positive-g region `1≤r≤5.5` and `g≥0.1`, verify `B=ln(g)-(g-1)+c_s+u_s` is approximately zero. Do not take a log of a zero bin or use a log floor. Output the synthetic inversion residuals, not just an HNC forward closure identity.
2. For MC Γ=10, model `c_s(r)=c_s,HNC(r)+sum_j a_j φ_j(r)`, with 12 Gaussians centred uniformly on 0.25…5.75, common width 0.55. Apply a smooth radial taper to force the correction to vanish outside r≈6.5. A joint regularized least-squares objective compares forward OZ g and isotropized discrete S with the paired-block MC sample means. Scale g and S residuals by their block standard errors with floors 0.02 and 0.04, respectively, and normalize the two data sets separately by the square root of their lengths; include an L2 penalty on coefficients and their second differences. Use diagonal weights only; they are an algorithmic choice, not a likelihood, because bins and both observables are strongly correlated. The primary fixed penalty is λ=0.1; additionally report sensitivity to λ=0.01 and 1, without choosing λ from held-out Γ=5 or 36 outcomes. Save fit region, masks, coefficients, residuals, regularization and positivity status.
3. Extract a model-dependent B from the fitted OZ-consistent g and c_s only where `1≤r≤5.5` and `g≥0.1`. Form an operational bridge curve for later closure by tapering that B to zero between r=1.0–1.3 and 4.5–5.5, and setting it to zero outside. No inference of B inside the correlation hole is claimed. The effect of this imposed core and tail extension is not included in the statistical uncertainty.
4. Without refitting, use the preregistered ansatz `B_Γ(r)=(Γ/10)B_10(r)` at Γ=5, and separately at Γ=36 as an out-of-sample extrapolation. Solve the bridge-corrected classical HNC/OZ equation; compare against B=0 HNC on the identical measured radial bins and wave vectors. Report errors for common preselected regions `0.8≤r≤5.5`, `0.5≤k≤7`, and relative changes; never use these holdouts to select regularization. Average MC symmetry-equivalent vectors at common |k| for fitting and scoring, while explicitly noting that rectangular-cell anisotropy remains.
5. Assess stability by repeating the Γ=10 fit with each time block omitted and propagating those 10 fitted bridges into held-out predictions. They are paired within each trajectory, not independent g and S datasets; block-jackknife variation is only descriptive and can underestimate serial correlation and systematic finite-box, isotropy, regularization, basis and low-k errors. If any fit or closure fails, retain the error and report it rather than inventing an estimate.

Planned command from the `PC-6299` directory after implementation:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PYTHON=${PYTHON:-python3}
"$PYTHON" inversion/run.py --out inversion/results > inversion/run.log 2>&1
```

Baseline input `baseline/results/N768_R30/G10.npz`; training data `simulation/baseline_g10_n64_s62991001_{g,sk}.csv`; held out `simulation/baseline_g5_n64_s62990501_{g,sk}.csv`, `simulation/baseline_g36_n100_s62993601_{g,sk}.csv`. The latter has one N=100 chain; additional seeds and sizes can diagnose but not retroactively validate a one-chain result.

## Preregistered second attempt after an explicit failure

The initial attempt (preserved under `attempt1/`) produced Γ=10 fitted `g(r)<0` in the unsampled/near-empty core, with a minimum about -0.192, so the fitted OZ curve is not physically admissible; the direct Γ=36 bridge solve also overflowed. Thus its derived model-dependent B cannot be treated as a physical bridge, even where the logged g is positive. Before rerunning, modify the fit to include **all measured g bins**, including zero-count bins as ordinary linear g data (never as log g), and add a soft inequality penalty `min(g(r),0)/0.00005`, normalized by the square root of the number of radial-grid points through r=6.5. Check and report the remaining minimum g explicitly, rather than asserting strict positivity. For Γ=36, if the direct nonlinear iteration fails, use continuation in the preselected bridge amplitude in increments of 0.1 from zero to full amplitude; this changes only the numerical route, not the fit, scaling ansatz, or held-out target. Record direct and continuation failures if they persist. These choices were made after examining the first training fit and the failure, so the overall exercise remains exploratory; the holdout scores do not validate an exact bridge.

## Additional independent-chain and size diagnostics

After the main experiment, additional simulation files became available. Before examining their scores, hold the Γ=10 fitted coefficients and Γ/10 bridge-scaling rule fixed and score them against Γ=10, N=64 seed 62991002 and Γ=10, N=100 seed 62991003 (same coupling as training but independent chains), as well as Γ=36, N=100 seed 62993602 and Γ=36, N=64 seed 62993603. These are supplemental chain/size checks rather than new cross-Γ fits. The numerical plan may not be used to select a model from these diagnostics, and all results must be reported, including degradation. Also report the nominal combined-sample training score separately; shared g/S trajectory data are not statistically independent.

```sh
"$PYTHON" inversion/extra_checks.py --out inversion/results > inversion/extra_checks.log 2>&1
```


## 2027-01-02 constrained rerun and direct block audit

The soft positivity scale was tightened from 0.002 to 0.00005 and the least-squares iteration cap was raised from 200 to 5000. This choice was made to make the fitted pair distribution numerically admissible to displayed precision while retaining the original data regions and regularizers. The primary λ=0.1 fit reached min(g)=-1.493e-6, with Γ=5 bridge/HNC RMSE ratios 0.8795 (g) and 0.9336 (S), and Γ=36 ratios 0.3471 and 0.3165.

`direct_block_inversion.py` is an independent sensitivity audit. It uses the same paired Γ=10 blocks but does not fit g and S jointly. It excludes 0<k<2, fits each block's long-range-subtracted direct-correlation correction on 2≤k≤6.5 with a 14-Gaussian ridge model, then computes B only where 1.2≤r≤4.5 and g>0.1. The block-mean curve has RMSE 0.2017 against the operational bridge on 1.5≤r≤4.0. This disagreement is retained as evidence that the bridge amplitude is model-dependent under finite-box noise.
