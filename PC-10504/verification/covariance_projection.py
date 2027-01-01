#!/usr/bin/env python3
"""PSD projection diagnostic for the rounded CODATA B correlation block."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "baseline"))
import reproduce_baseline as b

labels=[f"B{i}" for i in range(1,26)]
_, R=b.cov_from_sigs(labels,b.Bsig,b.R_B)
e,V=np.linalg.eigh(R)
eclip=np.maximum(e,1e-12)
P=(V*eclip)@V.T
d=np.sqrt(np.diag(P)); P=P/d[:,None]/d[None,:]
out={
    "input_min_eigenvalue":float(e[0]),
    "projected_min_eigenvalue":float(np.linalg.eigvalsh(P)[0]),
    "frobenius_change":float(np.linalg.norm(P-R)),
    "max_entry_change":float(np.max(np.abs(P-R))),
    "projection":"eigenvalue clipping at 1e-12 followed by diagonal renormalization",
    "used_for_physical_conclusions":False,
}
(Path(__file__).resolve().parent/"covariance_projection.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out,indent=2))
