#!/bin/sh
# Run from a clean copy of the repository, with verified RODARE input supplied.
set -eu
if [ "$#" -ne 1 ]; then
  echo 'usage: sh replay.sh INPUT_DIRECTORY' >&2
  exit 2
fi
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
PYTHON="${PYTHON:-python3}"
mkdir -p .replay/work
echo '=== Environment ==='
"$PYTHON" -c 'import platform,numpy,scipy; print(platform.python_version(),"numpy",numpy.__version__,"scipy",scipy.__version__)'
g++ --version | head -1
echo '=== Verify both public records and 38 inputs ==='
"$PYTHON" -B quantum/fetch_inputs.py verify --dir "$1"
echo '=== Regenerate the 39 published-curve rows ==='
"$PYTHON" -B quantum/compare_published.py --input-dir "$1" --output .replay/work/baseline_metrics.csv
cmp quantum/baseline_metrics.csv .replay/work/baseline_metrics.csv
echo 'PASS: published baseline CSV matches byte for byte'
echo '=== Independent Decimal mapping and baseline audit ==='
"$PYTHON" -B quantum/independent/check_mapping.py --input-dir "$1" --manifest quantum/manifest.json --baseline quantum/baseline_metrics.csv --output-dir .replay/work/independent
for f in matched_values.csv mapping_comparisons.csv baseline_validation.csv curve_labels.csv validation_summary.json; do
  cmp "quantum/independent/$f" ".replay/work/independent/$f"
done
echo 'PASS: independent audit outputs match byte for byte'
echo '=== Fresh Ewald compilation and short Monte Carlo replay ==='
PYTHON="$PYTHON" sh simulation/run_checks.sh
echo '=== Fresh classical HNC solve ==='
"$PYTHON" -B baseline/hnc.py --N 768 --R 30 --states 1 10 36 90 --tol 1e-9 --out .replay/work/hnc
echo '=== Regenerate exploratory inversion, including recorded failures ==='
"$PYTHON" -B inversion/run.py --out .replay/work/inversion
"$PYTHON" -B inversion/extra_checks.py --out .replay/work/inversion
"$PYTHON" -B inversion/direct_block_inversion.py --out .replay/work/direct_block_inversion
echo '=== Positive training fit and frozen cross-coupling transfer ==='
"$PYTHON" -B inversion/positive_fit.py --out .replay/work
"$PYTHON" -B inversion/blind_predict.py --out .replay/work/blind_predictions.json
for name in blind_g20_n64_s62992001 blind_g60_n64_s62996001; do
    "$PYTHON" -B simulation/check_blocks.py "simulation/$name"
done
"$PYTHON" -B inversion/check_transfer.py .replay/work
echo '=== Compare numerical replay with retained results ==='
"$PYTHON" -B verify_replay.py .replay/work
echo 'ALL AUTHOR REPLAY CHECKS PASSED; no official checker for this problem'
