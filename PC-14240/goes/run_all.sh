#!/bin/sh
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$here"
mkdir -p results
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
goes_python=${GOES_PYTHON:-python3}
"$goes_python" -c 'import sys,numpy,scipy; print("python",sys.version); print("numpy",numpy.__version__); print("scipy",scipy.__version__)' > results/environment.log
sh fetch_curves.sh > results/download_and_hash.log
"$goes_python" -B parse_catalogue.py > results/parse_catalogue.log
"$goes_python" -B analyze_catalogue.py > results/analyze_catalogue.log
"$goes_python" -B validate.py > results/validate.log
# The independent time-domain audit also checks the original heuristic run.
"$goes_python" -B inject_goes.py > results/heuristic_injections.log
"$goes_python" -B calibrated_injections.py > results/calibrated_injections.log
"$goes_python" -B summarize_pairs.py > results/summarize_pairs.log
printf '%s\n' 'All GOES analyses finished; individual logs are in results/.'
