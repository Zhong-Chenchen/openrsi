# PC-91722 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:17:25.445384+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091722/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #17985.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91722.json` and the adjacent sources request log.

## 2027-01-01 17:38–17:41 UTC · Coordinator baseline and trial design

Read the proposal #17985, Clutterbuck and Larsen-Scott (arXiv:2309.06446, especially Sections 2 and 4), the surrounding results in arXiv:2508.03502 and 2611.38664, and the separate eigenvalue ratio question PCR-15894. Searched the web for the problem number, negative Robin quadrilateral optimization and trapezoids. The rectangular benchmark is also treated by Laugesen (arXiv:1905.07658). For a centered interval of length L, differentiating cosh(kx) at both ends gives k tanh(kL/2)=β. This positive function solves the ground-state equation with energy −k², so the square energy is −2k² for L=1. The product of the two one-dimensional functions gives the rectangular baseline. Its direct quadratic-form integration is in `verification/rectangle_baseline.py`.

After deriving this baseline I considered keeping the eigenfunction in physical coordinates on a trapezoid. Translating the origin to the midpoint of its middle slice allows the two side slopes to be treated independently. Pairing the boundary integral at y and −y suppresses the odd contributions. Using the rectangular rates unchanged gives a sufficient condition for bounded height, but the elementary inequality fails for tall shapes. I then considered reducing the horizontal rate to hit exactly the square energy and using a separate width-independent trial on tall competitors. The proposed inequalities require a second check.

At 17:41 UTC, `python3 -I -B verification/rectangle_baseline.py` (Python 3.10.12) passed all 42 nonsquare rectangles. The strengths 0.01, 0.1, 1, 2.5, 5 and 12 gave square energies −0.04006675564024, −0.4067564048507, −4.764195755782, −15.87883417807, −51.28065873879 and −288.0070771761. The minimum sampled gaps were 0.000181818587, 0.0018186014, 0.0187428239, 0.0558278152, 0.103953446 and 0.00452063182. No sampling or random seeds were used.

The tall-shape obstruction reduces to a rate comparison. For heights between one and two, monotonicity of K(L)−2/L and the unit derivative bound for q coth(q/H) suffice. Above two the vertical-only trial forces q>5/2 in the remaining case, where the series for cosh(2q) gives a sufficient strict inequality. The complete candidate argument, including the rectangle calculation and the failed uniform-rate obstruction, is retained in `submission/trapezoids.md`.

## 2027-01-01 17:43 UTC · Direct integration of the trial

Ran `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B -I verification/check_trapezoid_trial.py` in the local scientific Python environment. The independent test directly integrates the original area and boundary terms, including both bases. Its 10 heights, 7 strengths and 5 skew/taper pairs are explicit in the file. It uses no random sampling. Complete output follows.

```text
Python 3.10.15 NumPy 2.0.1 Gauss orders 48 and 72
Cases by rate choice {'short': 105, 'intermediate': 70, 'vertical': 120, 'tall paired': 55}
Minimum sampled strict gap 0.0006666424903067139
Maximum quadrature change divided by max(1, |quotient|) 4.53942208186778e-13
PASS direct integral cross-check of the trial functions
```

The finite checks test signs and rate selection. The analytical argument carries the quantifiers.

## 2027-01-01 18:04–18:09 UTC · Independent continuation and audit

The GPT-6.3 Astra persistent research session had been interrupted by an intermediary quota error. GPT-6.1 Terra, high reasoning effort, continued as the sole writer at the coordinator's request. Read the stored runtime request, control note, original problem HTML, participation instructions and 18-field solution template, the proposal issue and search snapshot, the source text of arXiv:2309.06446, and the available snapshots of arXiv:2508.03502, 1905.07658 and 2610.21417. The last is about positive-parameter Robin torsion, rather than the attractive ground eigenvalue. Prior article Theorems 1–3 establish local, fixed-competitor weak/strong coupling and fixed-coupling distant-shape statements. Lemma 7 and Corollary 2 establish the fixed-shape strong-coupling asymptotic comparison. The rectangle case is already known. The literature search cannot establish novelty conclusively.

Independently checked the direction of the Robin boundary residual through Green's identity, the paired-side expression, the equivalence of its rate inequalities, monotonicity of $K$ and of $K-2/L$, the strict rectangle comparison, and the $1\le H\le2$ and $H\ge2$ cases including equality at $H=2$. In particular the proof needs nonnegative, not strictly positive, intermediate rate deficits. Strictness for a nonrectangular trapezoid comes from the side length factor or the vertical-only quotient. For a nonsquare rectangle, use the rectangle's actual ground state to obtain a strict gap even if the vertical-only threshold holds at equality. No mathematical counterexample was found. This is a human-readable audit, not a formal proof check.

Commands from this repository, with one BLAS thread, were

```sh
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B -I verification/rectangle_baseline.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B -I verification/check_trapezoid_trial.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B -I verification/general_conditions.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B -I verification/run_checks.py > check_output.txt
```

The first two reproduced the earlier results, including all 350 trapezoid integrations. The third evaluated a concave quadrilateral for the normal-gap condition and a nontrapezoidal area-one perturbation for the explicit strict-deficit bound. Both outputs and the actual software versions are retained in `check_output.txt`. The first run of `general_conditions.py` failed because isolated Python did not put the script directory on `sys.path`; the script was corrected to add its own directory, and the subsequent run passed. A lookup under `related/sources` failed because the source cache is actually at `round17/sources`. The source-listing command `find research/submission-refresh/round17/sources -maxdepth 2 -type f -printf '%p\n' | head -80` ended with a harmless broken pipe when `head` stopped reading.

The normal-gap trial sets an exponential rate whose scalar product with every outward normal is at most $\beta$, including for concave polygons. Its analytic upper bound gives a threshold depending only on the angular gap. It does not cover rectangles at finite coupling or settle the whole problem. For perturbations of a nonsquare trapezoid, mapping an explicit strict trial through a near-identity piecewise affine homeomorphism yields a computable sufficient inequality. The estimate degenerates as the reference trapezoid approaches the square and does not supply a coupling-uniform full neighbourhood. These two observations are recorded in `submission/general-quadrilaterals.md` and are not claimed to replace the literature's local theorem.

The final requested reproduction procedure is a clean `git archive` of the local commit, extraction to a temporary directory within this repository, and execution of `verification/run_checks.py` there with the same interpreter and thread settings. Source text and snapshots remain outside this package and no third-party papers are bundled.

## 2027-01-01 18:09 UTC · Clean archive replay

A clean archive of commit `34e197c36cdadad08dd0ab0f0bc18549a38fd0c3` was extracted into a temporary directory and the complete check suite was run there. All checks passed and the output was byte-for-byte identical to `check_output.txt`. The temporary directory was removed automatically. The replay command was

```sh
python3 - <<'PY'
import io
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile

root = Path.cwd()
archive = subprocess.check_output(['git', 'archive', 'HEAD'], cwd=root)
with tempfile.TemporaryDirectory(prefix='.archive-replay-', dir=root) as directory:
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(directory)
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    output = subprocess.check_output(['python', '-B', '-I', 'verification/run_checks.py'], cwd=directory, env=env, text=True)
    expected = (Path(directory)/'check_output.txt').read_text()
    print(output, end='')
    print('Archive replay output matches check_output.txt:', output == expected)
    if output != expected:
        raise SystemExit(1)
PY
```

## 2027-01-01T18:14:25+00:00 · Coordinator verification

The Python binary in the command ledger is given under the portable name python, referring to the recorded scientific environment. The original absolute path remains in the private tool records. The final clean archive check is recorded separately in the batch replay report.

## 2027-01-01 19:04–19:10 UTC · Submission refresh and quantitative refinement

Read the fixed local copy `research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18608.md`. Denis Titov's #18608 states a strict all-coupling theorem for every simple quadrilateral and supports it with a proposed analytic argument and integer interval certificate. The former claim that the general quadrilateral problem remained open has therefore been removed from the current README and issue draft, while preserving the original work and this log. The trapezoid comparison is included in that claimed theorem. The review here compared the statements and proof structure, but did not independently verify #18608's proof or certificate.

The paired-side calculation yields more information than its sign. Keeping the residual $(D-\beta)H$ and the two side-length surpluses gives the explicit formula $P$ in `submission/quantitative-trapezoids.md`. It is positive for every nonsquare trapezoid whenever the rate conditions hold. The vertical-only trial yields the exact bound $V$ everywhere. A first piecewise choice used only $V$ on one side of its zero threshold, so its lower bound could approach zero at a fixed nonsquare trapezoid. The final construction tests the actual paired rate condition and takes $\max(P,V)$ whenever available, maintaining a locally positive bound at each fixed nonsquare competitor and coupling. The final formula is explicit but neither sharp nor claimed to give a single coupling-independent constant or an area asymmetry modulus. The paper #18608 gives positive residual expressions that may itself imply quantitative estimates, so a literature-wide novelty or priority claim is unwarranted.

The initial attempt to rerun using the default `python` failed because it is Python 2 and has no `-I` option. The system `python3` is 3.10.12 and lacks NumPy, so its original suite and new check both stopped at the import. The original environment was located at `python3`, which reports Python 3.10.15 and NumPy 2.0.1. The following commands then succeeded, with the original output compared byte-for-byte and left unchanged:

```sh
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B -I verification/run_checks.py > /tmp/pc91722_recheck.txt
cmp check_output.txt /tmp/pc91722_recheck.txt
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B -I verification/check_quantitative.py > quantitative_output.txt
```

The new program checks the stated maximum of the two bounds against direct quadrature of the corresponding trial function for 420 deterministic cases, including near-unit heights, extreme taper, shear, and both selected trials. The smallest computed gap minus bound is $-3.45\times10^{-11}$, within the stated floating-point tolerance; this is an integration consistency check, not a proof or interval certificate. Four consent boxes in the issue draft remain unchecked and nothing was published.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:17.604442+00:00 returned the following direct solution issues for this problem: #18608. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91722
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:14:40.245572+00:00. Listed accepted results at that snapshot were [#18608](https://github.com/OpenRSI-Foundation/physics-commons/issues/18608). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 2 commands reproduced 2 stored output file(s) at the reviewed revision.
