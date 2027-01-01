#!/bin/sh
# Run from the repository root. Existing results are never overwritten.
set -eu
OUT=${1:-replayed-runs}
PYTHON=${PYTHON:-python3}
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
mkdir -p "$OUT"
run() {
    name=$1
    shift
    if test -e "$OUT/$name.npz" || test -e "$OUT/$name.log"; then
        printf 'Refusing to overwrite %s\n' "$name" >&2
        exit 1
    fi
    printf 'Running %s\n' "$name"
    if test -n "${MODES_DIR:-}"; then
        set -- verification/record_modes.py "$MODES_DIR/$name.npz" "$@"
    fi
    "$PYTHON" -B "$@" --output "$OUT/$name.npz" > "$OUT/$name.log" 2>&1
}

run pilot-abc dns/solver_v1.py --n 24 --kf 4 --nu 0.025 --amp 0.32 --force ABC --dt 0.02 --steps 100 --stride 10
run pilot-triad dns/solver_v1.py --n 24 --kf 4 --nu 0.025 --amp 0.32 --force ABC --dt 0.02 --steps 20 --stride 10 --triads
run pilot-shift dns/solver_v1.py --n 24 --kf 4 --nu 0.025 --amp 0.32 --force ABC --shift 0.17 -0.23 0.31 --dt 0.02 --steps 20 --stride 10 --triads
run pilot-n32-embedded dns/solver_v2.py --n 32 --initial-grid 24 --kf 4 --nu 0.025 --amp 0.32 --force ABC --dt 0.04 --steps 5 --stride 5 --triads
run pilot-n40-integer dns/solver.py --n 40 --initial-grid 24 --kf 4 --nu 0.025 --amp 0.32 --force ABC --dt 0.04 --steps 2 --stride 1 --triads

for typ in ABC CBA; do
    lower=$(printf '%s' "$typ" | tr '[:upper:]' '[:lower:]')
    run "$lower-k3-n24-t80" dns/solver_v1.py --n 24 --kf 3 --nu 0.03333333333333333 --amp 0.24 --force "$typ" --dt 0.04 --steps 2000 --stride 10 --triads
    run "$lower-k4-n24-t80" dns/solver_v1.py --n 24 --kf 4 --nu 0.025 --amp 0.32 --force "$typ" --dt 0.04 --steps 2000 --stride 10 --triads
    run "$lower-k5-n30-t80" dns/solver_v2.py --n 30 --kf 5 --nu 0.02 --amp 0.4 --force "$typ" --dt 0.04 --steps 2000 --stride 10 --triads
    run "$lower-k4-n32-t80" dns/solver_v2.py --n 32 --initial-grid 24 --kf 4 --nu 0.025 --amp 0.32 --force "$typ" --dt 0.04 --steps 2000 --stride 10 --triads
    run "$lower-k4-n40-fixed-t80" dns/solver.py --n 40 --initial-grid 24 --kf 4 --nu 0.025 --amp 0.32 --force "$typ" --dt 0.04 --steps 2000 --stride 10 --triads
    run "$lower-k4-n24-t80to200" dns/solver.py --n 24 --kf 4 --nu 0.025 --amp 0.32 --force "$typ" --dt 0.04 --steps 3000 --stride 10 --triads --restart "$OUT/$lower-k4-n24-t80.npz"
done

run cba-mixedphase-k4-n24-t80 dns/solver_v2.py --n 24 --kf 4 --nu 0.025 --amp 0.32 --force CBA --phase-axis 1.5707963267948966 1.5707963267948966 -1.5707963267948966 --dt 0.04 --steps 2000 --stride 10 --triads
run abc-k4-n24-dt002-t20 dns/solver_v2.py --n 24 --kf 4 --nu 0.025 --amp 0.32 --force ABC --dt 0.02 --steps 1000 --stride 20 --triads
printf 'Completed all trajectories in %s\n' "$OUT"
