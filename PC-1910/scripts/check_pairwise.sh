#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-python3}
export PYTHONNOUSERSITE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=

printf 'PC-1910 paired validation, standard-library replay\n'
"$PYTHON" --version
printf '\n$ python -B scripts/pairwise_validation.py\n'
"$PYTHON" -B scripts/pairwise_validation.py
printf '\n$ python -B scripts/independent_pair_check.py\n'
"$PYTHON" -B scripts/independent_pair_check.py
printf '\n$ python -B scripts/overlap_sensitivity.py\n'
"$PYTHON" -B scripts/overlap_sensitivity.py
printf '\nAll standalone checks passed. Official checker: none (expert review).\n'
