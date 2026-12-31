# Linear stability of the jointly designed steady profiles

The exact family in stationary.md prescribes the force together with the profile. This stability continuation was checked under GPT-6.1 Terra ultra, while the earlier exact-family work remains recorded under GPT-6.3 Astra persistent. For this audit the force is held fixed after the profile is constructed. A perturbation therefore evolves under the linearization of the Navier–Stokes drift plus the prescribed drag and viscosity. The calculation is separate from the white-noise trajectories and does not claim stability of a randomly forced attractor.

For a base Fourier field w* the linearized nonlinear coefficient on a perturbation mode q is assembled exactly as

$$
\delta N_{p+q}=(p_yq_x-p_xq_y)\left(|p|^{-2}-|q|^{-2}\right)w^*_p\,\delta w_q .
$$

The matrix is projected to the disk |k| <= Lambda. The stationary version adds the diagonal damping -nu|k|^2-(1-nu)1_{|k|=1}. The travelling version adds c dot grad in the co-moving frame, which is skew-Hermitian in the Fourier L2 inner product. Its base profile uses the positive-frequency coefficient a(1-i)/2 at (n+1,n), followed by the complex-conjugate coefficient at the negative frequency. The stationary base uses a/2 at both conjugate partners. src/stability.py builds this sparse matrix. src/stability_abscissa.py computes the largest eigenvalue of its Hermitian part

$$
\omega(A)=\lambda_{\max}\frac{A+A^*}{2},
$$

which is the instantaneous maximum growth rate of the perturbation L2 norm. A positive value proves that the fixed-force linearized flow is not contractive in that norm. It does not by itself prove a positive spectral eigenvalue.

At n=16 the occupied base profile reaches radius 106.44, so Lambda=112 includes every base mode. The full projected matrix has dimension 39,380 and 486,472 nonzero entries. Its numerical abscissa is

| motion | largest Hermitian-part eigenvalue | residual |
| --- | ---: | ---: |
| stationary | 2283.237723467673 | 2.12e-12 |
| travelling, c=(1,sqrt(2)) | 2291.882022588652 | 1.64e-12 |

The skew-Hermitian c dot grad term does not itself contribute to the Hermitian part. The corrected complex travelling profile changes the carrier contribution, giving the value above. The large positive values reflect high-amplitude carrier interactions in the manufactured profile. It gives a direct transient-growth mechanism for the jointly designed exact solution with the force frozen.

Repeating the Hermitian-part calculation at n=32 with Lambda=224 gives dimension 157,584, 1,947,716 nonzeros and numerical abscissa 9175.446885130588 for the stationary profile and 9206.931003214170 for the corrected travelling profile. The stationary ratio between n=32 and n=16 is 4.019, and the travelling ratio is 4.017, consistent with O(n^2) growth over these two cases. The travelling residual is 4.38e-12 for the requested two-vector solve, while the stationary residual is 1.14e-11.

A reduced spectral calculation on the compressed perturbation disks provides an additional check. For n=16, the leading eigenvalues of the Lambda=32 compression have real parts 11.7011 for the stationary profile and 6.62505 for the corrected travelling profile. At Lambda=48 they are 19.5799 and 14.4502. These numbers are eigenvalues of the compressed operators and are included as diagnostics. They are not used to infer a continuum instability because the full Lambda=112 Arnoldi solve did not finish under the shared-load limit.

The first full Arnoldi attempt used the old real-coefficient moving control at n=16, Lambda=112, eight requested eigenvalues and a 900-second CPU limit. That attempt was interrupted without an eigenvalue output. The smaller-disk old results are preserved with `legacy_real_moving` in their filenames. The corrected full Arnoldi calculation was not rerun. The failed attempt is retained in the log. The Hermitian-part calculation gives the reproducible stability statement above. The files `stability_force_check_pre_fix.json` and `stability_force_check.json` are byte-identical, so their filenames alone do not establish a before-and-after comparison.

These results sharpen the scope of the exact stationary construction. It is an algebraically closed solution family with independently controlled quartic transfers, while its fixed-force perturbation dynamics can amplify perturbation energy. The construction therefore supplies a transfer counterexample and a stability diagnostic, not a model of a stable turbulent stationary state.

An explicit four-mode perturbation proves positive instantaneous growth for every $n\ge16$ and all phases, including the unprojected equation. Its exact growth rate grows asymptotically as $6n^2$, and a matrix norm argument supplies a matching order upper bound. See [the proof and independent rational check](stability_witness.md).

Reproduce with the Swift environment and one worker.

~~~sh
PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability.py --n 16 --Lambda 32 --nev 6 --output results/stability_n16_L32.json
PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability.py --n 16 --Lambda 48 --nev 4 --output results/stability_n16_L48.json
PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability_abscissa.py --n 16 --Lambda 112 --nev 4 --output results/stability_abscissa_n16.json
PYTHONPATH=src prlimit --as=805306368 nice -n 15 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=.private/tmp XDG_CACHE_HOME=.cache ~/.conda/envs/swift/bin/python -B src/stability_abscissa.py --n 32 --Lambda 224 --nev 2 --output results/stability_abscissa_n32.json
PYTHONPATH=src ~/.conda/envs/swift/bin/python -B src/stability_force_check.py --n 16 32 --output results/stability_force_check.json
~~~
