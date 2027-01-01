#!/usr/bin/env python3
"""Replay rank checks from a disposable package with no outer checkout."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--package",type=Path,required=True)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix="rank-clean-",dir=Path(__file__).resolve().parent) as path:
        root=Path(path)
        for name in ("survey","submission","inputs"):(root/name).mkdir()
        files=["survey/rank_bruteforce.py","survey/rank_actual_witness.py","survey/independent_check.py",
               "submission/verify14240_rank.py","submission/verify14240_threshold.py",
               "submission/solar-rank.json","submission/solar-threshold.json"]
        for name in files:shutil.copyfile(args.package/name,root/name)
        shutil.copyfile(args.source,root/"inputs/source.tar.gz")
        env={"PATH":os.environ.get("PATH","/usr/bin:/bin"),"LC_ALL":"C.UTF-8",
             "OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1"}
        commands=[
          [sys.executable,"-B","survey/rank_bruteforce.py","--program","submission/verify14240_rank.py",
           "--threshold","submission/verify14240_threshold.py","--random-cases","400","--output","inputs/brute.json"],
          [sys.executable,"-B","survey/rank_actual_witness.py","--source","inputs/source.tar.gz",
           "--rank-json","submission/solar-rank.json","--threshold-json","submission/solar-threshold.json",
           "--rank-program","submission/verify14240_rank.py","--output","inputs/witness.json"]]
        for cmd in commands:
            proc=subprocess.run(cmd,cwd=root,env=env,text=True,capture_output=True)
            if proc.returncode:raise RuntimeError(f"{cmd[2]} failed:\n{proc.stderr}")
        brute=json.loads((root/"inputs/brute.json").read_text())
        witness=json.loads((root/"inputs/witness.json").read_text())
        assert brute["rank_bound_comparisons"]==1636 and brute["interior_weight_grid_comparisons"]==138
        assert len(brute["threshold_pass_cases"])==12 and len(brute["threshold_failure_cases"])==13
        assert witness["recorded_rank_witnesses_checked"]==256
        assert all(v["polynomials_match"] for v in witness["threshold_root_sign_and_gamma2_witness"].values())
        assert not (root/"issue.md").exists() and not (root/".git").exists()
        result={"success":True,"files_copied":files+["inputs/source.tar.gz"],
                "issue_md_exists":False,"git_exists":False,"pythonpath_provided":False,
                "rank_bound_comparisons":brute["rank_bound_comparisons"],
                "interior_weight_comparisons":brute["interior_weight_grid_comparisons"],
                "generic_threshold_pass":len(brute["threshold_pass_cases"]),
                "generic_threshold_expected_assertions":len(brute["threshold_failure_cases"]),
                "recorded_rank_witnesses_checked":witness["recorded_rank_witnesses_checked"],
                "actual_root_witness_polynomials_match":True}
    text=json.dumps(result,indent=2)+"\n"
    if args.output:args.output.write_text(text,encoding="utf-8")
    print(text,end="")


if __name__=="__main__":main()
