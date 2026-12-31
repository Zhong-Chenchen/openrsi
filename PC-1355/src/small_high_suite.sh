#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=${PYTHON:-python3}
for SEED in 135530 135531 135532; do
  "$PY" -B src/extend.py "data/small-cp-$SEED" --gamma-inverse 0.0210 --seed "$((SEED+100000))" > "results/high-small-cp-$SEED.log" 2>&1
  "$PY" -B src/extend.py "data/small-rp-$SEED" --gamma-inverse 0.0162 --seed "$((SEED+100000))" > "results/high-small-rp-$SEED.log" 2>&1
done
