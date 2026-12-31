#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=${PYTHON:-python3}
for SEED in 135530 135531 135532; do
  "$PY" -B src/simulate.py --out "data/small-cp-$SEED" --seed "$SEED" --side 32 --protocol commensurate --near 0.0182 --equil 4000 --production 4000 --frames 8 --blocks 4 > "results/small-cp-$SEED.log" 2>&1
  "$PY" -B src/simulate.py --out "data/small-rp-$SEED" --seed "$SEED" --side 32 --protocol random --initial implanted --fluid-sweeps 4000 --cool 0.01 --cool-sweeps 2000 --near 0.0140 --equil 4000 --production 4000 --frames 8 --blocks 4 > "results/small-rp-$SEED.log" 2>&1
done
