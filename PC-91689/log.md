# PC-91689 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:17:38.795067+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091689/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #15762.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91689.json` and the adjacent sources request log.

## 2027-01-01T18:04:23Z–18:09:51Z · Continuation after session interruption

The coordinator provided `research/runtime/PC-91689.json` and `research/control/r17-91689-splitter.txt`. The current session opened those files, `log.md`, the local official `join.txt`, `pc-91689.html`, `issues-91689.json`, `solution.yml`, the related-results index, the proposer comments, `covariance1.json`, `covariance2.json`, `record-PCR-5848.json`, `pinned/i5848-README.md`, `pinned/i3722-README.md`, `thread-PCR-3722.json`, selected passages of `2612.43831.txt` and selected passages of `hexagon-2612.01035v1.txt`. These are the actual local snapshots downloaded by the coordinator. The project root is not a Git repository, while this problem directory is an independent repository. One attempt to list `related/sources` failed because the correct location is `round17/sources`. No fresh external search or freshness claim was made in this continuation. The full tool calls and outputs are preserved in the native session.

The original issue was revised after the maintainer identified the public nonnegativity proof. The accepted PCR-5848 record explicitly says the local lower bound was read but not confirmed. It is not a proof of this problem. Lian's Theorem 1.1 supplies a weighted tight-frame entropy inequality and Theorem 4.5 its dissipation identity. Appendix B of the original article reports Fock-truncated numerical evidence rather than a full-space nonlinear result.

The three-direction decomposition was supplied by the coordinator, and the present continuation derives the fidelity consequence in `submission/proof.md`. The proof uses $\operatorname{KL}(f\Vert\gamma)\ge-\log (\int\sqrt{f\gamma})^2$ and the candidate pure Gaussian whose short-axis phase matches the input. Because balancing forces $\operatorname{Cov}(Q_0,P_0)=0$, its assumed quadratic phase actually has zero quadratic coefficient. The limit at $\delta=1/2$ is unresolved, as is the arbitrary-phase case. We checked the sign in $[Q_0,P_0]=-is$ and allow the harmless reversal needed to obtain the standard orientation. The conditional-information proof follows the coordinator's beam-splitter proposal and uses the public fixed-quadrature dual inequality. Rigorous outside review of conditional entropy regularity remains desirable.

Baseline order limitation: the initial Gaussian baseline and non-Gaussian illustration were run together after the candidate analytic argument had already been found, rather than before the incremental work. The exact Gaussian identities were checked analytically and numerically, but this does not reproduce the full Fock spectrum reported in the original paper. This limitation is recorded instead of claiming that the requested prior baseline sequence was followed.

Commands used for the reproducible checks, all from this directory, with no random seed and one BLAS thread:

```
python -c 'import sys,numpy,scipy; print(sys.version); print(numpy.__version__,scipy.__version__)'
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B submission/verify.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B submission/independent.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B submission/verify.py > check_output.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B submission/independent.py >> check_output.txt
```

Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1. Inputs are two Gaussian components with widths 1 and 3 and weights 1 and 0.7, rescaled to short-axis variance 1/2; $\delta=0.01,0.10,0.30,0.49$. The baseline margin was at most $2.7\times10^{-15}$ in absolute value. The independent grid used interval $[-12,12]$ with 2,401 points and matched the four margins to the shown 12 decimal places. Complete output is in `check_output.txt`. Agreement is a numerical cross-check only.

The phase-restricted estimate is a partial result, not a universal resolution. We did not independently verify every detail of the cited one-mode kernel theorem, nor establish publication priority. The independent script verifies examples, not the underlying cited theorem. Full source files and other contributors' private data are not included in the local package. The issue draft leaves all author consents and external links open for the user.

## 2027-01-01T18:10:25Z–18:11:00Z · Archive replay and attribution

Committed the first version as `b9ad39f78c7c079099c193f02f9b2193349035b7`. Exported it with `git archive HEAD | tar -x -C /tmp/pc91689-clean-replay` and reran both one-thread Python commands from the extracted tree, directing their combined output to `/tmp/pc91689-clean-replay/replay.txt`. `diff -u` against the archived `check_output.txt` produced no differences. The tree was clean at that checkpoint. The coordinator then confirmed that the main session used GPT-6.3 Astra persistent and that two assisting sessions used GPT-6.1 Terra high; the issue draft has been corrected accordingly. The final archive replay is reported to the coordinator after this update.

## 2027-01-01T18:14:25+00:00 · Coordinator verification

The Python binary in the command ledger is given under the portable name python, referring to the recorded scientific environment. The original absolute path remains in the private tool records. The final clean archive check is recorded separately in the batch replay report.

## 2027-01-01T18:43Z–18:47Z · Fock baseline and second variation

The continuation used eva-2/gpt-6.1-terra with high reasoning. Initial checks were `pwd && git status --short && rg --files -g 'AGENTS.md' -g '*91689*' -g '*5848*' -g 'log.md' -g '*round17*'`, yielding this repository, a clean status, and `log.md`. The repository had HEAD `2564a3e`; `ls -la`, `git log -5 --oneline`, `rg --files | head -100`, and reads of `submission/proof.md`, `submission/data.md`, `README.md`, `issue.md` and `log.md` preceded changes. The source snapshot and original article Appendix B were examined with `rg` and `sed -n '516,544p;809,850p' ../research/submission-refresh/round17/sources/2612.43831.txt` and `sed -n '60,85p' ../research/submission-refresh/round17/refresh-20270101T171655Z/pc-91689.html`. An overbroad `rg -n '91689|5848'` on the entire snapshot produced excessive output; subsequent reads were narrowed.

First execution `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B submission/fock_spectrum.py` failed with `SyntaxError` at the `@` matrix operator. `which python python3 && python --version && python3 --version && python3 -c 'import numpy,scipy; print(numpy.__version__,scipy.__version__)'` showed `/usr/bin/python` 2.7.18, `/usr/bin/python3` 3.10.12 and missing NumPy. The prior archive report identified `python3` as the recorded Python 3.10.15 scientific environment. No installation was needed.

An initial finite-difference matrix calculation gave spurious negative eigenvalues near -1 because the entropy second-moment term omitted off-diagonal Fock matrix elements. The first positive eigenvalue was 3.98926235 at $r=0.05$, with four purported near-zero eigenvalues `[-0.024055 -0.01489 -0.013825 -0.011518]`. At $r=2$, these became `[-1.043781 -0.801636 -0.776146 -0.523313]` and the first positive value was 6.14197505. Reinstating the full quadrature second-moment matrix restored the four null directions and produced the results in `fock_output.txt`. The cutoff is 16, quadrature order is 100, $r$ is equally spaced from 0.05 to 2 in eight points, finite-difference steps are $10^{-4}$ and $5\times10^{-5}$. These are a reproducible baseline, not the unspecified original eight exact points. The final script also checks exact entropy integrals for three finite-amplitude perturbations and compares them with the quadratic coefficient. The larger errors at $r=2$ reflect cancellation and finite-step effects and are printed rather than hidden.

The analytical calculation subsequently gave the untruncated closed-form spectrum (6) and gap 4, on the form domain with finite number expectation, and the finite-Fock directional Gaussian-infidelity expansion. These do not supply a uniform nonlinear remainder or settle the original question. The $r=0$ correction is nonsmooth and is handled only as a one-sided spectral limit. The original `check_output.txt` and all earlier log entries are preserved. No external publication was attempted.

Commands for the new numerical check and prior checks, from this directory:

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/fock_spectrum.py > fock_output.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/verify.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/independent.py
```

Clean-archive replay of `7db38dc2fbd9d49219f6d3725f8f202074fa3dff` used `git archive HEAD | tar -x -C /tmp/pc91689-spectrum-replay`, followed there by the three commands above. `diff -u` found no differences against either `fock_output.txt` or the original `check_output.txt`; all commands exited successfully and the working tree was clean. The present log update is followed by a new commit and replay, with its final revision and result reported separately to the coordinator.

## 2027-01-01T19:04Z–19:08Z · Public full-solution comparison and optimal local gap

Read the local pinned `round1702/refresh-20270101T190115Z/pinned/18478.md` and its issue snapshot. Submission #18478 claims the full existence result and gives a fixed-mode Hessian, but no explicit global constant. Its long proof was not independently checked in full. The new contribution is the exact minimization over every non-Gaussian Fock degree and the resulting upper bound $C_*\le4$, proved in `submission/proof.md`. The comparison uses the prior closed-form spectrum, $|T_n(t)|\le1$, and a fixed-direction perturbation followed by a diagonal choice of amplitudes. The latter is an existence-defined approaching family, with no claimed uniform remainder. The issue draft now credits #18478 and retains all four unchecked consents. No claim of an explicit positive global lower bound or priority over unexamined work is made.

The new independent deterministic check uses 160-point Gauss–Hermite quadrature, Fock degrees 3–60 and finite amplitudes 0.002 and 0.001. Its first execution revealed a state-vector dimension mismatch (six versus seven), corrected before recording the output. Run from this directory with

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/sharp_gap.py > sharp_gap_output.txt
```

The calculations agree with the exact spectral minimum and illustrate the perturbative limit, but do not establish the infinite-dimensional proof. The earlier output files are preserved. The earlier two check scripts and the Fock check were rerun against their stored outputs. No external publication was attempted.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:21.028870+00:00 returned the following direct solution issues for this problem: #18478. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91689
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:14:43.778232+00:00. Listed accepted results at that snapshot were [#18478](https://github.com/OpenRSI-Foundation/physics-commons/issues/18478). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 4 commands reproduced 3 stored output file(s) at the reviewed revision.
