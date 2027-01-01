# Exploratory OZ inversion — constrained bridge diagnostic

This directory records a constrained, reproducible test of a classical 2D 1/r bridge ansatz. It remains a partial result and does not determine a unique thermodynamic-limit bridge function. The Γ=10 fit now includes all measured radial bins and a strong soft positivity penalty. Its minimum fitted g on r≤6.5 is -1.49×10^-6 for the primary λ=0.1 fit, while the finite-box data-derived block audit below gives a direct estimate with substantially larger uncertainty.

`PLAN.md` records the equations and preregistered regions. `run.log`, `extra_checks.log`, `direct_block_inversion.log`, `results/`, and `attempt1/` retain commands, parameters, failures, and outputs. Inputs in `baseline/` and `simulation/` were not modified.

## Numerical observations

- Synthetic B=0 HNC on the same Bessel grid, inverted using S and the Coulomb long-range split, yields maximum |δc_s| 2.58e-14 and maximum |B| 2.66e-15 on 1≤r≤5.5, g≥0.1. This checks the discrete transform and conventions on noiseless in-model data.
- The initial Γ=10 joint fit had minimum g about -0.192. The revised constrained fit reduces this to -1.49e-6 at λ=0.1, with the λ=0.01 and λ=1 fits at -3.11e-7 and -2.64e-6. The positivity is still soft, so these values are reported rather than rounded to zero.
- With λ=0.1, the recorded Γ=5 chain has g RMSE 0.02853 for HNC and 0.02509 for the operational bridge, and S RMSE 0.04393 and 0.04101. At Γ=36,N=100 the corresponding values are 0.12345 versus 0.04286 and 0.16229 versus 0.05136. The second Γ=36 seed gives 0.04677 and 0.06297, while Γ=36,N=64 gives 0.04872 and 0.06810. These are finite-box prediction errors against block means, not confidence intervals.
- The bridge transfer improves the paired mean squared error on the primary Γ=36 chain by -0.01340 for g and -0.02370 for S, with descriptive block SEMs 0.00029 and 0.00101. It also improves Γ=5 by -0.000184 and -0.000248. Independent seeds and sizes are retained in `results/extra_checks.csv`.
- A separate blockwise OZ inversion (`direct_block_inversion.py`) removes k<2, where small S makes c_s ill-conditioned, fits each block's c_s correction over 2≤k≤6.5, and forms B only for 1.2≤r≤4.5 and g>0.1. At r≈1.51, 1.98, 2.49, 3.00, 3.50, 4.01 the block means are 0.015±0.066, 0.199±0.021, 0.066±0.036, -0.024±0.024, 0.004±0.021, -0.009±0.009. The block-mean curve differs from the regularized operational bridge by RMSE 0.202 over 1.5≤r≤4.0, so the transfer success does not establish that the bridge amplitude is uniquely identified by the MC data.
- At Γ=36 the direct nonlinear bridge solve overflows. Ten equal bridge-amplitude continuation steps converge to residual below 1e-9. The route and failure are retained in `run.log`.

Scores use g bins 0.8≤r≤5.5 and S shells 0.5≤k≤7. S is averaged over equal-|k| vectors in the periodic rectangular cell. MC g and S are paired observables from the same configurations and are not independent samples.

## Main limitations

- Ten blocks per seed do not establish an effective sample size. Diagonal SEM weights, floors 0.02 and 0.04, equal normalized g/S contributions, the Gaussian basis, ridge penalties, the positivity penalty, Coulomb split, low-k exclusion in the direct audit, and isotropic infinite-plane OZ are modelling choices rather than a likelihood or posterior.
- The finite anisotropic cell supplies neither a continuous isotropic S nor unsampled low-k information. Since δc_s scales as δS/[nS(S+δS)], small-S errors can dominate a bridge inversion. The direct audit is therefore a sensitivity diagnostic, not an uncertainty bound.
- Values at r<1.2 and r>4.5 in the direct audit, and r<1 and r>5.5 in the operational bridge, are not inferred from MC. The operational bridge uses a smooth taper to zero there. No general Γ-scaling theorem, quantum closure, or thermodynamic-limit bridge is claimed.

## Reproduce

Requires Python 3, NumPy and SciPy. Run from `PC-6299` with one numerical thread.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PYTHON=${PYTHON:-python3}
"$PYTHON" inversion/run.py --out inversion/results > inversion/run.log 2>&1
"$PYTHON" inversion/extra_checks.py --out inversion/results > inversion/extra_checks.log 2>&1
"$PYTHON" inversion/direct_block_inversion.py --out inversion/results/direct_block_inversion > inversion/direct_block_inversion.log
```

The first-attempt program is `inversion/attempt1_run.py`; its preserved output is in `inversion/attempt1/`.

## Frozen-model tests with midpoint scoring

`positive_fit.py` imposes g(r)≥1e-8 on every fit-grid point with r≤6.5. Its coefficients were committed before any new simulation. `blind_predict.py` then applies only those frozen coefficients and the preregistered B_G=(G/10)B_10 rule to unseen Ewald-MC datasets.

- Γ=20, N=64, seed 62992001, 10 blocks. HNC→bridge RMSE is 0.0752233→0.0323781 for g and 0.1004179→0.0542260 for S.
- Γ=60, N=64, seed 62996001, 6 blocks from a shortened 3000-production-sweep run. HNC→bridge RMSE is 0.1796995→0.0780271 for g and 0.2478908→0.1442916 for S.

Both direct bridge closures overflowed and required the fixed ten-stage amplitude continuation. These blind improvements are stronger evidence for transfer than the earlier post-inspection holdouts, but they remain finite-chain tests of a model-dependent closure. The Γ=60 run is shorter than the other production runs and its uncertainty is correspondingly larger.

The [annular comparison and reweighting result](../submission/transfer.md) uses the original four-node radial integration rule, and checks the result again by exact spline integration. The standalone positive fit now takes an explicit output folder to protect the frozen coefficients.
