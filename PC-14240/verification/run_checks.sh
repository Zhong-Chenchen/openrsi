#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$root"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
task_python=${TASK_PYTHON:-python3}
mkdir -p verification/work
printf '%s\n' 'PC-14240 reproducibility check'
date -u '+UTC %Y-%m-%dT%H:%M:%SZ'
"$task_python" -c 'import sys,numpy,scipy; print("Python",sys.version.split()[0]); print("NumPy",numpy.__version__); print("SciPy",scipy.__version__)'
pdftotext -v 2>&1
printf '\n%s\n' 'HEL1OS source downloads and SHA-256:'
"$task_python" -B submission/fetch_hel1os.py
printf '\n%s\n' 'HEL1OS Table 1 and published summary audit:'
"$task_python" -B baseline/analyze.py --pdf verification/inputs/2610.39866v1.pdf --write-json verification/work/baseline.json --write-csv verification/work/table1.csv
printf '\n%s\n' 'HEL1OS TeX cross-check and vector-figure audit:'
"$task_python" -B baseline/audit_figure.py --pdf verification/inputs/2610.39866v1.pdf --source verification/inputs/2610.39866v1.source --write-json verification/work/figure.json
printf '\n%s\n' 'Exact finite-sample rank bounds:'
"$task_python" -B submission/verify14240_rank.py . verification/inputs/2610.39866v1.pdf verification/work/solar-rank.json
printf '\n%s\n' 'Independent exhaustive tipping thresholds:'
"$task_python" -B submission/verify14240_threshold.py verification/inputs/2610.39866v1.pdf verification/work/solar-threshold.json
printf '\n%s\n' 'HEL1OS inclusion-weight sensitivity:'
"$task_python" -B submission/selection_bounds.py --pdf verification/inputs/2610.39866v1.pdf --replicates 5000 --seed 14242 --output verification/work/selection.json
printf '\n%s\n' 'GOES data download, catalogue analysis, validation and real-background injections:'
GOES_PYTHON="$task_python" sh goes/run_all.sh
for name in environment download_and_hash parse_catalogue analyze_catalogue validate calibrated_injections summarize_pairs; do
    printf '\n%s\n' "GOES results/$name.log:"
    cat "goes/results/$name.log"
done
printf '\n%s\n' 'Independent enumeration, PDF/TeX and bootstrap checks:'
"$task_python" -B survey/independent_check.py --source verification/inputs/2610.39866v1.source --baseline-csv verification/work/table1.csv --selection-json verification/work/selection.json --permutations 200000 --output verification/work/independent_selection.json
printf '\n%s\n' 'Independent AFINO raw CSV checks:'
"$task_python" -B survey/check_afino.py --master goes/data/afino-master.csv --output verification/work/independent_afino.json
printf '\n%s\n' 'Independent time-domain GOES checks:'
"$task_python" -B baseline/independent_goes_checks.py
"$task_python" -B survey/check_calibrated.py --catalogue goes/results/afino_catalogue.csv --curves-dir goes/data --calibrated goes/results/calibrated_injections.csv --pairs goes/results/pair_comparisons.json --output verification/work/independent_calibrated.json
printf '\n%s\n' 'Independent small-sample rank checks in an isolated package:'
"$task_python" -B survey/rank_replay_clean.py --package . --source verification/inputs/2610.39866v1.source --output verification/work/rank_clean_replay.json
printf '\n%s\n' 'Numerical target checks:'
"$task_python" -B verification/check_expected.py
printf '\n%s\n' 'All checks passed.'
