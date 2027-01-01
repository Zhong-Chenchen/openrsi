"""Post hoc restart-policy replay on the frozen 23 Li15Si4 pairs.

Costs are archived ionic frames. A switch restarts the default path from the
same first frame, never assumes that a middle-of-trajectory restart was run.
"""
import csv
from pathlib import Path

HERE=Path(__file__).resolve().parent
CAP=2000
with (HERE/'features.csv').open(newline='',encoding='utf-8') as f:
    rows=list(csv.DictReader(f))

baseline_success=0
restart_success=0
baseline_steps=0
restart_steps=0
switches=0
print('Ionic-step counterfactual replay, per-start cap',CAP)
print('ID p_status p_frames detection default_status default_frames baseline_success restart_success baseline_cost restart_cost')
for row in rows:
    assert row['first_match']=='True',row['identifier']
    p_frames=int(row['p_frames'])
    d_frames=int(row['default_frames'])
    p_success=row['p_status']=='clean' and p_frames<=CAP
    baseline_success+=int(p_success)
    baseline_cost=min(p_frames,CAP)
    baseline_steps+=baseline_cost
    detection=int(row['p_first_cycle_end']) if row['p_first_cycle_end'] else None
    if detection is not None and detection<=CAP:
        switches+=1
        remaining=CAP-detection
        restart_cost=detection+min(d_frames,remaining)
        policy_success=row['default_status']=='clean' and d_frames<=remaining
    else:
        restart_cost=baseline_cost
        policy_success=p_success
    restart_steps+=restart_cost
    restart_success+=int(policy_success)
    print(row['identifier'],row['p_status'],p_frames,detection,row['default_status'],d_frames,
          int(p_success),int(policy_success),baseline_cost,restart_cost)
print('selected_pairs',len(rows),'switches',switches)
print('baseline_clean',baseline_success,'restart_clean',restart_success)
print('baseline_archived_steps',baseline_steps,'restart_archived_steps',restart_steps)
print('step_reduction',baseline_steps-restart_steps,'clean_gain',restart_success-baseline_success)
print('All results assume reproducible archived paths and exclude restart/SCF/core-hour cost.')
