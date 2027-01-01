#!/usr/bin/env python3
from __future__ import annotations
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"submission"))
import closure_analysis as c
out=Path(__file__).resolve().parents[1]/"data"
out.mkdir(exist_ok=True)
with (out/"transition_table.csv").open("w",newline="") as f:
    w=csv.writer(f, lineterminator="\n"); w.writerow(["label","frequency_kHz","standard_uncertainty_kHz"])
    for k,(y,u) in c.A.items(): w.writerow([k,repr(y),repr(u)])
with (out/"systematics_budget.csv").open("w",newline="") as f:
    w=csv.writer(f, lineterminator="\n"); w.writerow(["source","line","quantity","value","uncertainty","unit","locator"])
    w.writerows([
      ["Brandt 2021/22","A23 2S-8D5/2","DC Stark correction",-3.89,1.36,"kHz","arXiv:2111.08554 pp.3-4 Table I"],
      ["Brandt 2021/22","A23 2S-8D5/2","2nd-order Doppler",-0.73,0.10,"kHz","arXiv:2111.08554 Table I"],
      ["Brandt 2021/22","A23 2S-8D5/2","Zeeman",0,0.56,"kHz","arXiv:2111.08554 pp.3-4"],
      ["Brandt 2021/22","A23 2S-8D5/2","frequency calibration",-0.40,0.47,"kHz","arXiv:2111.08554 Table I"],
      ["Bullis 2026","2S-8S","DC Stark",-1.30,0.17,"kHz","arXiv:2604.26401 Table I"],
      ["Bullis 2026","2S-8S","2nd-order Doppler",0.74,0.10,"kHz","arXiv:2604.26401 Table I"],
      ["Bullis 2026","2S-8S","blackbody",-0.39,0.02,"kHz","arXiv:2604.26401 Table I"],
      ["Maisenbacher 2026","2S-6P","measured minus SM",0,0.5322593353,"kHz","arXiv:2602.14980 abstract/Results"],
    ])
print("wrote data/transition_table.csv and data/systematics_budget.csv")
