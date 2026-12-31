"""Replay every research check and emit the complete output."""
import os
import subprocess
import sys

import mpmath
import numpy
import scipy
import sympy


PROGRAMS = (
    "baseline.py", "walk_check.py", "point_check.py", "rank_check.py",
    "odd_independent_check.py", "even_independent_check.py", "lift_check.py",
    "top_order.py", "terminal_checks.py", "profile_checks.py",
)


def main():
    print("no checking program for this problem")
    print("Independent reproducibility replay; expert review remains necessary.")
    print("Python", sys.version.split()[0], "sympy", sympy.__version__,
          "mpmath", mpmath.__version__, "numpy", numpy.__version__,
          "scipy", scipy.__version__)
    print("Threads: OMP=%s OPENBLAS=%s MKL=%s" % tuple(
        os.environ.get(k, "unset") for k in
        ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")))
    print("No random seeds: all inputs are deterministic.", flush=True)
    failures = []
    for program in PROGRAMS:
        print("\n=== python -B %s ===" % program, flush=True)
        result = subprocess.run([sys.executable, "-B", program], text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        print(result.stdout, end="" if result.stdout.endswith("\n") else "\n")
        print("exit", result.returncode, flush=True)
        if result.returncode:
            failures.append(program)
    print("\nOverall:", "FAIL "+", ".join(failures) if failures else "PASS")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
