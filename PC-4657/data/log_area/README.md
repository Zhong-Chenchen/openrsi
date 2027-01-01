# Log-area audit and retained source record

The parent coordinator supplied parent_verify4657_log_area.py and the confirmed
parent_log_area_verified.json, both copied unchanged. parent_replay.json and
parent_replay.err retain the original replay output and stderr;
parent_replay_report_004feeb.json records five successful checks of 004feeb.
The earlier parent log_area_split.json is not used: its unconditional
singleton-variance field used a fixed-Z=1 probability and is invalid. The
correct verified probability is 0.52616075435... and the product with
pi^2/6-1 is 0.33933899512... by numerical quadrature.

The independent symbolic/angle audit is src/verify_log_area.py. The strict TV
certificate is src/certify_log_area.py, using the separately certified event
gap from src/certify_marked_tv_taylor.py. Complete outputs and stderr from the
individual initial runs are retained in this directory; the harness's complete
deterministic transcript is check_output.txt. No new simulation or LP is
needed for this extension. Run, from the project root:

    CHECK_MODE=logarea PYTHON=python3 bash check_harness.sh

The original 1909.05589 PDF and its extracted text were opened before the
final instruction and are retained locally, but excluded from Git and the
manifest as requested. They are available from
https://arxiv.org/pdf/1909.05589; their local SHA-256 hashes are:

    PDF  4020d44476001e9f366c3a88e395b35cf5dc8ba310804ac0a6a6dba0ab1e5675
    text be012eace1a251f5632ac42c4c89c2f2f4bcdba05c2b5993f2af391dd972aab0

The confirmed parent JSON has SHA-256
1fe1f0ef8fb10f8937025deea9ca3cd0958f083c88446b4d8701b92db16ce8c2.

The first staged-tree manifest check was incorrectly launched in parallel with
the clean replay, which rewrote check_output.txt; its failed output is retained
in clean_attempt1_manifest_stdout.json. A separate clean export was checked
sequentially before running the deterministic replay.
