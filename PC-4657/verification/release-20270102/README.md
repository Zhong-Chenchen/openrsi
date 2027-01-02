# Independent release replay, 2027-01-02 UTC

A separate copy of the public package was checked on 2027-01-02 between 04:37
and 04:38 UTC. The copied Python source, harness and numerical reference data
matched the staged source files by SHA-256 before execution. The source hashes
were unchanged after the run. The replay copy preceded the final attribution and
trajectory-document edits, which did not change those checked files.

The environment was Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, Shapely 2.0.6,
SymPy 1.13.2 and mpmath 1.3.0. The published command logs substitute `python3`
for the historical interpreter path. The commands ran from the PC-4657 directory
in the replay copy with `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1`.

```sh
CHECK_MODE=logarea PYTHON=python3 bash check_harness.sh
PYTHONPATH=src python3 -B src/dimensions.py --out results/replay_dimensions.json
PYTHONPATH=src python3 -B src/verify_dimensions.py --reference results/replay_dimensions.json --out results/replay_dimensions_independent.json
PYTHONPATH=src python3 -B src/verify_marked_tv_derivatives.py --out results/replay_marked_tv_derivatives.json
```

All four commands exited successfully. The resulting numerical files agree with
their recorded references after excluding `generated_utc` and the expected
certificate input-path difference. The fixed-dimensional sampler used 32 blocks
of 4,096 draws for each of d=2,3,4,5. The largest reported deviation was about
2.124 standard errors. The outward-rounded TV lower-sum enclosure was
[0.2951699659154018, 0.2951699659154019], and the fixed-Z=1 variance lower-bound
enclosure was [0.05376954803247463, 0.05376954803247464].

The [summary](audit-summary.txt), [log-area transcript](check_output.txt),
[command logs](dimensions-command.txt) and six numerical [result files](results/)
are retained here. The log-area mode reuses historical simulation and LP results.
These numerical checks do not establish infinite-graph termination or a
many-particle jamming result.
