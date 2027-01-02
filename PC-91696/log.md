# PC-91696 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:17:15.663320+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091696/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #17953.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91696.json` and the adjacent sources request log.

## 2027-01-01 18:31–18:38 UTC · Local follow-up

Read the archived join.txt, problem HTML, all-state issues, accepted results, proposal and comments, source papers 2612.23626, 1004.3348, 1907.02469, 2410.23997, and the neighboring PCR-9488/3427/3521/4057 readmes and available records/threads under `research/submission-refresh/round17`. Direct accepted entries for PC-91696 or PC-091696 were `[]`. Proposal #17953 supplies the full statement. No official checker is supplied.

Command `python3` to import BeautifulSoup and parse the archived HTML failed with `ModuleNotFoundError: No module named 'bs4'`; the archived proposal JSON supplied the full text. Command `python3 -c 'import numpy; print(numpy.__version__)'` failed with `ModuleNotFoundError: No module named 'numpy'`, so the verification uses the Python standard library. A shell brace-expansion search under `sh` failed because the shell treated the braces literally; a subsequent `bash` search succeeded. These failures did not affect the proof.

Baseline reproduced in `submission/verify.py` using 121 exact cyclotomic exponent-count vectors. For nonzero quadratic coefficient counts are 21 at zero and 10 at every other residue, so the squared Gauss sum is exactly 11; for nonzero linear coefficient all counts are 11 and the sum vanishes. Output is preserved in `check_output.txt`.

Derived a dephased Fourier Jacobian bound from cycle spectral gaps, and an independent chirp autocorrelation bound from discrete Fourier transforms. An early estimate neglected a factor sqrt(11) from removing the row mean, leading to an unsupported proposed 1/33 radius. Correcting this yields a rigorous convenient rational radius 1/122. The separate vector radius is 1/11. See the derivation and explicit inequalities in `submission/solution.md`.

Read Corollary 1 of arXiv:1907.02469. In dimension 11, nine standard bases have a unique completion since 3 ≤ sqrt(11). This removes any local phase assumption on the final three bases. Result uses a known theorem and is not a global classification.

Verification command `python3 -I -B submission/verify.py` with finite-field modulus 23, 11th root 2, pseudorandom seed 91696, 200 trials, phase sampling in [-0.02,0.02]. Exact count and rank tests, numerical estimates and controls passed. Full raw standard output is `check_output.txt`; it should be viewed as diagnostic evidence rather than a proof.

The session trajectory was not exported. The source snapshots record initial search time; a fresh public submission search is required before any eventual submission. Local-only issue has four consent boxes blank.

Archive replay attempt `git archive HEAD | tar -x -C /tmp/pc91696-replay` initially failed because the destination directory did not exist. Created the empty destination before rerunning. The post-commit replay comparison is reported separately because adding its own result to the committed tree would change the commit being replayed.

## 2027-01-01 18:38–19:08 UTC · Coordinating study, global rigidity

After the phase-coordinate baseline, I formed the bilinear autocorrelations and projected their cubic multiples to translation and weight blocks. I first tried the total quotient dimension. The original test in history/initial-blocks.cpp expected 99 for E, B0, B1. Both full three-base runs gave 225 and returned status 1. Adding B2 made the four-base bound reach 88. The 25-block run was a pilot. Complete early stdout is in history/three23.txt, three89.txt, four23-pilot.txt and four23.txt.

```sh
g++ -std=c++17 -O3 -Wall -Wextra submission/blocks.cpp -o scratch/blocks
scratch/blocks 23 3 121
scratch/blocks 23 4 25
scratch/blocks 89 3 121
scratch/blocks 23 4 121
```

I then used only the 60 blocks of codimension one. Evaluation on the standard ray kills off-line triple products there. The remaining case is the single-ray form of Corollary 1. The independent study in cubic-review/ checked the sign, the field argument and the exceptional case. Its program initially computed k=1, then all 60 directly. Scaling k alone would change B1, so the pilot was insufficient. Its attempt to query the arXiv API failed DNS and the automatic permission reviewer declined that additional query. The literature comparison uses the papers actually obtained and the dated problem and issue snapshots. A general keyword search for three standard bases in dimension eleven located no additional usable source.

To weaken the intersection requirement, I tested two zeros after mapping the target third basis to E. The first (4,3) weight-zero rank test at 23 gave 7424/7425. A check of crossed x/y flattening minors in its one-dimensional nullspace did not prove an obstruction there. The alternate prime 89 gave full rank, and a separate run at 67 confirmed it. No equality of rank between finite fields and characteristic zero is required. The unsuccessful one-prime test, added minor check, and pre-support outputs are retained in history/initial-holes.cpp, minor-attempt.cpp, holes-23-4-3-2.txt and two-holes-*.txt.

```sh
g++ -O3 -std=c++17 -Wall -Wextra submission/holes.cpp -o scratch/holes
scratch/holes 23 4 3 2
scratch/holes 89 4 3 2
```

The final holes.cpp replaces the failed minor idea with a direct check of all 84 three-point supports. The final blocks.cpp checks the actual 60-block lemma. I rebuilt both with assertions, ran the README sequence to obtain check_output.txt, and recorded the six-basis direction set and the support proof in submission/rigidity.md. The initial phase-only proof, initial output, README and issue are retained in history/. The current local criterion uses two designated rays instead of 77.

The final screen used the official problem, the accepted-result index, research graph and GitHub issues in all states. Only the proposal appeared in the direct hits as of 19:02 UTC. The exact refresh and reproducibility commands are recorded in the coordinator's batch record.

## 2027-01-01 19:09 UTC · Independent support audit

A second program used exponent vectors with three-bit coordinates, y-major columns and reversed multiplier and slope order. It obtained rank 7425 modulo 89. See holes-review/README.md and run.log for commands, output and the review scope. The main program also gave rank 7425 modulo 67 with primitive root 9. Its output is in check_output.txt.

## 2027-01-01 19:31–19:35 UTC · Public overlap

The coordinator ran `/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703` and `/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py` from the parent folder. Read the issue and the pinned proof at `research/submission-refresh/round1703/refresh-20270101T193104Z/pinned/18671-solution.md`. The proof of the single-ray classification in #18671 also reports the cubic dimension 225, then uses compatibility of distinguished variables at the next degree. We compared its stated hypotheses and conclusion with our sections 3–5. The 99-ray conclusion overlaps in full. We retain the independently derived cubic proof and emphasize the two-zero-coordinate lemma, the resulting two-ray sufficient condition and the explicit phase neighborhood. We did not verify the other author's source code. The issue had no accepted-result record in the snapshot.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:54.869440+00:00 returned the following direct solution issues for this problem: #18671. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91696
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:15:18.776986+00:00. Listed accepted results at that snapshot were [#18671](https://github.com/OpenRSI-Foundation/physics-commons/issues/18671). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 11 commands reproduced 2 stored output file(s) at the reviewed revision.
