"""Reproduce the portable checks; this is not an official problem checker."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]


def run(arguments):
    environment = os.environ.copy()
    for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS"):
        environment[name] = "1"
    completed = subprocess.run([sys.executable, "-B", *arguments], cwd=ROOT,
                               env=environment, check=True, text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return json.loads(completed.stdout)


def main():
    checks = []
    for program, expected, label in (
        ("src/baseline.py", "results/baseline.json", "challenge baseline"),
        ("src/steady.py", "results/steady.json", "stationary phase corners"),
        ("src/phase_check.py", "results/phase_check.json", "symbolic phases and motion"),
    ):
        actual = run([program])
        reference = json.loads((ROOT / expected).read_text())
        assert actual == reference, label
        checks.append({"check": label, "command": program,
                       "reference": expected, "status": "pass"})

    witness = run(["verification/coordinator/stability_witness.py"])
    checks.append({"check": "independent exact growth witness", "status": "pass",
                   "details": witness})
    tradeoff = run(["verification/coordinator/white_tradeoff.py"])
    checks.append({"check": "independent white-forcing controls", "status": "pass",
                   "details": tradeoff})
    projected = run(["verification/coordinator/galerkin_independent.py"])
    assert projected["status"] == "pass"
    checks.append({"check": "projection-corrected budgets and independent convolution",
                   "status": "pass", "details": projected})

    regenerated = run(["src/viscous_bound.py"])
    assert regenerated == json.loads((ROOT / "results/viscous_bound.json").read_text())
    viscous = run(["verification/coordinator/viscous_independent.py"])
    assert viscous["status"] == "pass"
    checks.append({"check": "viscous transfer bounds from independent loss columns",
                   "status": "pass", "details": viscous})

    with tempfile.TemporaryDirectory(prefix="pc1641-check-") as directory:
        force = run(["src/stability_force_check.py", "--n", "16", "32", "--output",
                     str(Path(directory) / "force.json")])
        assert all(case["low_modes_above_tolerance"] == 0 for case in force["cases"])
        checks.append({"check": "corrected profile forcing support", "status": "pass",
                       "details": force})

        numeric = run(["src/stability_abscissa.py", "--n", "16", "--Lambda", "112",
                       "--nev", "4", "--output", str(Path(directory) / "abscissa.json")])
        previous = json.loads((ROOT / "results/stability_abscissa_n16.json").read_text())
        for case, reference in zip(numeric["cases"], previous["cases"]):
            assert case["moving"] == reference["moving"]
            assert abs(case["numerical_abscissa"] - reference["numerical_abscissa"]) < 1e-6
            assert case["leading_residual"] < 1e-5
        checks.append({"check": "corrected full-disk numerical abscissae", "status": "pass",
                       "details": numeric})

    print(json.dumps({"problem": "PC-1641", "official_checker": "none; expert review",
                      "utc": datetime.now(timezone.utc).isoformat(),
                      "python": sys.version.split()[0], "checks": checks,
                      "status": "pass"}, indent=2))


if __name__ == "__main__":
    main()
