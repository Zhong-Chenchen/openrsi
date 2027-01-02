# PC-91689: a phase-restricted Gaussian stability bound

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

For finite-energy pure states whose normalized short-quadrature wavefunction has a quadratic phase and otherwise nonnegative amplitude, we prove

$$m\ge 2\frac{1-4\delta^2}{1+4\delta^2}[-\log(1-D)]\ge 2\frac{1-4\delta^2}{1+4\delta^2}D.$$

There is no oscillator-energy cutoff or Fock-space truncation. The constant is uniform on every interval $0<\delta\le d<1/2$, with a limit of 2 at zero. It vanishes as $\delta$ tends to $1/2$. The public submission #18478 claims a full proof that a positive global constant exists, without an explicit numerical value. The proof depends on Lian's weighted quadrature entropy inequality and on the public one-mode dual inequality for a separate beam-splitter remainder. Novelty against all literature has not been established.

[Proof and definitions](submission/proof.md) · [Data and verification](submission/data.md) · [Full output](check_output.txt) · [Research log](log.md) · [Submission summary](issue.md)

Run the following in a clean copy with Python, NumPy and SciPy. The scripts use deterministic calculations and no datasets or random seeds. The second script directly integrates the fractional Fourier kernel and checks the analytic Gaussian propagation used by the first.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B submission/verify.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B submission/independent.py
```

The calculations illustrate the estimates and do not certify the analytic proof. Physics Commons lists expert review and has no checking program for this problem.

The squeezed-vacuum second variation also has an explicit untruncated Fock spectrum with a uniform quadratic-form gap of 4 after removing the Gaussian tangent directions. The result controls the closed quadratic form and does not establish a uniform nonlinear remainder. See the last section of the proof and the separate [Fock baseline output](fock_output.txt). Reproduce the latter with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B submission/fock_spectrum.py` in the recorded Python 3 scientific environment.

The exact non-Gaussian second-variation minimum at each $t=\tanh(2r)$ is $4+6t-2|4t^3-3t|$, attained by the third Fock mode. A family approaching the zero-squeezing endpoint shows that any global constant is at most 4. This is an upper bound, not an explicit global lower bound. See the last section of the proof and [the independent numerical check](sharp_gap_output.txt). Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/sharp_gap.py` from this directory.

## Comparison at publication

This is an extension of the accepted answer [#18478](https://github.com/OpenRSI-Foundation/physics-commons/issues/18478). The least non-Gaussian mode has Fock degree 3 and the optimal global constant is at most 4.
