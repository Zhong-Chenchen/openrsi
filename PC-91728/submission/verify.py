"""Run the local PC-91728 checks with assertions enabled. Python standard library."""
from pathlib import Path
import subprocess
import sys


def main():
    here = Path(__file__).resolve().parent
    # -I excludes the script directory. Add the pinned local implementation only.
    runner = (
        "import runpy, sys; "
        "sys.path.insert(0, sys.argv[1]); "
        "runpy.run_path(sys.argv[2], run_name='__main__')"
    )
    for script in ("baseline.py", "constants.py", "review/wick.py", "intervals.py",
                   "independent.py", "review/roots.py"):
        print(f"---- {script} ----", flush=True)
        subprocess.run(
            [sys.executable, "-I", "-B", "-c", runner, str(here), script],
            cwd=here, check=True,
        )
    print("PASS: all six local programs completed with assertions enabled.")


if __name__ == "__main__":
    main()
