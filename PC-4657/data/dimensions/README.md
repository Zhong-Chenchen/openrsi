# Fixed-dimensional source and verification record

The original Edelsbrunner–Nikitenko–Reitzner paper was opened from
https://arxiv.org/pdf/1607.05915. Its retained PDF has SHA-256
fe37c076566052b4bbbbfc6c62dad8ad89e05affd9ff77ca941f158ead76e4fd; the
extracted text and exact equation/source boundary are in this directory and
notes_literature.md. The initial sandboxed read failed to resolve arxiv.org;
the approved read-only retry succeeded. No source, issue or message was
published.

parent_replay_report_630fff6.json is the main session's original clean export
report: all 17 commands passed and the stated original data comparisons were
reconciled. parent_verify4657_dimension.py and parent_dimensions-0940.jsonl
are unmodified copies of its dimension computation and original output. The
one-thread replay parent_replay.jsonl is byte-identical to that output; each
dimension used 64 blocks of 8,192 direct sphere samples, seeds 4657002 through
4657005. It checks direct barycentric acceptance and X-volume weighting.

The separately seeded program src/verify_dimensions.py uses 32 blocks of
4,096 per dimension, compares raw determinant mixed moments, direct
barycentric/volume identities, the clearance inequalities, and separate
angular/Gamma numerical integrals. Its seeds are 4657902 through 4657905 and
its complete output is independent_stdout.txt; interval theory and exact
formulas are in src/dimensions.py and results/dimensions.json.

The first attempt at the new independent sampler failed because NumPy's batched
solve required an explicit trailing right-hand-side dimension. The corrected
replay passed. independent_attempt1_redacted.err preserves the traceback with
machine-specific paths removed; its unredacted original is retained only in
the ignored local verification/dimension_failure_raw/ directory.

The marked singleton-event probability gap is independently enclosed twice:
marked_tv_stdout.txt contains direct outward interval rectangles, and
marked_tv_taylor_stdout.txt uses outward interval second-derivative bounds
for a 32-by-32 midpoint rule. The latter certifies a lower bound >0.28609;
marked_tv_derivatives_stdout.txt records a separately differentiated sample
of 36 points in four interval derivative boxes.
The numerical 0.28636717 value is a quadrature estimate of the event gap,
not the computed TV distance itself.

From the PC-4657 directory, choose Python 3 with NumPy, SciPy and mpmath:

    PYTHON=python3
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$PYTHON" -B data/dimensions/parent_verify4657_dimension.py > data/dimensions/replay_new.jsonl
    PYTHONPATH=src "$PYTHON" -B src/dimensions.py --out results/replay_dimensions.json
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=src "$PYTHON" -B src/verify_dimensions.py --reference results/replay_dimensions.json --out results/replay_dimensions_independent.json
    PYTHONPATH=src "$PYTHON" -B src/certify_marked_tv_taylor.py --out results/replay_marked_tv.json
    PYTHONPATH=src "$PYTHON" -B src/verify_marked_tv_derivatives.py --out results/replay_marked_tv_derivatives.json
    SKIP_LP=1 PYTHON="$PYTHON" ./check_harness.sh

No new many-particle LP was executed in this final dimension audit.
