#!/bin/sh
# Invoke from the PC-6299 project root. No network or external data are needed.
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PYTHON=${PYTHON:-python3}
mkdir -p simulation/checks
g++ -O3 -std=c++17 -Wall -Wextra -Wpedantic -o simulation/mc simulation/mc.cpp
"$PYTHON" -B simulation/verify_ewald.py
simulation/mc 10 8 8 12345 100 200 20 100 simulation/checks/replay
"$PYTHON" -B simulation/check_snapshot.py simulation/checks/replay
"$PYTHON" -B simulation/check_blocks.py simulation/checks/replay
