# PC-91711 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:17:09.351528+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091711/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #17972.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91711.json` and the adjacent sources request log.

## 2027-01-01T17:28:24Z · Baseline reproduction

Read the local join snapshot, `pc-91711.html`, `solution.yml`, `review.json`, `accepted.json`, `related/PC-91711.json`, and the downloaded Dong et al. source `research/submission-refresh/round17/sources/2612.28570.txt`. The page states the conjecture for arbitrary positive `m,n`, base-two entropy, and expert review with no checker. The source states Theorems 1–3, with alpha_W only proved for one-focal-qubit monogamy, balanced four-qubit pure cuts, and Schmidt rank at most two, while arbitrary cuts are proved only for alpha >= 2.

Command and output.

```text
cd <repository-root>
python3 -B baseline.py
x=0.14644660940672621
h(x)=0.60087603669285616
alpha_W=1.3608021083178212
f(1/2)=0.60087603669285616
2*f(1/2)^alpha=0.99999999999999989
G_alpha(1.5)=1.3893657504132466
paired_lhs_E1.5=1.3893657504132466
```

This reproduces the W-state threshold `2 f(1/2)^alpha_W = 1` to double precision and the sharp envelope value at `E=1.5`. Python was `/usr/local/bin/python3` 3.11 with only the standard library for this baseline. The displayed decimal is an audit value, not a proof.

Initial numerical scanner `scan.py` uses NumPy 2.0.1 in `~/.conda/envs/swift/bin/python` 3.10.15, fixed seeds, and single-thread BLAS. Four smoke scans completed without violations: (m,n,samples,seed)=(1,3,1000,1), (2,2,1000,2), (2,3,500,3), (3,3,200,4). The (2,3) and (3,3) random Haar states generally had vanishing two-qubit EOFs, so these scans are only sanity checks and do not support a theorem.

At 2027-01-01T17:37:05Z the coordinator requested an audit of `scan.py`: its `floor(E+1e-12)` could create a negative residual immediately below an integer and then a complex non-integer power, while `best=-1` was an arbitrary truncation. I changed the code to use `floor(E)`, clamp the residual at zero, and initialize `best` with `-math.inf`. This is a numerical robustness correction only and does not alter the mathematical claim.

The independent Terra numerical audit is in `numeric_log.md` and `numeric_scan.py`. It ran 36,249 deterministic records over Haar, Schmidt-rank-2, extreme rank-2, Dicke/W, GHZ, path/cycle/complete-bipartite graph, Bell-paired, and partially entangled paired-product families for 2x2, 2x3, 3x2, and 3x3 cuts. It found zero margins above `2e-10` for both alpha_W and alpha=2. The audit reports observed Bell-product equality at floating-point scale and explicitly states that the scan is not a proof.

## 2027-01-01T17:37:05Z–17:49:22Z · Recursive classical-flag proof

The coordinator proposed peeling a bit whose A-side marginal is block diagonal, charging its row cost to the binary flag entropy, and applying EOF convexity plus Minkowski to the remaining rows branchwise. I formalized the adaptive decision-tree condition in `submission/solution.md`. At a node, choose q and a basis with `rho_A = sum_x |x><x| tensor tau_x`. Focal monogamy gives `R_q <= S(A_q)=h_2(p)`. For every unpeeled row, `rho_{A_iB_j}=sum_x p_x rho^x_{A_iB_j}`, hence convexity and Minkowski give `R_i <= sum_x p_x R_i^x`. Induction and the exact block entropy identity yield `sum_i R_i <= S(A)`. Convex allocation on `R_i in [0,1]` gives the PC-91711 envelope. The argument allows the next q and basis to depend on prior outcomes.

The tempting stronger scalar recursion `R_q^alpha + (sum_x p_x G(E_x)^(1/alpha))^alpha <= G(h_2(p)+sum_x p_x E_x)` was tested with 2,000,000 random scalar tuples by `test_recursive_scalar.py` and failed with a positive gap about 0.09296. I did not use that false route. The successful proof sums row costs before applying convex allocation.

## 2027-01-01T17:43:28Z–17:45:35Z · High-rank non-matching example

`example_classical_schmidt.py` constructs a 3-by-3 pure state with Schmidt terms at A basis indices `(000,001,100,111)`, probabilities `(0.4,0.3,0.2,0.1)`, and Bob Schmidt vectors from a NumPy QR Haar unitary at seed 1030. The state has rank four, `rho_A` diagonal in a product basis, five nonzero cross-pair EOFs, and row supports `[2,0,3]`, so the graph is not a matching. Its four-point spectrum is not a tensor product of two binary spectra because `0.4*0.1-0.3*0.2=-0.02`, excluding the rank-four paired-product case up to the displayed ordering. The reconstruction output is in `example_output.txt`.

Command and output.

```text
OPENBLAS_NUM_THREADS=1 ~/.conda/envs/swift/bin/python -B example_classical_schmidt.py
seed 1030 indices (0, 1, 4, 7) probabilities [0.4, 0.3, 0.2, 0.1]
E 1.8464393446710154 lhs 0.019573519901243584 rhs 1.7970255974646072 gap -1.7774520775633635
e matrix
 [[0.000898707011 0.             0.023189385507]
  [0.             0.             0.            ]
  [0.013259089105 0.033778172793 0.005314870928]]
nonzero pair count 5
row supports [2, 0, 3]
```

The numerical values only illustrate the class and are not used in the proof.

## 2027-01-01T17:49:13Z · Independent verification

Ran `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 ~/.conda/envs/swift/bin/python -B submission/verify.py > check_output.txt 2>&1`. The script rechecks alpha_W, reconstructs the example, verifies its non-matching support and non-factorization witness, and checks the recorded numerical audit has 36,249 records with no failures or threshold counterexamples. It printed `verification=PASS`; the full output is in `check_output.txt`. The problem metadata says `verification=expert`, so there is no official checker.

## 2027-01-01T18:03:52Z–18:08:49Z · Continuation, correction and strengthening

The original Astra main session was interrupted. A Codex GPT-6 continuation took over as the only writer. The coordinator's three saved instructions were read from `research/control/r17-91711-{rows,discord,info-check}.txt`; the original task text was read from `research/runtime/PC-91711.json`. The local official page, join instructions, issue template and Dong source were inspected again. Shell paths in this log and the superseded README have been normalized to `<repository-root>` for privacy. The root-level stale example output was overwritten during synchronization before a separate copy was saved; only the coordinator-reported 0.0570 value and [0,2,3] supports survive in this record. The pre-existing submission-level output was preserved in `history/`.

The 17:58 recursive solution draft contained incorrect Bell example values: the correct J values use the marginal entropies, and I is quantum mutual information. Corrected values are I=0.4189984557007258, I_classical=J1=J2=0.3901596952836, and J1+J2-I=0.36132093486647. The previous draft and outputs remain under `history/`. The prior example output displayed a stale value 0.0570 in one earlier version and 0.019573519901243584 in the reconstructed seed-1030 version; the latter is now regenerated and compared exactly. The previous cross-product label incorrectly said p110 for index 100; it is corrected, without changing the calculation. The saved recursive draft remains historical, including its erroneous numbers, and must not be read as the final claim.

The coordinator proposed the stronger row-wise POVM criterion. The continuation derived and wrote the independent-POVM proof, its classical full-support strictness and open-set corollary, and retained the recursive condition as a corollary. The saved keyword, citation, accepted-result and issue snapshots were rechecked locally. No new online search was performed during this continuation, so later submissions and literature remain unverified. Related PCR-4288/4291 concern higher-dimensional Bell-state roofs, not a direct PC-91711 result in the saved records. The originality claim is limited accordingly.

A pi/5 B2–B3 rotation was added after the seed-184 B1B2 unitary. `submission/example_open_bell_diagonal.py` now finds nonzero A1:B3 EOF 0.1775023508012537. The exact information gap is certified in `submission/certificate.py` with rational bounds from 160-term positive atanh logarithm series. The rank-three Pauli matrix rules out a classical basis on either A side, and the full-rank spectrum excludes Schmidt rank two. The accompanying four-point product-spectrum test excludes independent pairs.

The first version of `submission/independent_check.py` mistakenly used equal-amplitude W3 while asserting the alpha_W equality. The assertion failed. The W3 amplitudes were corrected to sqrt(1/2), 1/2, 1/2, giving E=1 and lhs=0.9999999999999999. The nontrivial balanced W4 gives lhs=0.9756821168416439. The independent spin-flip overlap SVD and direct rho-spin-flip eigenvalue methods agree on all tested example and baseline cross pairs within 2.89e-15.

Continuation commands, all from the repository root unless stated otherwise, used `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1` and Python 3.10.15 with NumPy 2.0.1:

```sh
python3 -B submission/example_open_bell_diagonal.py
python3 -B submission/example_classical_schmidt.py
python3 -B submission/independent_check.py
python3 -B submission/certificate.py
python3 -B submission/verify.py
PYTHON=/path/to/pinned/python ./check.sh > check_output.txt 2>&1
```

Here `python3` in the first five command lines denotes the pinned Swift-environment interpreter, whose system-specific home path is intentionally omitted. `check_output.txt` contains complete final stdout, including Python/NumPy versions, rational certificate, four-qubit baselines, independent SVD and exact regenerated-output checks. The local scan was not rerun during continuation; its original time-stamped outputs and parameters remain recorded by `numeric_log.md`.

## 2027-01-01T18:10:08Z · Clean archive replay

Committed the research snapshot locally as `72b5341`. Created a new temporary directory, extracted `git archive HEAD` into it and ran `PYTHON=/path/to/pinned/python ./check.sh > replay_output.txt 2>&1`. `cmp check_output.txt replay_output.txt` succeeded and printed `archive replay matches check_output.txt`. The subsequent commit adds this replay record; the replay is repeated against that final commit. No public posting or push occurred.

## 2027-01-01T18:14:25+00:00 · Coordinator verification

The coordinator recovered the full 39-line output of the original seed-488 example after it had been overwritten during synchronization. The locally retained tool result at 17:40:19.369 UTC included the first 20 and last 35 lines of that file. Their 16-line overlap agreed exactly. Joining once yields 39 lines, including amplitudes 0 through 31. The recovered program uses the original script with the recorded seed-488 patch. The matrix product was restored from search_classical_examples.py after the redactor treated compact matrix-operator syntax as an email. The command below reproduced the recovered file byte for byte, including lhs 0.05701787633376183. Both the historical script and result are retained under history/ and the history concern above is resolved. This is the earlier example with a spectator qubit. The current submission still uses the separate seed-1030 example and the active-B3 case.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=. python -B history/seed488.py
```

The two Terra assignments and Astra model were checked using the retained public model labels. The coordinator will separately replay the final checks from a Git archive using the batch replay program.

## 2027-01-01T19:20Z · Uniform comparison with submission #18638

Read the later pinned #18638 draft from `research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18638-solution.md`. Its test depends on B in a local product basis. For the new Bell-diagonal A marginal with spectrum (49,47,35,29)/160, each 2-by-2 principal minor is at least (29/160)^2. Two edges per direction give the exact basis-uniform lower bound B >= 841/800 > 1. The prior example alone did not establish a separation in every local basis.

The rational atanh-series certificate proves 0.026 < H(p)-2h_2(2/5) < 0.027. A four-outcome mixture of Z and X projective measurements, with X probability 1/1000, is a nonprojective rank-one POVM with a gap above 0.024 bits. Full rank, nonclassical A correlations, a nonfactorizable Schmidt spectrum and the strict inequalities persist on an open neighborhood. A separately constructed seed-184 purification gives three positive cross-pair concurrences by spin-flip SVD. The sampled bases and the concurrence values are numerical checks, while the basis-uniform inequality and entropy certificate are exact. A second independent rational checker uses the Taylor series for ln(1+t), rather than the existing logarithm routine. The detailed proof and exact scope are in `submission/separation.md`.

New and original output replay commands from the PC-91711 directory:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/separation_check.py > /tmp/pc-91711-separation-output.txt
cmp submission/separation_output.txt /tmp/pc-91711-separation-output.txt
python3 -B submission/separation_independent.py > /tmp/pc-91711-independent-output.txt
cmp submission/separation_independent_output.txt /tmp/pc-91711-independent-output.txt
PYTHON=python3 ./check.sh > /tmp/pc-91711-check-output.txt 2>&1
cmp check_output.txt /tmp/pc-91711-check-output.txt
```

## 2027-01-01T19:37Z · Comparison with #18659

Read the saved issue `research/submission-refresh/round1703/refresh-20270101T193104Z/discussion-18659.json` and its pinned proof `research/submission-refresh/round1703/refresh-20270101T193104Z/pinned/18659-proof.md`. Section 6 states the same rank-one conditional entropy and A-side sum bounds, including the product-basis simplification and full-dimensional examples, and explicitly states Y <= sum r_i^alpha_W. Our direct power test follows immediately from that inequality. Both previously given Bell-diagonal examples satisfy its sum condition. The issue also establishes a separate all-basis comparison with #18638 on balanced high-entropy cuts. These overlaps limit claims of additional contribution.

For any two-qubit Bell-diagonal marginal, we derived exact optimizations over arbitrary rank-one POVMs and local product bases. With t=max|t_i| and u=h_2((1-t)/2), min sum r_i=2u, min sum r_i^alpha_W=2u^alpha_W and min B=2(1-t^2). The proof, exact parameter region and limits of the comparison are in `submission/comparison_18659.md`. An explicit example has t-vector (3/5,7/10,-7/10), E in (1.19,1.192), u in (0.609,0.611), and min B=51/50. Thus the A-side sum condition fails for every POVM and the #18638 B<=1 test fails in every local product basis, while the power test holds. #18659's displayed upper bound already supplies that power conclusion, and no claim is made about its other conditions or a B-side sum test. The strict statements extend to a full-dimensional neighborhood.

Reproduction from the PC-91711 directory:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/comparison_18659_check.py > /tmp/pc-91711-comparison-18659-output.txt
cmp submission/comparison_18659_output.txt /tmp/pc-91711-comparison-18659-output.txt
```

The script certifies entropy brackets and the power inequality using rational arithmetic. Its 256 basis samples check the B formula numerically and do not prove its uniform bound. The existing outputs and check programs remain unchanged.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:14.179339+00:00 returned the following direct solution issues for this problem: #18638, #18659. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91711
```

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:14:36.805699+00:00. Listed accepted results at that snapshot were [#18638](https://github.com/OpenRSI-Foundation/physics-commons/issues/18638), [#18659](https://github.com/OpenRSI-Foundation/physics-commons/issues/18659), [#19351](https://github.com/OpenRSI-Foundation/physics-commons/issues/19351). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 5 commands reproduced 5 stored output file(s) at the reviewed revision.

Kuang [#19351](https://github.com/OpenRSI-Foundation/physics-commons/issues/19351) treats large symmetric or low-spin-deficit registers. Here we optimize the specified marginal tests on two-qubit Bell-diagonal states and prove strict separation on an open set. The raw file host timed out. We retrieved the pinned files through GitHub’s contents API and checked the following texts.

- [#19351 manuscript](https://github.com/fykuang02/open-problem/blob/cf40e5d144e5b4abf8d78b30ef05ba50fc267bcd/problems/PC-91711/README.md), SHA-256 `2291f8e9aa4cab3e5ce957161a743a211a0e501089bcab830f11488eeb677b17`.
