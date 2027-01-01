# Planar Coulomb Ewald, Metropolis sampling, and checks

This implements a classical one-component plasma with particles confined to a
plane, pair potential `q²/r` from the three-dimensional Coulomb field, and a
neutralizing sheet in that same plane. The simulation is periodic in exactly
the two in-plane directions. These calculations reproduce and check published
classical results; they do not determine a transferable bridge function.

Set `a=(πn)^(-1/2)=1`, `q²=1`, `n=1/π`, and `Γ=q²/(a kBT)`. For a rectangular
cell with area `A`, real lattice vectors `R`, reciprocal vectors `K`, and an
arbitrary positive splitting parameter `α`, the background-subtracted periodic
pair potential is

```
v(r) = sum_R erfc(α|r+R|)/|r+R|
     + (2π/A) sum_{K≠0} erfc(K/(2α)) cos(K·r)/K
     - 2√π/(A α).
```

`v_self=lim_{r→0}(v(r)-1/r)` includes both the image sums and the subtraction
`-2α/√π`. The energy is `sum_{i<j}v(r_i-r_j)+(N/2)v_self`; equivalently,
the code evaluates the short pair sum, the reciprocal density-amplitude sum,
particle self term, and the full particle/background constant. This is not a
two-dimensional logarithmic Coulomb potential, a 3D-periodic supercell, or a
minimum-image truncation. References actually opened through the web reader:

- R. C. Gann, S. Chakravarty and G. V. Chester, 1978,
  [NASA report](https://ntrs.nasa.gov/api/citations/19780021968/downloads/19780021968.pdf?attachment=true),
  published *Phys. Rev. B* **20**, 326 (1979), doi:10.1103/PhysRevB.20.326.
  This reports the same model and supplies the numerical baselines. The tables
  in this directory were transcribed from web-readable OCR of a scanned PDF;
  screenshot access failed and individual entries require visual verification.
- [arXiv:cond-mat/0701219](https://arxiv.org/pdf/cond-mat/0701219), Eqs. (25)
  and (26); compare a square cell at `α=1/(2t)` and the self term.
- B. Wood et al., [finite-size Coulomb paper](https://casinoqmc.net/downloads/2d_coulomb.pdf),
  Appendix A, for 2D-periodic geometry and rectangular cells.

## Inputs, outputs, and conventions

```
g++ -O3 -std=c++17 -Wall -Wextra -Wpedantic -o simulation/mc simulation/mc.cpp
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B simulation/verify_ewald.py
simulation/mc 36 10 10 62993602 3000 10000 50 1000 simulation/example
python -B simulation/check_snapshot.py simulation/example
python -B simulation/analyze.py --gamma 36 --n 100 --g36-reference simulation/example
```

The nine positional MC inputs are `Gamma Nx Ny seed burn_sweeps production_sweeps
sample_stride block_sweeps prefix`. `Ny` must be even. The rectangular box
contains `Nx×Ny` particles, with a commensurate triangular-lattice initial
configuration. A sweep proposes one displacement per particle, with symmetric
uniform Cartesian components. During burn-in only, the displacement width adapts
every 100 sweeps toward 50% acceptance; it is frozen for production. All
observables and all output blocks come from the same sampled configurations.

- `_energy.csv`: block energy per particle; also `(N/(N−1)) Γ(E/N−E_crystal/N)`,
  following the finite-size thermal convention in the reference, with
  `E_crystal/N=-1.106102586715`. Acceptance, proposal width and the difference
  between incremental energy and a direct C++ recomputation are included.
- `_g.csv`: bin edges, block/sample identifiers, and pair histogram with
  `g=2*pair_count/(samples*N*n*annular_area)`, for `r<R=floor(min(Lx,Ly)/(2dr))*dr`.
  We use the physical `n=N/A`: an ideal fixed-N gas tends to `(N−1)/N`, not
  exactly one. Thus no hidden `N/(N−1)` factor is applied to g.
- `_sk.csv`: block averages of `|sum_j exp(i k·r_j)|²/N` at every nonzero cell
  reciprocal vector of `|k|≤7` in one half-plane; the opposite vector has the
  same value. Rectangular-cell inequivalent vectors remain separate.
- `_joint.csv`: for four representative vectors, S from density amplitudes and
  independently from `1+(2/N)sum_{i<j}cos(k·r_ij)`, plus
  `(2/N)sum_{i<j,r<R}J0(kr_ij)`. These use the same configurations as g and S.
  The J0 pair sum can be checked against the annular g histogram; it includes
  only a disk and is **not** a full vector structure factor. In particular,
  finite-cell anisotropy and all separations outside R are missing from a naive
  radial Hankel transform. The measured g-to-S discrepancy is in the log.
- `_config.csv` and `_meta.csv` store the final particle coordinates, total
  energy, box, seed and full run settings for independently recomputing the
  total energy with `check_snapshot.py`. Early smoke and initial baseline runs
  predate this instrumentation and do not contain these two files.

`analyze.py` reports first/second production halves, block and doubled-block
standard errors, and between-seed standard error where possible; two seeds are
not enough to validate a Gaussian uncertainty estimate. The reference table
file is used only at Γ=36,N=100. The `S(k)` comparison averages simulation
vectors with `|k−k_ref|≤0.04`; since the original shell definition was not
fully recovered, this is an approximate comparison. The Ewald cutoff uses
`α=4/min(Lx,Ly)`, a real radius `4.5/α` and reciprocal radius `9α`; differences
of several 10⁻⁹ in total energy from the independently tighter Python sum
are observed. `verify_ewald.py` tests three α values, translation/inversion,
analytic forces against central differences, small-r singularity, scaling,
and the triangular lattice baseline.

`inversion_diagnostic.py` evaluates the ill-conditioning of
`c_sr(k)=π(1−1/S(k))+2πΓ/k` and its leave-one-block-out jackknife error. Its
optional `--hnc` reference is an NPZ with `k` and `sk`; it is not needed for
the MC runs. The code supplies a sensitivity diagnostic, not a de-noised bridge
or a controlled extrapolation to `k=0`, `r=∞`, or `N=∞`. In particular, no
logarithm is applied to histogram bins with `g=0`.

See `log.md` for chronological commands, exact seeds, published baseline
checks, uncertainty and limitations. Runtime is one CPU per MC process; the
compiled program uses only the C++ standard library. The Python verification
and analysis require NumPy and SciPy.

`PYTHON=python3 sh simulation/run_checks.sh` performs a clean rebuild and a
short independent replay. Its recorded run is `simulation/check_output.txt`;
the short replay is an algorithm test, not a thermalized production result.

## Frozen-bridge N=100 extension

The existing N=64 blind runs are retained. An independent size extension uses
N=100 with seeds `62992101` at Gamma=20 and `62996101` at Gamma=60, preserving
the prior burn-in, production, stride and block settings. The frozen bridge is
scored without refitting by running

```
PYTHON=python3
PYTHONPATH=inversion "$PYTHON" -B inversion/predict_frozen_n100.py \
  --out inversion/results/frozen_n100/report.json
PYTHONPATH=inversion "$PYTHON" -B inversion/check_transfer.py \
  inversion/results/frozen_n100 --predictions report.json
```

The N=100 chains and analysis logs are retained under `simulation/` with the
`blind_g20_n100_s62992101` and `blind_g60_n100_s62996101` prefixes. This is a
cross-size finite-data test. It does not estimate an infinite-system error or
alter the original `replay.sh` workflow.
