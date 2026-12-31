#!/bin/sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PYTHON="${PYTHON:-python3}"
OUT="${OUT_DIR:-replay}"
mkdir -p "$OUT"
run() {
  name="$1"; shift
  printf 'Running %s\n' "$name"
  "$PYTHON" -B src/ttsh.py "$@" --output "$OUT/$name.npz" > "$OUT/$name.log" 2>&1
}
run strong256-fixed --n 256 --alpha -6 --dt .004 --burn 4 --duration 12 --stride 5
run weak256-fixed --n 256 --alpha -1 --dt .004 --burn 4 --duration 12 --stride 5
run strong384-fixed --n 384 --alpha -6 --dt .004 --burn 4 --duration 8 --stride 5
run default2026 --n 256 --alpha -6 --g2 .00009 --dt .004 --burn 4 --duration 8 --stride 5
run strong256-timefine --n 256 --alpha -6 --dt .002 --burn 0 --duration 6 --stride 1 --restart "$OUT/strong256-fixed.npz"
run reference8-strong --n 256 --length 8 --alpha -6 --dt .002 --burn 4 --duration 8 --stride 5
run reference8-weak --n 256 --length 8 --alpha -1 --dt .002 --burn 4 --duration 8 --stride 5
run reference8-strong-extended --n 256 --length 8 --alpha -6 --dt .002 --burn 4 --duration 8 --stride 5 --restart "$OUT/reference8-strong.npz"
run strong384-extended --n 384 --length 20 --alpha -6 --dt .004 --burn 4 --duration 8 --stride 5 --restart "$OUT/strong384-fixed.npz"
for d in 0.004 0.002 0.001; do
  run "dt-$d" --n 256 --alpha -6 --dt "$d" --burn 0 --duration .1 --stride 5 --restart "$OUT/strong256-fixed.npz"
done
printf 'Reproductions stored in %s\n' "$OUT"
