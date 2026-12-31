#!/bin/sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PYTHON="${PYTHON:-python3}"
printf '%s\n' 'PC-2519: independent checks and complete output'
printf '%s\n' 'Reproducing the attributed published PC-8619 baseline:'
"$PYTHON" -B sources/pc8619/verify.py
printf '%s\n' 'Independent checks of this work:'
"$PYTHON" -B verification/qna_reanalysis.py
"$PYTHON" -B verification/qna_crosscheck.py
"$PYTHON" -B verification/independent.py
"$PYTHON" -B verification/flock_linear.py
"$PYTHON" -B verification/restart_compare.py
"$PYTHON" -B verification/replay_check.py
"$PYTHON" -B verification/resolution.py
"$PYTHON" -B verification/audit_data.py
printf '%s\n' 'All executable consistency checks passed. No checking program for this problem.'
