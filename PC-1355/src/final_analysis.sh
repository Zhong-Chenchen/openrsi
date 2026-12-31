#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=${PYTHON:-python3}
set -- data/base-cp-135511 data/matched-rp-135511
"$PY" -B src/analyze.py "$@" --gap 5.6 --threshold 3 --out results/newage-56.csv > results/newage-56.log 2>&1
"$PY" -B src/analyze.py "$@" --gap 2.15 --threshold 3 --out results/newage-215.csv > results/newage-215.log 2>&1
"$PY" -B src/analyze.py "$@" --gap 5.6 --threshold 5 --out results/newage-angle5.csv > results/newage-angle5.log 2>&1
"$PY" -B src/combine_age.py > results/combine-age.log 2>&1
"$PY" -B src/summarize.py results/final-56.csv results/final-215.csv results/final-angle5.csv --prefix results/final > results/final-summary.log 2>&1
