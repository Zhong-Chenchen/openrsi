"""Rebuild all numerical results and collect the complete check output."""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = [
    ["src/fetch_data.py", "--verify-only"],
    ["src/analyze.py", "--replicates", "10000", "--seed", "9921", "--dt", ".1", "--name", "results"],
    ["src/analyze.py", "--replicates", "3000", "--seed", "9922", "--dt", ".025", "--name", "step0025"],
    ["src/check.py", "--name", "results"],
    ["src/check.py", "--name", "step0025"],
    ["src/alarms.py"],
    ["src/verify_alarms.py"],
    ["src/reversibility.py"],
    ["src/audit_tail.py"],
    ["src/parameter_sensitivity.py"],
    ["src/observation_sensitivity.py"],
    ["src/export_summaries.py"],
]


def main():
    env = os.environ.copy()
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        env[key] = "1"
    env.setdefault("MPLCONFIGDIR", "/tmp/pc9921-matplotlib")
    (ROOT/"results").mkdir(exist_ok=True)
    target = ROOT/"check_output.txt"
    with target.open("w") as f:
        f.write("PC-9921: no checking program for this problem; the following are research checks, not an official verdict.\n")
        f.write("Python: "+sys.version.split()[0]+"; CPU thread settings: 1.\n")
        for args in COMMANDS:
            title = "python -B "+" ".join(args)
            print("RUN",title,flush=True)
            f.write("\n$ "+title+"\n")
            f.flush()
            run = subprocess.run([sys.executable,"-B",*args],cwd=ROOT,env=env,
                                 stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            f.write(run.stdout)
            f.write("EXIT "+str(run.returncode)+"\n")
            f.flush()
            if run.returncode:
                raise SystemExit("FAILED: "+title)
        f.write("\nPASS all reproducibility checks. Expert physical review remains required.\n")
    print("PASS all commands; complete output: check_output.txt")


if __name__ == "__main__":
    main()
