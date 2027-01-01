#!/bin/sh
# Run from the package root. No network, no original source PDFs required.
set -eu
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
PYTHON=${PYTHON:-python3}
printf '\n### Python and numerical libraries\n'
"$PYTHON" -B -c 'import sys,numpy,scipy; print(sys.version); print("numpy",numpy.__version__,"scipy",scipy.__version__)'
for program in \
    equilibrium/nonhelical_baseline.py \
    equilibrium/monte_carlo_check.py \
    forcing/check_forcing.py \
    forcing/check_triad.py \
    forcing/finite_phase_example.py \
    equilibrium/check_solver_independent.py \
    equilibrium/grid_mask_audit.py \
    equilibrium/phase_compare.py \
    dns/check_controls.py; do
    printf '\n### %s\n' "$program"
    "$PYTHON" -B "$program"
done
"$PYTHON" -B verification/phase_certificate_independent.py
printf '\n### Recompute the documented finite-window table\n'
"$PYTHON" -B equilibrium/final_table.py | cmp -s - equilibrium/FINAL_TABLE.md
printf 'Recorded table matches the analysis inputs.\n'
printf '\n### Check derived-data SHA-256\n'
sha256sum -c dns/SHA256SUMS
printf '\nALL INDEPENDENT CHECKS PASSED\n'
