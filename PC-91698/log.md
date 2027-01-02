# PC-91698 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:17:32.484089+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091698/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #17956.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91698.json` and the adjacent sources request log.

## 2027-01-01T18:24–18:29Z · Clifford-orbit proof and exact finite diagnostics

The assigned research session read `join.txt`, the PC-91698 proposal and page snapshot, `related/PC-91698.json`, `chosen.json`, and source text for arXiv:2612.44921, 0906.3195, 2601.00511 and 2410.06760. The nearby PCR-8731 record and README and PCR-11999 README were inspected. The proposal defines coefficient sequences modulo translations by two sites, and asks for a Haar-almost-everywhere conclusion. The earlier paper states the fixed-support theorem and the special Clifford gate but leaves quasilocal tails open. PCR-8731 is about Jordan blocks of a different transfer operator, and PCR-11999 treats a different four-state-per-cell drive.

Commands included `cat research/submission-refresh/round17/refresh-20270101T171655Z/join.txt`, `cat research/submission-refresh/round17/related/PC-91698.json`, `cat research/submission-refresh/round17/sources/i8731-README.md`, `cat research/submission-refresh/round17/sources/i11999-README.md`, `head -120 research/submission-refresh/round17/sources/2612.44921.txt`, `rg -n -i 'theorem|conservation|local conserved|exponential|brick|support|quasilocal' research/submission-refresh/round17/sources/2612.44921.txt`, and `pdftotext -layout research/submission-refresh/round17/sources/2612.44921.pdf -` to inspect Eq. (6).

Two initial inspection commands failed harmlessly. `python -c 'from bs4 import BeautifulSoup; ...'` failed because `bs4` is unavailable. The full issue statement was instead read from `discussion-17956.json` with `PYTHONIOENCODING=utf-8 python -c ...`; an earlier attempt without that environment setting failed on non-ASCII text. A root-level `git status --short` failed because this workspace contains individual per-problem repositories. `git -C PC-91698 status --short` correctly accessed the target repository.

The baseline was reproduced by showing every translation class at the explicit Clifford gate has an infinite orbit. A stronger Laurent-polynomial wedge calculation bounds the time separation of any two length-`L` points on one orbit, and the Dirichlet path spectrum then gives a polynomial residual bound. A comparison construction using a finite path eigenvector gives matching order. A separate signed-permutation argument rules out every square-summable invariant coefficient sequence. The proof and its limitations are in `submission/proof.md`.

The standard-library diagnostic was run with `python3 -B -I PC-91698/submission/check.py`. It checked 8,190 labels across length cutoffs 1–6, found the stated identity and separation bounds, and exited successfully. The complete output is `check_output.txt`. This finite diagnostic is not an arbitrary-length proof and does not determine the gate's Haar-generic behavior. No official checker is supplied for this expert-reviewed problem.

Research and proof: Codex GPT-6.1 Terra, high reasoning effort. The coordinating session identified the target, collected the source snapshots and plans independent review. No external issue or other publication was created.

## 2027-01-01 UTC · Coordinator review

I checked the wedge argument: the two components of each vector have supports in one common interval, so both products in the determinant lie in the same sum interval even after independent translations. The Dirichlet estimate uses the full residual and the local change of basis preserves each translated support shape. The coordinator inspected the session model metadata and the study materials. Clean snapshot command from the parent directory: `python3 -B research/submission-refresh/replay17.py 91698`. Each execution saves its revision, commands, statuses, stdout, stderr and byte comparison in the timestamped round17 replay directory.


## 2027-01-01T19:10–19:15Z · Comparison with #18623

Read `../research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18623.md`. Its reference gate and this project's gate are identical under uniform on-site Clifford conjugation and a global phase. A preliminary numerical search among 24 one-qubit Clifford elements found the conjugator. `python3 -B -I submission/compare_18623.py --max-length 7` independently confirms the exact identity with Gaussian integers, verifies the improved finite return bound, and computes exact path lengths for `L=1,...,7`. Results are saved separately in `comparison_output.txt`. The original `python3 -B -I submission/check.py | cmp - check_output.txt` passed byte-for-byte. An initial isolated-mode invocation of the new script failed because `-I` excludes the script directory from the import path; the script now loads the existing check module by explicit file path.

The old square-summable absence and order-`1/L` result are already covered by #18623. The new all-length last-return bound is `floor((L+1)/2)` periods, compared with the #18623 cutoff `L+5`. The exact finite graph gives the optimal residual at every specified `L`; its complexity is exponential and no all-length closed formula for its longest path is asserted. See `submission/comparison_18623.md` for the proof and limitations. The original proof and output remain available. The issue's four consent boxes remain blank. No external submission or message was made.

## 2027-01-01 19:17–19:20 UTC · All-length equality

The odd-length candidate for one extra return forces both extremal wedge coefficients to survive. A new endpoint of the later CZ-transformed string is Z only, whereas the earlier string would have to propagate an X at that end to all future steps. This contradiction yields floor(L/2) at both parities. Sweeping the orbit of the single Z from exponent −floor(L/2) to +floor(L/2) at increments of two attains this bound. The earlier graph calculation suggested the pattern but supplied no general lower construction. See submission/exact_return.md. Ran `/usr/bin/python3 -B submission/exact_return.py > exact_return_output.txt` at both origin parities for signed exponents −256 through 256, covering all lengths 1 through 513. The diagnostics passed.

## 2027-01-01 19:23–19:26 UTC · Independent final audit

See [return-review/review.md](return-review/review.md) and [its log](return-review/log.md) for the proof audit and exact reproduction commands. The length-7 graph, both layer decompositions and extremal family through cutoff 513 passed. The additional attempt with isolated imports for exact_return.py failed because its sibling module was unavailable under -I. The documented command `python3 -B submission/exact_return.py` passed.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:44.832111+00:00 returned the following direct solution issues for this problem: #18623. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91698
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:15:08.745354+00:00. Listed accepted results at that snapshot were [#18623](https://github.com/OpenRSI-Foundation/physics-commons/issues/18623), [#19309](https://github.com/OpenRSI-Foundation/physics-commons/issues/19309). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 3 commands reproduced 3 stored output file(s) at the reviewed revision.

Kuang [#19309](https://github.com/OpenRSI-Foundation/physics-commons/issues/19309) proves a gap at bounded occupied-cell count with arbitrary spatial gaps for Haar-almost every gate. Our sharp constants concern finite interval length at the specified Clifford gate. The raw file host timed out. We retrieved the pinned files through GitHub’s contents API and checked the following texts.

- [#19309 manuscript](https://github.com/fykuang02/open-problem/blob/28476f50b25c300a538b71dd9af07534771a0345/problems/PC-91698/README.md), SHA-256 `8e6526fd8e186d663959e228623616a2eee3b45cddc2e5ebb6edf733e1d08a3f`.
