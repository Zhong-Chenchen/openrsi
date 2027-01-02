# PC-91684 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:17:22.307564+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091684/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #15313.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91684.json` and the adjacent sources request log.

## 2027-01-01T18:27–18:31 UTC · Six-channel product family

Read the local problem HTML, join instructions, related-record snapshot, group brief, A5 audit and prior Terra review, plus the original text of arXiv:2609.19904v2 §§3.4, 5.1 and arXiv:2002.11125 header and §8.1 from the local sources directory. The first recursive file search used `rg --files` without `--hidden`/`--no-ignore` and missed ignored research paths. Reading explicit paths resolved this. `cat AGENTS.md` found no such root file. Running `git status` at the workspace root failed because the workspace contains separate Git repositories. `git status --short` in PC-91684 showed the earlier untracked terra/ directory.

Ran `python3 research/submission-refresh/round17/audit-91684/a5.py` from the workspace root. It reproduced 25 rational entries and exact orthogonality. Copied that program to `submission/a5_baseline.py` for an independent archive replay. It is a categorical five-channel calculation, not a CFT counterexample.

Derived the six-channel tensor-product family and its field containment from the cited explicit three-channel formula. First considered an ambient Q(ζ_2k) bound, which does not follow directly from the exponent differences for all k. The stronger Q(ζ_k) bound follows by expressing odd quantum integers, [2]² and [6]/[4] in ζ_k. For k=8 the script confirms N=12, illustrating why the weaker ambient bound is insufficient without further work. At k=6, N=36 and the exponents are (−35, −17, −11, 7, 73, 91)/36. The Wronskian argument uses distinct actual leading powers even when some differ by integers.

Commands from PC-91684: `python3 submission/a5_baseline.py > check_output.txt` and `python3 submission/check.py >> check_output.txt`. Both succeeded. The second checks k=6,...,16 in exact Q[t]/(Φ_k), verifies all squared matrix row sums and checks the six exponent denominators. Its first invocation was repeated unbuffered to see progress and completed successfully. The recorded complete outputs are in check_output.txt. The general proof relies on the source formula, not finite checks. No external publication or communication was performed. Source names were corrected against the actual 2002.11125 title page.

Archive verification: `mkdir -p /tmp/pc-91684-archive-replay && git archive HEAD | tar -x -C /tmp/pc-91684-archive-replay`, then in that directory `python3 submission/a5_baseline.py > /tmp/pc-91684-replay.txt` and `python3 submission/check.py >> /tmp/pc-91684-replay.txt`, followed by `diff -u check_output.txt /tmp/pc-91684-replay.txt`. The archive contained neither the original research directory nor its source files and the diff was empty. Python's SymPy version was 1.13.2. The source proof depends on the published crossing formula; the computation is a finite consistency check and not a derivation of that formula.

## 2027-01-01 UTC · Coordinator review

I checked the six distinct leading exponents, the ratios of even quantum numbers, and the divisibility argument using the exponent difference (k−2)/k. The proof is restricted to the indicated tensor products. The coordinator inspected the session model metadata and the study materials. Clean snapshot command from the parent directory: `python3 -B research/submission-refresh/replay17.py 91684`. Each execution saves its revision, commands, statuses, stdout, stderr and byte comparison in the timestamped round17 replay directory.

## 2027-01-01T19:11 UTC · Single minimal-model and all-label arithmetic

Read pinned `research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18480.md`; it claims a seven-channel general rational-CFT counterexample and expressly excludes the minimal-model restriction. The exact physical normalization and nonvanishing assumptions used in the conditional result are not verified here.

Added `submission/minimal.md`, which first proves the three-channel field inclusion for (1,3) in a single unitary diagonal minimal model using the previously inspected explicit matrix. It then proves a q-6j squared cyclotomic lemma and all-Kac-label exponent divisibility. The physical all-label extension remains conditional and the assumptions are written explicitly. Added `submission/minimal_check.py`, independently evaluating the stated algebraic Racah sum for all m with L=4,...,10 and testing exponent divisibility for all Kac labels with k=4,...,30. Run `python3 submission/minimal_check.py > minimal_check_output.txt`. The first run exposed that q→−q does not define an automorphism of Q(ζ_2L) when L is odd; the check was corrected to perform it for even L, and the proof covers odd L directly. An initial exponent-check label bound was corrected against the fusion rule before the recorded successful run. The original check output was not modified. No external publication or communication was performed.

Replayed the original two commands into `/tmp/pc91684-current-replay.txt` and compared it with `check_output.txt` using `diff -u`; the output was identical.

## 2027-01-01 UTC · Status correction

The January 1 refresh lists #18480 as a pending submission. The attribution in the minimal-model note and the issue draft was corrected to describe its general-CFT counterexample as a claim under review. The calculations here concern the restricted minimal-model case and the product family.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:34.820017+00:00 returned the following direct solution issues for this problem: #18480. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91684
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:14:57.895546+00:00. Listed accepted results at that snapshot were [#18480](https://github.com/OpenRSI-Foundation/physics-commons/issues/18480). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 3 commands reproduced 2 stored output file(s) at the reviewed revision.
