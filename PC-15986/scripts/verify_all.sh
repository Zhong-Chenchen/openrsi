#!/bin/sh
set -eu
PYTHON=${PYTHON:-python3}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMBA_NUM_THREADS=1 POLARS_MAX_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p results .private
printf '%s\n' 'Official checker: no checking program for this problem'
printf '%s\n' 'Input integrity:'
"$PYTHON" scripts/fetch_inputs.py --check

# The submitted aggregate results may be absent in a fresh working copy.
# Rebuild the complete analysis before trying to verify any missing output.
missing_output=0
for file in results/roads_summary.json results/nyc_proxy.json \
    results/gdp_bounds.json results/gdp_geography_sensitivity.json \
    results/finite_tree.json; do
    [ -s "$file" ] || missing_output=1
done
for group in development holdout; do
    for suffix in 500m 2000m box; do
        [ -s "results/roads_bootstrap_${group}_${suffix}.csv" ] || missing_output=1
    done
done
for group in development holdout all; do
    for suffix in states blocks; do
        [ -s "results/gdp_bootstrap_${group}_${suffix}.csv" ] || missing_output=1
    done
done
for width in 250 1000; do
    [ -s "results/gdp_bootstrap_holdout_blocks_${width}km.csv" ] || missing_output=1
done
if [ "$missing_output" -eq 1 ]; then
    printf '%s\n' 'Aggregate outputs missing; running the complete reproduction first.'
    PYTHON="$PYTHON" sh scripts/reproduce.sh
fi

# Route-level caches are deliberately not distributed. Recreate them from the
# pinned source before the independent verifier needs them.
if [ ! -s .private/road_route_metrics.csv ] || [ ! -s .private/road_graph_counts.json ]; then
    printf '%s\n' 'Private road route cache missing; rebuilding it from the pinned input.'
    "$PYTHON" scripts/roads_measure.py > .private/verification_road_summary.json \
        2> .private/verification_road_run.log
fi
printf '%s\n' 'Independent road graph and grid calculation:'
"$PYTHON" scripts/verify_roads.py > results/roads_independent.json
cat results/roads_independent.json
printf '%s\n' 'Independent NYC taxi calculation:'
"$PYTHON" scripts/verify_nyc.py > results/nyc_independent.json
cat results/nyc_independent.json
printf '%s\n' 'Independent GDP, mean and unit calculations:'
"$PYTHON" scripts/verify_gdp.py > results/gdp_independent.json
cat results/gdp_independent.json
printf '%s\n' 'Finite hierarchical model on held-out population design:'
"$PYTHON" scripts/finite_tree.py
printf '%s\n' 'Delivery structure and result consistency:'
"$PYTHON" scripts/delivery_check.py
printf '%s\n' 'All independent local checks completed.'
