# Clean export replay

The source checkpoint is a406da3fe860995615c135106e9870cce524fc6a. It was
exported using git archive into a fresh directory within PC-4657, deliberately
omitting issue.md. Before execution, src/create_manifest.py verified all 260
listed package files with issue.md as the sole permitted missing file; its
full output is manifest_output.json. The harness was invoked from outside the
export directory with an explicitly selected scientific Python interpreter;
its complete 09:32:41 UTC transcript is check_output.txt.

compare.py checked six deterministic files byte for byte, plus six JSON
results after excluding only their generated_utc fields. All comparisons and
the harness passed at 09:33:53 UTC; see compare_output.json. The final local
commit following this checkpoint contains this verification record, log and
refreshed manifest; the verified implementation and result files are the same
as in the archived checkpoint.

To repeat from the project directory, with a clean target and a Python 3
environment containing NumPy, SciPy, Shapely and mpmath:

    mkdir -p verification/export-a406da3
    git archive --format=tar a406da3 | tar --extract --exclude=issue.md --directory=verification/export-a406da3
    (cd verification/export-a406da3 && python3 src/create_manifest.py --verify --allow-missing issue.md)
    PYTHON=python3 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 verification/export-a406da3/check_harness.sh
    python3 data/clean_replay_a406da3/compare.py

verification/ is an ignored scratch export; the transcript and comparison
evidence are retained in this directory.
