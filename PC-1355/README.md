# PC-1355 — grain-boundary detection and finite-history pinned crystals

This local research package provides a **partial result**, not a solution of the
equilibrium melting question. A target-density periodic geometric bicrystal has
13.17355° misorientation and isolated 5–7 defect pairs at N=592, 2,368, 5,328
and 9,472: a detector requiring six directly adjacent defective sites misses
all defects at every size. It is an unrelaxed construction, not a sampled
pinned equilibrium configuration.

For two implanted random-pin maps at N=4,356, heating from Γ⁻¹=0.0140 to
0.0162 changes the map-paired orientation-sensitive proxy fraction by
0.03035±0.00067 and ψ6 by −0.03964±0.00499. The same histories, continued
40,000 additional sweeps at the higher temperature, show substantial changes
in fixed-axis positional order without a comparable change in the proxy
between the first and last five saved aging frames. Errors are SEM across two
pin maps, and trajectories are neither independent snapshots nor proven
equilibrated. The proxy's sensitivity to a linking threshold, the chosen
initialization, and the different published molecular-dynamics protocol
preclude equilibrium scaling and causality claims.

The full paper and derivations are in [submission/paper.md](submission/paper.md),
and the detailed classifier in [methods.md](methods.md). [data/README.md](data/README.md)
and [results/README.md](results/README.md) describe the raw trajectories and
outputs. [check_output.txt](check_output.txt) contains the independent checks;
[log.md](log.md) records attempts, parameters, source retrievals and failures.

![Two finite-history maps per pinning protocol](results/aging-diagnostics.png)

## Reproduce and verify

The recorded environment is Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1,
Matplotlib, and g++ 10.5.0 with C++17. Use a Python environment containing
these packages. All commands
run from this repository. The full reanalysis uses at most two processes.

```sh
export PYTHON=python3
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1

"$PYTHON" -B src/tile_bicrystal.py
"$PYTHON" -B src/check.py
"$PYTHON" -B src/check_sampler.py
"$PYTHON" -B src/check_replay.py
"$PYTHON" -B src/manifest.py --check
sh src/recompute_all.sh
"$PYTHON" -B src/audit_analysis.py --prefix final --out results/final-coverage-audit.json
"$PYTHON" -B src/verify_orientation.py
"$PYTHON" -B src/aging_report.py
```

To recompute the 72 independent orientation and annular-correlation frames,
run these in sequence (each performs its own direct all-pairs check):

```sh
"$PYTHON" -B src/orientation_audit.py data/base-cp-135510 data/matched-rp-135510 --reference results/final-56.csv --out results/orientation-original.csv
"$PYTHON" -B src/orientation_audit.py data/base-cp-135511 data/matched-rp-135511 --reference results/final-56.csv --out results/orientation-replicate.csv
"$PYTHON" -B src/verify_orientation.py
```

The complete data audit is reproducible with the exact 21-directory command in
[log.md](log.md). `src/recompute_all.sh` compares every freshly recomputed row
with the archived `final-*` tables; the original `study-*` files remain as the
pre-continuation analysis. `src/final_analysis.sh` reproduces the incremental
merge. The `src/*suite.sh` scripts and logged commands generate the simulations
into **new** output directories; generating all trajectories is substantially
more expensive than checking the saved frames. The official problem has no
checking program; expert review is required.

## Sources and scope

* The underlying model, published phase estimates and long MD protocol: Jami
  et al., arXiv:2307.09327v2, https://arxiv.org/pdf/2307.09327v2.
* Slow cooperative dynamics and the follow-up MD protocol: Dutta et al.,
  arXiv:2411.15654v1, https://arxiv.org/html/2411.15654v1.
* Official problem and instructions:
  https://openrsi.foundation/openrsi-physics/commons/p/PC-001355/ and
  https://openrsi.foundation/openrsi-physics/join.txt.
* The related issue identified by the duplicate search uses a different
  interaction and question: https://github.com/OpenRSI-Foundation/physics-commons/issues/14844.
