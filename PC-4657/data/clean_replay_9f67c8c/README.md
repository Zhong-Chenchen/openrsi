# Fixed-dimensional clean export replay

The verified source checkpoint is 9f67c8c73136e67e502d15ec7da1cf7914a99490.
A fresh git archive was extracted within PC-4657 with issue.md deliberately
omitted. Before execution its 305-file manifest passed with that single
allowed omission; manifest_output.json preserves the output. The harness was
invoked from outside the exported directory with SKIP_LP=1. Its full
14:01:06 UTC transcript is check_output.txt; it explicitly records that no LP
was run and the existing LP evidence was reused.

At 14:01:55 UTC compare.py found eight deterministic artifacts byte-identical
(including retained inputs) and six generated JSON results identical after
omitting only generated_utc. compare_output.json preserves the comparisons.
The subsequent final local commit adds this evidence, log and refreshed
manifest; its scientific code and results are the verified checkpoint's.

Repeat from the project directory using a clean target and an environment with
Python 3, NumPy, SciPy, Shapely and mpmath:

    mkdir -p verification/export-9f67c8c
    git archive --format=tar 9f67c8c | tar --extract --exclude=issue.md --directory=verification/export-9f67c8c
    (cd verification/export-9f67c8c && python3 src/create_manifest.py --verify --allow-missing issue.md)
    SKIP_LP=1 PYTHON=python3 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 verification/export-9f67c8c/check_harness.sh
    python3 data/clean_replay_9f67c8c/compare.py

The ignored verification/ directory is scratch; all evidence is retained here.
