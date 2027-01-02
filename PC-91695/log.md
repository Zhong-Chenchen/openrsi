# PC-91695 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:17:12.522926+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091695/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #16489.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91695.json` and the adjacent sources request log.

## 2027-01-01 17:51–17:54 UTC · Terra baseline, retained from the previous session

The previous research session read the problem proposal and its comments, the Physics Commons instructions, the local accepted-results and all-state issue search snapshots, Yang and Gao–Yuan–Yao. It first attempted a `python - <<'PY'` pathlib reader and failed because that `python` was an old interpreter without `pathlib`; the session then used the designated scientific Python 3 environment. It located the papers' relevant sections with `rg -n -i 'S42|S73|S75|theorem 3|supplementary (note|section) XIV|reed.muller|arbitrary'` on the two locally saved paper texts, and read Yang's S2/S4 and Gao et al.'s theorem and supplement using `sed`. The earlier session created an exact 15-bit enumeration and tested the `p=1/100`, `0<=q<=p` comparison by Bernstein coefficients. It also derived the four numerical sufficient exclusion thresholds reported in `submission/proof.md`. The program is preserved as `submission/baseline.py`. At q=0 and q=p the RM acceptance was 0.8687715890028912 and 0.860090333670424, and the conditional errors were 2.88680074168845e-05 and 3.608768396532329e-05. The previous session did not prove an arbitrary-stabilizer converse.

## 2027-01-01 18:10–18:15 UTC · Continuation

Read the control handoff, previous note, previous Python and log, original proposal and comments, paper extracts, local issue search and the official issue template. An attempted `cat` of the original proposal JSON in the refresh snapshot failed with `No such file or directory`; it was present in the adjacent `sources` directory, and was read there. The original issue establishes the allowed adaptive operations, the strict positive input rates, and the loss `p_out/p_min`.

Replayed the previous enumeration with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 <scientific-python> research/submission-refresh/round17/audit-91695/branches.py`; all assertions passed and the complete run is retained in `check_output.txt` as the second program's output. Reviewed the distinction between a symmetrized branch and a general mixture. The average of joint errors divided by the average of acceptances is an acceptance-weighted average of the fifteen actual conditional errors at the extremal batches.

Checked the available symbolic system with `<scientific-python> -c 'import sympy; print(sympy.__version__)'`, which returned 1.13.2. Explored `t=p/(1-p)` and `l=q(1-p)/(p(1-q))` using exact SymPy factoring. Both cross products factor into a positive common term and a quadratic in `l` whose endpoint terms are positive and whose `l(1-l)` term has nonnegative coefficients throughout `0<t<1`. Factored `A_0-2 O_0` at `l=0,1`. This enlarged the branch comparison from the fixed one-percent cap to the entire `p<1/2` interval, with the original minimax implication for all caps at most 1/7. The exploratory file was removed after the exact identities were incorporated into the reproducible certificate.

Created `submission/check.py`, `submission/proof.md`, `README.md` and a local `issue.md`. The checker independently enumerates all 32768 masks, proves the displayed polynomial identities by exact expansion, verifies positivity conditions, samples twelve exact rational batches including `p=49/100`, and recovers Yang's formula at the original one-percent endpoints. Both scripts were run as

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 <scientific-python> submission/check.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 <scientific-python> submission/baseline.py
```

Full outputs are in `check_output.txt`. No official checker was supplied. The unrestricted protocol problem remains open and no publication was made.

## 2027-01-01 18:15–18:16 UTC · Archive replay

Committed the draft as `d818e23`. Exported it with `git archive HEAD | tar -x -C <fresh-temporary-directory>`, then ran both reproduction commands in the extracted directory and compared their concatenated output to `check_output.txt` with `cmp`. Both programs exited successfully and the output matched byte for byte. The final commit adds this archive record, after which the same archive replay is repeated.

## 2027-01-01 UTC · Coordinator review

The two assisting sessions used GPT-6.1 Terra. The draft now identifies them and uses the official checker wording. Local outputs remain in check_output.txt. The coordinator inspected the session model metadata and the study materials. Clean snapshot command from the parent directory: `python3 -B research/submission-refresh/replay17.py 91695`. Each execution saves its revision, commands, statuses, stdout, stderr and byte comparison in the timestamped round17 replay directory.


## 2027-01-01 19:20 UTC · Comparison with #18640

Read `research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18640-solution.md`, its pinned issue text, and the stored PC-91695 statement. Qian's single-batch reduction and `2^-64` all-protocol uniform cap complement the existing all-translated-syndrome comparison. Derived the stabilizer/product overlap bound by induction, tightened the Galois-norm lower bound to `b>2^-45`, retained the weight-dependent permutation ratio `f_k/f_j>=1/3`, and bounded the RM odd enumerator by `36z^3`. These give `δ<=2^-52` under the cubic classification and 14-input exclusion stated in the problem. The original one-percent question remains open.

Ran `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 submission/small_cap_check.py` from `PC-91695`; its output is retained in `small_cap_output.txt`. The original programs and `check_output.txt` remain independently replayable.

The system `python3` lacks SymPy, so the first attempt to run `submission/check.py` with it failed at import. Replayed all three scripts with `python3` (SymPy 1.13.2) and the two thread-limit environment variables shown in the README. The concatenated output of the two original scripts matched `check_output.txt` byte for byte, and the new script matched `small_cap_output.txt` byte for byte.


## 2027-01-01 19:35 UTC · Comparison with #18655

Read the complete pinned `research/submission-refresh/round1703/refresh-20270101T193104Z/pinned/18655-proof.md` and the #18655 issue in `issues-91695.json`. The odds bound `δ/(1-δ)<=2^-55` corresponds to the probability bound `δ<=1/(2^55+1)`. Titov also reports a one-percent certificate for a class defined by contraction paths, short marked Paulis, and fixed-mark support dimension at most four. The cited 5,301,093,920-case enumeration was not rerun here.

Combined Titov's `j<=7` first-acceptance bound with the independently proved overlap estimate. The permutation factor rises from `1/3` to `3/4`. Retaining `c^16`, where `c=cos²(π/8)`, gives `δ<=1/(1+48*2^48*c^16)`, including the simpler probability cap `δ<=2^-50`. Updated `submission/small_cap_check.py` with the exact rational `c<427/500` certificate. The requested one-percent all-protocol problem remains open.

From the project root ran `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 PC-91695/submission/small_cap_check.py > PC-91695/small_cap_output.txt`. This output records every assertion category. Original `check_output.txt` was not changed.

From `PC-91695`, replayed and compared the complete outputs with the following command. Both comparisons passed.

```sh
python3 - <<'PY'
import os
import subprocess
from pathlib import Path

environment = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
python = 'python3'
original = b''.join(subprocess.check_output([python, script], env=environment) for script in ('submission/check.py', 'submission/baseline.py'))
assert original == Path('check_output.txt').read_bytes()
new = subprocess.check_output([python, 'submission/small_cap_check.py'], env=environment)
assert new == Path('small_cap_output.txt').read_bytes()
print('Original scripts reproduce check_output.txt byte for byte')
print('Small-cap script reproduces small_cap_output.txt byte for byte')
PY
```

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:27.943560+00:00 returned the following direct solution issues for this problem: #18640, #18655. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91695
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:14:50.667693+00:00. Listed accepted results at that snapshot were [#18640](https://github.com/OpenRSI-Foundation/physics-commons/issues/18640), [#18655](https://github.com/OpenRSI-Foundation/physics-commons/issues/18655). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 3 commands reproduced 2 stored output file(s) at the reviewed revision.
