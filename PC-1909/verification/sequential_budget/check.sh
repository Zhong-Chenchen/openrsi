#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
python3 -B verification/sequential_budget/verify.py
python3 -B verification/sequential_budget/check_independent.py
