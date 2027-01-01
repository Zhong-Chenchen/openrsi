#!/bin/sh
set -eu
python3 -B verification/corehour_budget/derive_corehour.py
python3 -B verification/corehour_budget/small_exhaustive.py
