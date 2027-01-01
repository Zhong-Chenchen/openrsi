# PC-1355 — grain-boundary detection and finite-history pinned crystals

This local research package provides a **partial result**, not a solution of the
equilibrium melting question. A target-density periodic geometric bicrystal has
13.17355° misorientation and isolated 5–7 defect pairs at N=592, 2,368, 5,328
and 9,472: a detector requiring six directly adjacent defective sites misses
all defects at every size. It is an unrelaxed construction, not a sampled
pinned equilibrium configuration.

The six-site failure persists after zero-temperature energy relaxation of
five periodic bicrystals at the target density. Each has eight isolated 5–7
pairs within 1.044 lattice spacings of the prescribed interfaces. A 5.6a
orientation rule selects all 16 sites in every relaxed control. All coordinates
were free, with fixed cell and no pins.

On the saved implanted random-pin (RP) histories, fixed-centre randomizations
produce comparable linking scores. With normals randomized and all jumps
permuted, the observed mean lies below the random mean at each of three
sizes. In 77 of 500 draws the large-minus-small contrast is at least the
observed one. We withdraw the physical interpretation of the linking scores
and their size trend as grain-boundary measurements. The equilibrium scaling
and causal melting mechanism remain open.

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
"$PYTHON" -B src/review_relax.py
"$PYTHON" -B src/review_nulls.py
"$PYTHON" -B src/review_sizes.py
"$PYTHON" -B src/verify_review.py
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

The [review controls](submission/paper.md#4-defect-linking-statistic-and-its-validation) use the archived simulation frames. The additional random draws, relaxed coordinates, summary tables and independent verification are described in [the results guide](results/README.md).
