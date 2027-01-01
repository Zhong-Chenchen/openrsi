#!/usr/bin/env sh
set -eu
PYTHON_BIN="${PYTHON_BIN:-python3}"
"$PYTHON_BIN" baseline/reproduce_baseline.py
"$PYTHON_BIN" submission/exact_difference_decimal.py
"$PYTHON_BIN" submission/closure_analysis.py
"$PYTHON_BIN" submission/rational_design.py
"$PYTHON_BIN" verification/exact_difference_check.py
"$PYTHON_BIN" submission/independent_check.py
