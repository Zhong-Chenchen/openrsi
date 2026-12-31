#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=${PYTHON:-python3}
set -- data/base-cp-135510 data/base-cp-135511 data/base-rp-135510 data/base-rp-135511 data/matched-rp-135510 data/matched-rp-135511
for SEED in 135530 135531 135532; do
  set -- "$@" "data/small-cp-$SEED" "data/small-rp-$SEED" "data/large-cp-$SEED" "data/large-rp-$SEED"
done
"$PY" -B src/analyze.py "$@" --gap 5.6 --threshold 3 --out results/recomputed-56.csv > results/recomputed-56.log 2>&1 &
FIRST=$!
"$PY" -B src/analyze.py "$@" --gap 2.15 --threshold 3 --out results/recomputed-215.csv > results/recomputed-215.log 2>&1 &
SECOND=$!
wait "$FIRST"
wait "$SECOND"
"$PY" -B src/analyze.py "$@" --gap 5.6 --threshold 5 --out results/recomputed-angle5.csv > results/recomputed-angle5.log 2>&1
"$PY" -B src/summarize.py results/recomputed-56.csv results/recomputed-215.csv results/recomputed-angle5.csv --prefix results/recomputed > results/recomputed-summary.log 2>&1
"$PY" -B src/compare_reanalysis.py > results/reanalysis-audit.log 2>&1
