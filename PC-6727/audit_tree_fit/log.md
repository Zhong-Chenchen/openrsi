# Run log

All work in this subtask was confined to `PC-6727/audit_tree_fit/`. The existing inputs, scripts, baseline and audits were read without modification. No Git command or public submission was performed. The system clock reported 2026-12-31 UTC. Numerical runs used `python3`, NumPy 2.0.1 and SciPy 1.14.1. The environment set `PYTHONDONTWRITEBYTECODE=1`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1` and `NUMEXPR_NUM_THREADS=1`.

## Read and baseline replay

Inspected the task statement, `README.md`, `baseline.md`, `log.md`, `scripts/counts.py`, `scripts/classical.py`, `scripts/audit_americas.py`, `scripts/spatial.py`, `audit_counts/findings.md`, `audit_counts/log.md`, saved count parameters and results, and the existing `audit_tree_proto/` report, literature record, prototype and failures. Read `.cache/tree_lit/tree_averaged.txt` for Kirshner's tree construction and zero/positive application, and `.cache/sources/rsos.xml` for the 2016 article title. The parent task handles separate official rules and fresh novelty checks.

The first baseline replay was run with the shell in `.`. It imported `audit_americas`, whose `series.py` opens `evidence/table1.csv` relative to the working directory. It failed immediately with `FileNotFoundError: evidence/table1.csv`. Repeating from `PC-6727` fixed the working directory.

The successful replay used the following command from `PC-6727`. It reads the saved iid parameters and recomputes the likelihood before independently refitting the five positive-only baseline families.

```sh
env PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B - <<'PY'
import sys, json
from pathlib import Path
import numpy as np
root=Path.cwd()
sys.path.insert(0,str(root/'scripts'))
from audit_americas import brazil
from counts import SpatialCounts
from classical import fit
v,overview=brazil()
x,y,c=v['pop'],v['aids'],v['coordinates']
p=json.loads((root/'audit_counts/best_parameters.json').read_text())['aids_full_join_zero']['iid_params']
m=SpatialCounts(x,y,c)
print('data',len(x),'zero',int(sum(y==0)),'recorded_zero',overview['aids']['zero_observed'],'absent',overview['aids']['n_absent'],'sum',sum(y))
print('iid_refit_replay_ll',sum(m.likelihood(np.array(p))))
positive=y>0
for name in ['L2','L','G1','G','P']:
 f=fit(x[positive],y[positive],name)
 print(name,'beta',f.beta,'ll',f.loglik,'bic',f.bic(sum(positive)))
print('duplicate_coordinates',len(c)-len(np.unique(c,axis=0)))
PY
```

The replay found 5,565 rows, 3,753 zeros including 2,560 explicit zeros, 1,193 absent AIDS rows, and 12,105 municipal deaths. The saved iid parameter likelihood was −5317.655729049114. Positive-only reference BICs were 6475.601470670179 (L2), 6336.670448773944 (L), 8367.391857781502 (G1), 7670.9756929901505 (G), and 8964.011855748733 (P). All 5,565 coordinates were distinct.

## Model, comparisons and checks

Created `fit.py`, `rounded_reference.py`, `person_reference.py`, `recorded.py`, `verify.py` and `calibrate.py`. The explicit mathematical definitions, all parameter vectors, optimization bounds, starts, observation channel, results and limitations are in `report.md` and the scripts' output JSON files. Full and recorded-row model fits each use the four saved iid parameters for the independent replay, three free-tree starts, and two beta-one starts. The exact final full-frame parameter vector is `[-1.0258440149703425, 1.3073770332813472, 0.46960155622699096, 0.1989685387193413, 1.184373403981512, 1.787110952087266]`.

Commands from `PC-6727` were as follows. The first version of `person_reference.py` was run once, then extended with the independent finite-enumeration and alias-tail checks and run again using the same command. Both numerical person scores agreed. Output redirections below record the final run.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=python3
$PY -B audit_tree_fit/fit.py > audit_tree_fit/run_output.json 2> audit_tree_fit/run_errors.log
$PY -B audit_tree_fit/rounded_reference.py > audit_tree_fit/rounded_reference_output.json 2> audit_tree_fit/rounded_reference_errors.log
$PY -B audit_tree_fit/person_reference.py > audit_tree_fit/person_reference_output.json 2> audit_tree_fit/person_reference_errors.log
$PY -B audit_tree_fit/recorded.py > audit_tree_fit/recorded_output.json 2> audit_tree_fit/recorded_errors.log
$PY -B audit_tree_fit/verify.py > audit_tree_fit/verification_output.json 2> audit_tree_fit/verification_errors.log
$PY -B audit_tree_fit/calibrate.py --count 3 --label calibration_trial > audit_tree_fit/calibration_trial_output.log 2> audit_tree_fit/calibration_trial_errors.log
$PY -B audit_tree_fit/calibrate.py --count 199 --label calibration > audit_tree_fit/calibration_output.log 2> audit_tree_fit/calibration_errors.log
```

The first six commands completed. The 199-draw calibration wrote draws 0–143, then draw 144's first optimizer start returned `ABNORMAL_TERMINATION_IN_LNSRCH` and caused the script to stop. Its log likelihood at that unsuccessful point was −5416.420915260064. The traceback is retained in `calibration_errors.log`. Added a resume option and a retry using two alternate starts when a simulated refit fails, preserving the existing completed draws. The exact continuation command was

```sh
$PY -B audit_tree_fit/calibrate.py --count 199 --label calibration --resume >> audit_tree_fit/calibration_output.log 2>> audit_tree_fit/calibration_errors.log
```

The retried draw 144 converged with log likelihood −5416.420915275038, and draws 145–198 completed. All 199 final saved refits report success. The first three final draws agree with the separately saved trial run for data summaries, diagnostics, fitted beta and likelihood. The inverse Frank interval sampler was checked against 300 independent 60-digit CDF evaluations and had maximum absolute error $7.78\times10^{-16}$.

Finally used Python `ast.parse` on all six scripts, verified that draw numbers and seeds are contiguous and unique, checked every final fit success flag, independently recomputed all three exceedance counts from the CSV, and checked that the initial three-draw replay agreed. The final refitted add-one p values are 0.025 for $K_3$, 0.005 for signed $I_{16}$ and 0.025 for squared $I_{16}$. The outcomes and limitations are in `report.md`.
