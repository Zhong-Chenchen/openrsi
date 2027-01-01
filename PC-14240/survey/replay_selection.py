#!/usr/bin/env python3
"""Run the submitted selection analysis in a clean, self-contained temporary tree.

Only the two supplied scripts and a verified source PDF are copied into the
tree.  No issue.md, outer repository, credentials or PYTHONPATH are provided.
The operating system's pdftotext is required.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

EXPECTED_PDF = "85a67d5ba6ee2952a5052764be8e07c638a55c8c64388ee34e8f9701a36db99b"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--selection", type=Path, required=True)
    p.add_argument("--baseline", type=Path, required=True)
    p.add_argument("--pdf", type=Path, required=True)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if hashlib.sha256(args.pdf.read_bytes()).hexdigest() != EXPECTED_PDF:
        raise ValueError("Unexpected PDF SHA-256")
    with tempfile.TemporaryDirectory(prefix="pc14240-replay-", dir=Path(__file__).resolve().parent) as temp:
        root = Path(temp)
        (root/"baseline").mkdir()
        (root/"submission").mkdir()
        shutil.copyfile(args.baseline, root/"baseline/analyze.py")
        shutil.copyfile(args.selection, root/"submission/selection_bounds.py")
        shutil.copyfile(args.pdf,root/"paper.pdf")
        env = {"PATH":os.environ.get("PATH","/usr/bin:/bin"),"LC_ALL":"C.UTF-8"}
        cmd = [sys.executable,"-I",str(root/"submission/selection_bounds.py"),
               "--pdf",str(root/"paper.pdf"),"--replicates","100","--seed","14242"]
        result = subprocess.run(cmd,cwd=root,env=env,text=True,capture_output=True,check=True)
        data = json.loads(result.stdout)
        gamma2 = data["bounds"]["2.0"]["geometric_depth_ratio_interval"]
        assert abs(gamma2[0]-0.22952309358915737)<1e-12
        assert abs(gamma2[1]-0.5221180344295295)<1e-12
        assert abs(data["smallest_gamma_allowing_nonnegative_contrast"]-7.949915601355088)<1e-10
        assert not (root/"issue.md").exists()
        report = {"success":True,"python":sys.version.split()[0],"isolated_python":True,
                  "input_pdf_sha256":EXPECTED_PDF,
                  "files_initially_copied":["baseline/analyze.py","submission/selection_bounds.py","paper.pdf"],
                  "issue_md_exists":False,"gamma_2_ratio_interval":gamma2,
                  "gamma_threshold":data["smallest_gamma_allowing_nonnegative_contrast"],
                  "bootstrap_replicates":data["bootstrap_replicates"],
                  "pdftotext":shutil.which("pdftotext"), "stderr":result.stderr}
    rendered = json.dumps(report,indent=2)+"\n"
    if args.output:
        args.output.write_text(rendered,encoding="utf-8")
    print(rendered,end="")


if __name__ == "__main__":
    main()
