#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=${PYTHON:-python3}
for SEED in 135510 135511; do
  "$PY" -B src/extend.py "data/base-cp-$SEED" --gamma-inverse 0.0210 --seed "$((SEED+100000))" > "results/high-cp-$SEED.log" 2>&1
  "$PY" -B src/extend.py "data/matched-rp-$SEED" --gamma-inverse 0.0162 --seed "$((SEED+100000))" > "results/high-rp-$SEED.log" 2>&1
done
