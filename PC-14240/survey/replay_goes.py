#!/usr/bin/env python3
"""Replay GOES scripts in a disposable, minimal tree without outer project files.

The caller must supply the original project's goes/ directory containing its
scripts, the eight NOAA CSVs and the fixed AFINO CSV. The copied input data
stay local; the tree is deleted after the check.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

DATES=("20110209","20110213","20110214","20110215","20110216","20110218","20110224","20110228")
SCRIPTS=("parse_catalogue.py","analyze_catalogue.py","validate.py","inject_goes.py", "calibrated_injections.py", "summarize_pairs.py")


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--goes-dir",type=Path,required=True)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix="pc14240-goes-",dir=Path(__file__).resolve().parent) as t:
        root=Path(t); (root/"data").mkdir(); (root/"results").mkdir()
        paths=list(SCRIPTS)+["data/afino-master.csv"]+[f"data/g15_xrs_2s_{d}.csv" for d in DATES]
        hashes={}
        for name in paths:
            source=args.goes_dir/name
            shutil.copyfile(source,root/name)
            hashes[name]=sha(root/name)
        env={"PATH":os.environ.get("PATH","/usr/bin:/bin"),"LC_ALL":"C.UTF-8",
             "OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1"}
        stderr={}
        for script in SCRIPTS:
            proc=subprocess.run([sys.executable,"-B",str(root/script)],cwd=root,env=env,
                                text=True,capture_output=True)
            if proc.returncode:
                raise RuntimeError(f"{script} failed ({proc.returncode}):\n{proc.stderr}")
            stderr[script]=proc.stderr
        catalogue=json.loads((root/"results/catalogue_summary.json").read_text())
        analysis=json.loads((root/"results/catalogue_analysis.json").read_text())
        injection=json.loads((root/"results/injection_summary.json").read_text())
        calibrated=json.loads((root/"results/calibrated_summary.json").read_text())
        pairs=json.loads((root/"results/pair_comparisons.json").read_text())
        with (root/"results/injection_recovery.csv").open(newline="") as f:recovery=list(csv.DictReader(f))
        assert catalogue["all_rows"]==854
        assert analysis["n"]==723 and analysis["labels"]=={"No":488,"Yes":235}
        assert abs(analysis["detected_only_correlations"]["spearman_period_duration"]-.7346403814607747)<1e-12
        assert abs(analysis["detected_only_correlations"]["spearman_period_class"]-.09194740387806714)<1e-12
        assert injection["selected_events"]==14 and injection["events_analyzed"]==14
        assert calibrated["selected_events"]==14 and calibrated["n_detector_settings"]==72
        assert calibrated["model_conditional_heldout_trials"]==73728
        assert calibrated["model_conditional_heldout_hits"]==845
        assert calibrated["observed_frequency_control_any_hits"]==16
        x=pairs["pair_comparisons"]["64s_30s_over_raw_full"]
        assert x["n"]==10 and x["median_ratio"]==3.
        zero={str(p):sum(float(r["period_s"])==p and float(r["recovery_at_0"])>0 for r in recovery)
              for p in (16.,32.,64.)}
        assert zero=={"16.0":4,"32.0":1,"64.0":3}
        assert not (root/"issue.md").exists() and not (root/".git").exists()
        report={"success":True,"python":sys.version.split()[0],"pythonpath_provided":False,
                "input_sha256":hashes,"issue_md_exists":False,"git_exists":False,
                "catalogue_rows":catalogue["all_rows"],"selected":analysis["n"],
                "labels":analysis["labels"],"spearman":analysis["detected_only_correlations"],
                "injection_selected":injection["selected_events"],"injection_analyzed":injection["events_analyzed"],
                "calibrated_null_hits":calibrated["model_conditional_heldout_hits"],
                "calibrated_null_trials":calibrated["model_conditional_heldout_trials"],
                "control_hits":calibrated["observed_frequency_control_any_hits"],
                "matched_64s_30s_detrend_ratio": {"n":x["n"],"median":x["median_ratio"]},
                "zero_amplitude_target_hits":zero,"stderr":stderr}
    text=json.dumps(report,indent=2)+"\n"
    if args.output:args.output.write_text(text,encoding="utf-8")
    print(text,end="")


if __name__=="__main__":main()
