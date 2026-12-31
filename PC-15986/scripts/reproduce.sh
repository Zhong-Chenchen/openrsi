#!/bin/sh
set -eu
PYTHON=${PYTHON:-python3}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMBA_NUM_THREADS=1 POLARS_MAX_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p results
"$PYTHON" scripts/fetch_inputs.py --check
"$PYTHON" scripts/roads_measure.py > results/roads_summary.json 2> results/roads_run.log
"$PYTHON" scripts/nyc_proxy.py > results/nyc_proxy.json 2> results/nyc_run.log
"$PYTHON" scripts/nyc_paired_sensitivity.py > results/nyc_sensitivity.json
"$PYTHON" scripts/gdp_bounds.py > results/gdp_bounds.json 2> results/gdp_run.log
"$PYTHON" scripts/gdp_geography_sensitivity.py > results/gdp_geography_sensitivity.json 2> results/gdp_geography_sensitivity.log
"$PYTHON" scripts/finite_tree.py > results/finite_tree.json
printf '%s\n' 'All aggregate analyses completed.'
