# PC-91649 research log

UTC, 2026-12-31. This problem has expert review. The coordinator retained the status, thread and issue search records. A subset is in sources/intake.json. In this redacted log, `$SWIFT_PYTHON` denotes the preferred Swift-environment Python 3.10.15; the installation path and private workspace prefix are omitted.

- 18:13–18:23. Checked join.txt, the live problem page, issue #16459 and its two comments, including the acceptance of the proposed question. No submitted solution appeared. Searched "pairwise-realifiable length Bargmann minimal order spectral imaginarity lower bound 3d-3", checked the state of the art against the actual articles arXiv:2612.46435 and arXiv:2612.22054. Web rendering of the problem URL failed, and the direct HTTPS download succeeded. Inspected the HTML of both papers, in particular Appendix A and C of Shen, Fei and Ma. The round5 materials include the source and search inventory.
- 18:24–18:27. Set up the independent repository. First task is an exact realization of their Vandermonde moment baseline. To avoid radicals in matrix entries, use unnormalised vectors 1 and u whose pointwise cross-products equal the paper's moments up to one common real factor. The diagonal factors in the trace factorization stay real. Affine shifts and rescalings to full-rank density matrices preserve the threshold by real expansion.

- 2026-12-31T18:28:10.833022+00:00 — `$SWIFT_PYTHON -B baseline.py` → [results/baseline.txt](results/baseline.txt)
  Exit 0 at 2026-12-31T18:28:17.730426+00:00.

- 18:28–18:32. Exact baseline passed d=3…12. All 120 shorter nonempty ternary words at d=3 and 1,092 at d=4 were checked individually. Downloaded the published PDF with `curl -fsSL --max-time 75 https://arxiv.org/pdf/2612.46435 -o research/submission-refresh/round5/shen.pdf` and used `pdftotext -layout shen.pdf shen.txt` (font warnings on extraction). Checked Lemmas 1, 2, 4, 5 and Appendix C. Literature queries also covered the algebra-length theorem for a nonderogatory generator and pairwise realifiability. Checked the degree cost of two routes. Antisymmetric interpolation isolates edge phases at degree 2d−1, but needs a separate argument for cycles. The cyclic-vector construction of Lemma 1 instead gains two orders when the first orbit dimension is at least three. At d=3 and d=4 that reaches the published lower bound. A perturbation of a simple pencil tests whether first-step branching can always be obtained.

- 18:40–18:43. Cost audit refinement. At order 3d−6 the dimension sequence beginning 1,3 leaves at most one possibly complex link (the last two levels) for d≥5. A shifted combination that kills this link has a real leading block. Cyclically sandwiching the commutator of two nonaligned link matrices between a word from that block and its adjoint detects a nonzero square in at most 2d−1 letters. Rank one saves one letter because the square is proportional to the original matrix. This upgrades the proposed bound through dimension five and gives a general improvement. Proof and checks follow.

- 18:43–18:44. The final-link elimination is valid for a Hermitian family of real dimension at least four including I. The test uses C in the two-real-dimensional link kernel, shifted to kill the leaf value, a shortest product Z with CZp nonzero, and Tr(Z* C² Z [X,Y]). If the distance reaches d−2 then C has rank one, removing a factor. An explicit proof is being recorded. The argument will be tested on adversarial chains of arbitrary length.

- 18:44. An alternative pair-moment calculation controls distinct edge entries via the monomials on ordered distinct eigenvalues. At degree 2d−4 only one antisymmetric direction is missing. This is an exploratory approach and is kept apart from the proof.

- 2026-12-31T18:53:43.531065+00:00 — The proof draft is in submission/solution.md. The lower witness is reproduced in results/baseline.txt. The independent topic session will check the proof and audit the sharpness of the new bound.

- 18:56–19:01 UTC. Reopened both arXiv articles and checked Appendix A. Web searches on Hermitian Krylov growth, realifiability, simple-spectrum trace bounds and matrix-algebra length did not supply a sharper stated solution. An attempted improvement by dropping the last Gram vector has an exceptional profile: if the last level has two vectors, their within-level coupling is still unknown. The proposed extension to d=6 needs a further argument. A separate argument now proves the sharp answer in ALL dimensions when an original input is simple. The first version used a real irreducible pair. For a reducible pair the missing ingredient was to fix a shortest nonreal excursion and bound the sum of interpolation costs using disjoint positional supports. Full argument in submission/simple-state.md. The proof does not assume a simple linear combination is an original input.

- 2026-12-31T19:09:31.958019+00:00 — `python3 -B walk_check.py` → [results/walk-check.txt](results/walk-check.txt)
  Exit 0 at 2026-12-31T19:09:33.727775+00:00.

- 2026-12-31T19:19:34.228381+00:00 — `python3 -B point_check.py` → [results/point-check.txt](results/point-check.txt)
  Exit 0 at 2026-12-31T19:19:37.309525+00:00.

- 19:16–19:21 UTC. Extended the simple-input theorem to any commuting subfamily whose joint eigenvalue points separate the coordinates, even if all individual inputs are degenerate. Products of affine hyperplanes isolate two vertices at combined cost d−1 away from a heavy line. For a heavy line, one original scalar coordinate is injective on the line, and the pairwise promise isolates the remaining imaginary contribution after dropping off-line closed walks. Apply this separately to each additional input and then use the simple-state proof. The exact grid check covered 4,017 point sets and 131,304 ordered-edge budgets. See submission/commuting.md and results/point-check.txt.

- 2026-12-31T19:39:26.023721+00:00 — `$SWIFT_PYTHON -B rank_check.py` → [results/rank-check.txt](results/rank-check.txt)
  Exit 0 at 2026-12-31T19:39:30.767220+00:00.

- 19:26–19:39 UTC. Re-read the cyclic-vector, rank-two and graph arguments and the original Shen et al. lower examples. Literature queries on generic Hermitian pencils, Kippenhahn eigenvalue multiplicities, and the pairwise 2d−1 gap. The general pencil need not be simple just because it acts irreducibly. Tried direct position interpolation for a closed walk with only one fixed endpoint. Mirror positions can overlap, breaking the degree count. Also considered eliminating scalar blocks via the spectral projector of a simple combination. A scalar can coincide for the entire pencil (see the star check), so that approach needs more than generic perturbation. For a rank-two commutator a maximal-distinct pencil is simple on its unique noncommuting block by compression and differentiation. Multiplying the interpolant by the commutator removes all remaining scalar copies. The resulting cost 2c for real units on a core of dimension c leaves at most the terminal link or, in codimension one, a single missing diagonal. See submission/rank-two.md. Exact checks covered 1,136 matrix units, a permanent spectral collision, and degenerate projector chains. The test is corroboration, not the proof.

- 19:41–19:45 UTC. Tried to save one more order in the general upper bound. At order 3d−7 one can ignore the Gram products involving a single last vector. The remaining equal-length pair at the last level leaves an imaginary skew form supported on a two-plane. Investigating the exceptional case of a binary generator commuting with the projection onto this plane led to a complementary construction: if one has two commuting coordinate projections and a third projection, compression to the third projection gives an unrestricted Hermitian pair, with the word length halved. Checked Appendix A of Shen–Fei–Ma again for the sharp binary example. A direct generic positive scaling would cost 2k+1 dimensions. Choosing the scale at the PSD boundary reduces the third effect's rank to k−1 and the total to 2k. Communicated the new construction to the independent topic session before coding.
- 19:45–19:48 UTC. Wrote submission/even.md. The k=3 Gram vectors are a direct replacement for the source qutrit example. Their nonreal order is six. The inverse rational interpolant has a nonzero top coefficient, which avoids a repeated rank loss for all k>=4. For simple spectrum the resolvent kernel bijection suffices because the pencils are Hermitian. Ran `env OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 OMP_NUM_THREADS=2 python -B lift_check.py` at 19:47:26–41 with 160-decimal mpmath, exit 0, complete stdout in [results/lift-check.txt](results/lift-check.txt). Checked ten lifted dimensions 6,8,…,24, including 62, 510 and 4,094 shorter reduced binary words in dimensions 6,8,10. Tested P1+2P2+0.37Q for those ten concrete examples. The analytic proof chooses a generic coefficient, independently of the numerical experiment.

- 2026-12-31T19:49:17.500437+00:00 — `$SWIFT_PYTHON -B even_independent_check.py` → [results/even-independent-attempt1.txt](results/even-independent-attempt1.txt)
  Exit 1 at 2026-12-31T19:49:20.679535+00:00.

- 2026-12-31T19:50:31.727747+00:00 — `$SWIFT_PYTHON -B even_independent_check.py` → [results/even-independent-attempt2.txt](results/even-independent-attempt2.txt)
  Exit 0 at 2026-12-31T19:50:54.446197+00:00.

- 19:48–19:52 UTC, coordinating investigation. Revisited the exceptional terminal plane for an odd-dimensional upper bound. Ignoring the untested last Gram vector resolves the single-terminal profile. For the double terminal, a short real operator on the earlier coordinates gives a witness of length at most 2d via the minimal product and a three-letter imaginary crossing. This forces binary spectra in the zero-link subspace. If its imaginary functional is nonzero, the remaining real words have symmetric plane compressions. Commutators and their next two products then force a commuting three-point algebra, reducing to an unrestricted pair in dimension at most (d−1)/2. If it vanishes on the zero-link space, the test with a squared generator forces an off-diagonal switch form, where an original pair suffices to transfer all trace reality. See submission/odd.md. The current remaining gap in odd dimensions is at most two orders. Sent the draft to the independent session for a separate line-by-line audit.

- 2026-12-31T19:54:50.615487+00:00 — `$SWIFT_PYTHON -B odd_independent_check.py` → [results/odd-independent.txt](results/odd-independent.txt)
  Exit 0 at 2026-12-31T19:54:51.843169+00:00.

- 19:41–19:56 UTC, independent review. Reproduced `baseline.py` before editing; all exact moments for d=3..12 passed, including complete shorter-word enumeration at d=3,4. Read the simple-input walk, commuting interpolation and rank-two proofs line by line. Checked orientation and conjugation in the shortest-excursion splice, parallel labels, long-line interpolation, permanent spectral collision, codimension-one test and whole-block subtraction. The source's Appendix C.1, rather than Eq. (15), contains the cited lower example; corrected the docstring. Recorded a detailed audit in `submission/independent-general-audit.md`.
- 19:45–19:55 UTC. Independently constructed a rational complex 3-by-3 sharp pair, checked all 62 shorter binary words exactly and obtained imaginary trace `20736/78125`. For k=4,5,6 solved the source Vandermonde systems exactly, assembled the projection lift independently at 100 decimal digits, exhaustively checked 510, 4094, and 32766 shorter compressed words, and verified each pair's CS real basis and the normalized-state witness. The k=3 first run failed because SymPy did not automatically simplify an exact unitary identity; the failed output was retained, the assertion was corrected, and the full rerun passed. No random seed was used. See `even_independent_check.py`, both attempt outputs, and `submission/independent-even-audit.md`.
- 19:51–19:56 UTC. Audited both cases of the odd terminal-plane argument. Exact checks at d=7,9,11 cover shortest products, real skew versus rank-one terminal operators, the untested last-plane coupling, and the five-letter idempotent sandwiches; the d=7 degree bound is saturated. An exact density-matrix triple proves that pairwise realifiability does not extend automatically to a simple real sum: discriminant `1101/117649`, binary trace imaginary part `-5/111132`. It does not obey the short-trace premise and is not a counterexample to the theorem. See `submission/independent-odd-audit.md` and `results/odd-independent.txt`.

- 2026-12-31T19:59:39.507231+00:00 — `$SWIFT_PYTHON -B refresh_status.py` → [results/dedup-refresh.txt](results/dedup-refresh.txt)
  Exit 0 at 2026-12-31T19:59:56.334915+00:00.

- 2026-12-31T20:03:45.390129+00:00 — `/usr/bin/python3 -IB <pinned-copy>/check.py` → [results/titov-check.txt](results/titov-check.txt)
  Exit 0 at 2026-12-31T20:03:46.618554+00:00.

- 2026-12-31T20:04:07.418301+00:00 — `$SWIFT_PYTHON -B verify_all.py` → [check_output.txt](check_output.txt)
  Exit 0 at 2026-12-31T20:05:06.521125+00:00.

- 19:57–20:03 UTC, live duplicate check. The web renderer returned no usable result; ordinary sandboxed HTTPS/DNS failed, and approved read-only network calls succeeded. `refresh_status.py` opened the current problem page, accepted-solutions feed, records, graph, result list and GitHub all-state searches for `PC-91649`, `PC-091649`, and Bargmann/real. The bulk feed still reported no accepted match, but GitHub found #16738, submitted 18:42:15 and accepted as AI-checked at 19:49:44. Opened its issue, both comments, and its pinned proof, README, check output and log. Its general upper bound, exact d=3..5 and terminal-plane quadratic necessary condition overlap; they are explicitly credited to Denis Titov. The even equality, odd improvement and supplementary subclasses extend the stated result. Sources and full status output are recorded in `sources/` and `results/dedup-refresh.txt`.
- 20:02–20:04 UTC. The coordinator compared the pinned materials and ran the earlier standard-library check under `env -i PATH=/usr/bin:/bin`, with byte-identical output. This session separately re-ran the pinned check and `cmp` confirmed identical output; both copies have SHA-256 `ac7cc461a3512549fa1e849d181ea4ece06bfb3dde772a92caa0698c1922a886`. Read the check code, verification receipt and acceptance comment. Opened the arXiv abstract of Wang and Guo (2612.22054). No credentials were used and no public action was taken.
- 20:04–20:06 UTC. Ran `verify_all.py` with `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=2`, Python 3.10.15, SymPy 1.13.2, mpmath 1.3.0, NumPy 2.0.1 and SciPy 1.14.1. All seven independent or baseline programs returned zero; complete stdout is `check_output.txt`. Source inputs are deterministic with no random seed. A final GitHub all-state refresh is preserved in `results/dedup-final.txt` and `sources/dedup-final.json`.
- Command/read ledger for this independent session: `git status --short --branch`, `git log`, `rg --files`, `cat`/`sed`/`rg` on the four existing solution proofs, all check scripts, official cached problem and rules, Appendix A/C.1 text and the 18-field issue template; then `$SWIFT_PYTHON -B baseline.py`, the two independent checkers, the prior pinned checker, `$SWIFT_PYTHON -B verify_all.py`, `sha256sum`, `cmp`, and the documented read-only public-source requests. `results/even-independent-attempt1.txt` preserves the failed test after redacting its workspace prefix. The linked raw session remains with the coordinator for later trajectory preparation.
- Limits: no official checker exists; the claimed universal bounds depend on the written proofs and require expert review. Finite exact checks and 100/160-digit calculations are corroboration, not formal proof. No exact answer is claimed for odd d>=7; d=7 remains 13 or 14 and the interval for odd d>=9 has width two.

- 2026-12-31T20:06:10.424985+00:00 — `$SWIFT_PYTHON -B refresh_status.py --github-only` → [results/dedup-final.txt](results/dedup-final.txt)
  Exit 0 at 2026-12-31T20:06:13.597558+00:00.

- 20:08–20:09 UTC. `git diff --cached --check` and `python3 -B package_check.py` passed. Created local commit `003ac55` and checked that the worktree was clean. Existing Git history contains configured author/committer email metadata, so the coordinator must review or redact that metadata if publishing the history; no public repository, issue or upload was created in this session.

- 2026-12-31T20:07:45.741863+00:00 — `python3 -B package_check.py` → [results/package-check.txt](results/package-check.txt)
  Exit 0 at 2026-12-31T20:07:46.215110+00:00.

- 2026-12-31T20:08:15.126336+00:00 — `python3 -B package_check.py` → [results/package-check-final.txt](results/package-check-final.txt)
  Exit 0 at 2026-12-31T20:08:15.172822+00:00.

## Coordinator replay and follow-up, 2026-12-31 20:12–20:15 UTC

With OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=2, ran `python -B verify_all.py` (20:12:13–20:13:19 UTC). The full output matched check_output.txt byte for byte, SHA-256 a42f17ea438e51d4df8b6bcf78c587b9e53044f17bd47d63ae195f14a291c54f, exit 0, empty stderr. A second joint snapshot of the problem page, status branch, accepted solutions, results, graph, record index, template and all-state GitHub issues at 20:13 UTC confirmed #16738 and problem proposal #16459. The refreshed accepted catalogue now includes #16738. The snapshot and API responses are preserved in the coordinator's private project, refresh-20261231T201300Z. The research-only checkout has no issue draft, so made its presence optional for `python -B package_check.py` and tested the draft-present variant (exit 0). Both variants check links and the prior result.

Explored reducing the odd bound another step by beginning at length 3d-8. At that budget the Gram entry of two length-(d-3) words can be nonreal, so the real rank-two links of odd.md are unavailable. One could try projecting the first imaginary moment against all simple eigenvectors simultaneously, or seek a lift with one extra dimension. Neither observation by itself narrows the proved interval.

## Odd dimensions and the last order, 2026-12-31 20:51–21:10 UTC

Two independent research agents investigated the terminal plane and the longest filtration at budget 3d−8. The coordinator derived the adaptive projected-column reduction in [top-order.md](submission/top-order.md). A separate [proof audit](submission/top-order-audit.md) checked its dimension counts, selected-selected tests, Gram argument and use of the terminal lemmas. For irreducible explicit inputs, odd d ≥ 9 and all traces real through 3d−8, the remaining scalar count is q(nt−q)+q(q−1)/2 ≤ 2n−1. Each scalar can combine many order-3d−7 traces. The universal upper bound remains 3d−7.

* Terminal links. Initial runs hit a Python 2 interpreter and a Python 3 environment missing SymPy. In the environment listed in the README, `python -B terminal_checks.py` passed all 9, 13 and 17 path identities at d = 7, 9 and 11, respectively, plus parity and moment checks. See [output](results/terminal-checks.txt) and [remaining obstruction](submission/terminal-restrictions.md).
* Longest profile. The system Python lacked NumPy. An invalid row_join call and determinant-method argument were corrected using Matrix.hstack and Matrix.det. One candidate minor vanished. The working minor is coprime to the characteristic polynomial. The coordinator strengthened the short-word enumeration to exact symbolic arithmetic. With `python -B profile_checks.py`, every eigenvector of the perturbed real pencil has profile [1,3,7]. The projection-only example has first nonreal word CXXXXYX, trace i, so it fails the short-trace hypothesis. See [output](results/profile-checks.txt) and [analysis](submission/profile-restrictions.md).
* At 21:04:58 UTC `python -B top_order.py` passed 80 projected-column tests with and without complex phases. The four examples at each of d = 9, 11, 13 used [2,5,2,3] tests. [Output](results/top-order.txt).
* At 21:06:08–21:07:04 UTC ran `python -B verify_all.py` with OMP, OpenBLAS and MKL thread limits all set to 2, using the README environment. All ten programs exited 0 with empty stderr. [Full stdout](check_output.txt) SHA-256 ad15ba58d49d9e733b9763e921914726a9bf91428e00232f4aa95bf3caaa03d7. Compared the first seven sections byte for byte with the [prior replay](results/replay-before-top-order.txt) and the three additional sections with the three individual transcripts above. All matched.

## Coordinator verification and final source check, 2026-12-31 UTC

The clean materials-only checkout reproduced all ten checks byte for byte, including the three new terminal and last-order checks. No manifest file changed. The last-order count applies to adaptive linear combinations under the hypotheses in submission/top-order.md.

**21:10:37–21:11:32 UTC** · exit 0 · OMP, MKL and OpenBLAS thread limits set to 2 at launch.

```sh
python -B verify_all.py
```

Recorded stdout SHA-256 `ad15ba58d49d9e733b9763e921914726a9bf91428e00232f4aa95bf3caaa03d7`.

The archived local run records include stdout and stderr. For grouped commands the stdout hash includes the wrapper’s UTC timestamps and exit statuses. Interpreter and temporary paths are normalized above. The README gives the current reproduction entry points.

The coordinator ran `python3 -B research/submission-refresh/refresh_five.py` from the project root at 21:12–21:13 UTC. The read-only snapshot includes the problem page, accepted results, records index, thread graph, status, issue template and GitHub search with discussions. The matching accepted solution was #16738, credited in the submission. No linked research thread was listed for this problem.

The original session histories are retained locally. A time-stamped selection of research tool events was converted using pc_trace.py and checked with `pc_trace.py check trace`. The trace manifest describes the omissions.
