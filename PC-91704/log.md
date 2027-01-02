# PC-91704 research log

## 2027-01-01T17:26:40+00:00 · Initial screening

At 2027-01-01T17:18:16.335628+00:00 the coordinator inspected the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091704/), [participation instructions](https://openrsi.foundation/openrsi-physics/join.txt), status, accepted results, records, research graph and all-state GitHub search. The snapshot listed Free, with no direct solution, accepted result, record or thread. Related proposal issues: #17962.

Coordinator commands from the local project root: `python3 -B research/submission-refresh/refresh_five.py round17`, `python -B research/submission-refresh/round17_sources.py` and `python -B research/submission-refresh/round17_sources.py find`. Local audit references: `research/submission-refresh/round17/refresh-20270101T171655Z`, `research/submission-refresh/round17/related/PC-91704.json` and the adjacent sources request log.

# Work log

All times UTC on 2027-01-01. An earlier independent Terra audit in `research/submission-refresh/round17/audit-91704/` obtained a conditional profile under F(B_n+1)=o(n/w(n)), checked a path-count inequality, and noted the missing o(n) implication. The current derivation builds on that argument and does not claim it as independent work.

- 18:22–18:23. Read `research/submission-refresh/round17/refresh-20270101T171655Z/join.txt`, `pc-91704.html`, `research/control/r17-91704-shape.txt`, `related/PC-91704.json`, both audit files, `sources/sublinVRRW.txt` around p. 79 and `sources/2612.44698.txt` Theorem 1.1. Read `PC-91726/issue.md` for the issue fields. The prior audit's F(n/log n)/A(n) diverges, so its condition does not cover this exterior rate. BSS state the concentration conjecture, and Qin proves recurrence and restates it. No novelty claim against the complete literature is made.
- 18:23–18:24. Attempted to deduce the profile from B=o(n) using inverse-weight martingales, time blocks, and relative excursion flux. A naive absolute-error bound accumulates roughly log log n effective dyadic blocks. No proof for bare o(n) resulted. The positive part of the inverse-weight difference only receives adverse errors from arrivals at the currently dominant endpoint. Since that endpoint has local time at least ct on any interval of dominance, a time-weighted estimate yields the stronger o(n/log log n) criterion. The user-suggested n/(log n)^c regime is included. This is still conditional.
- 18:24–18:25. Wrote `submission/proof.md`. The proof uses dyadic summation, exact center martingale decomposition, and a last-crossing argument. Arbitrary triples reduce to consecutive triples by nearest-neighbor counting.
- 18:25. Wrote and ran `python3 PC-91704/submission/check.py`. Result: 8,191 paths through 12 steps, 40,955 path-center cases, maximum count excess 1, all exact identities passed. The script uses the monotone weight w(k)=k+1 as an algebraic diagnostic, not as a simulation of the problem weight.
- 18:26–18:27. `curl -L --max-time 15 -sS https://arxiv.org/abs/2612.44698` initially failed inside the sandbox with DNS error 6. The same command succeeded with network approval, and piping to `rg -n -C 3 'Submission history|\[v[0-9]+\]|Submitted on'` showed the version history. Submission history listed only v1, dated 2026-12-28. Read local text of v1 for its actual theorem. This checks the version available at the time of access, not future revisions.
- No public posting, no simulation, and no claim that the original conjecture is solved.
- 18:27–18:29. Restored the coordinator's earlier tracked log from `git -C PC-91704 show HEAD:log.md`, after noticing it had been overwritten while drafting. Copied the preceding independent audit into `research/` for a self-contained record. Ran `git init PC-91704` (the repository already existed), `git -C PC-91704 add README.md check_output.txt issue.md log.md submission`, and an initial local commit. For clean reproduction, ran `git -C PC-91704 archive HEAD | tar -x -C /tmp/pc91704-archive-check`, then from the extracted directory ran `python3 submission/check.py | diff -u check_output.txt -`. Exit status was zero and the diff was empty. The final revision retains these files and is replayed from a fresh archive.

## 2027-01-01 UTC · Coordinator review

I checked the final crossing interval in (3)–(5). The leading endpoint has a linear visit lower bound on that interval, including the pre-arrival local time up to one count. The dyadic integral is asymptotic to A(n) because h′(u) is asymptotic to 1/log u. This bound requires the stated excursion rate. The coordinator inspected the session model metadata and the study materials. Clean snapshot command from the parent directory: `python3 -B research/submission-refresh/replay17.py 91704`. Each execution saves its revision, commands, statuses, stdout, stderr and byte comparison in the timestamped round17 replay directory.

## 2027-01-01 19:01–19:36 UTC · Rate-free five-site implication

The coordinator checked the all-state GitHub, accepted and research-thread snapshots in `research/submission-refresh/round1702/refresh-20270101T190115Z/` and read the [pinned manuscript of #18611](https://github.com/fykuang02/open-problem/blob/a2b57f158bf72d628f982c724bd1670ef3d10e1c/problems/PC-91704/README.md). Its first result implies three-site concentration given a log-power five-site leakage bound. Its second already gives the necessary lower bound even for a time-dependent triple. The overlapping weaker calculation is retained in [extension/proof.md](extension/proof.md), with [the development log](extension/log.md). The extra [deterministic inversion argument](extension/inversion.md) gives a factor 1/4 in R(n) for the canonical weight. We added a uniform cutoff to the oscillatory integral and made integer subsequences explicit. The two extension commands below were rerun from this directory and compared against the recorded results.

The first new route estimated the positive increments of a maximum of two differences of clocks. For F=o(n/log log n) this gives a positive lower density of the centre. Summing every exterior arrival without distinction would still cost o(W(n)) in the general case, insufficient for the desired o(ℓ(n)) estimate. The sharper argument counts the reverse crossings and exchanges the outgoing clocks one site farther out. In the final segment, an upper bound proportional to the number of visits to the outer site gains a vanishing multiplier from its farther neighbour. This makes the return cost negligible when the outer population exceeds a logarithmic threshold, without a quantitative bound on F.

The first proof attempt used a fixed doubling factor for the centre. On the crossing interval that growth factor need not equal two. Section 2 now tracks U/P, uses a compact range of ratios and a uniform strict margin. Iteration is written for U/P before converting to U/u. The fluid calculation adapted from #18611 then applies to all intervals with positive lower central density. If the centre instead has density zero, the maximum of clocks yields W(m)~W(n), and weighting both directions of the two central edges by 1/m gives a log-share drift. Crossings towards the balanced split become impossible, and an interior limiting split would require log m~2 log n. This gave the rate-free proof in [submission/five.md](submission/five.md).

The [first independent audit](five-review/log.md) checked 81,915 finite path states. The maximum can decrease, so the proof bounds its value by the sum of its positive increments. The audit also requested the explicit ratio iteration and a correction to the event-equivalence wording. Both are incorporated. The [second audit](edge-review/log.md) tested 15,360 path-centre-weight cases with 2,027,520 comparisons and 30,720 clock identities, and reviewed the vanishing-centre proof. [The compact-support investigation](compact-review/log.md) left multiple disconnected components possible. A general proof that any fixed five sites capture asymptotically all visits is still missing.

```sh
python3 -I -B -X utf8 five-review/check.py
python3 -I -B -X utf8 edge-review/check.py
python3 -B extension/check.py
python3 -B submission/check.py
python3 -B extension/check_inversion.py
```

Complete outputs and the role of each check are linked in README.md. The coordinator's clean-export script runs all five checks. The original profile proof and older failed approaches remain available in this tree.

## 2027-01-01 UTC · Final local screening and reproduction

The all-state GitHub check at 2027-01-01T19:31:48.300005+00:00 returned the following direct solution issues for this problem: #18611. The accepted-result, direct record and direct research-thread lookups were empty. Pinned comparisons are described in the draft and study notes. The original research thread is retained. An interruption affected the batch and some work continued in delegated review sessions. The batch record links the native thread, redacted tool excerpts and any reproduction failures.

From the parent workspace the coordinator ran the following commands. The two source scripts read the already selected problems and public manuscript links. The third reads an independent Git archive and stores each command, return code, stdout, stderr and digest under the timestamped replay directory.

```sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_newcomers.py
/usr/bin/python3 -B research/submission-refresh/replay17.py 91704
```

## 2027-01-01 20:01–20:06 UTC · New public claim and next-neighbour clocks

The 19:59:05 UTC snapshot in `../research/submission-refresh/round1703/refresh-20270101T195905Z/` contains #18689, created 19:35:05 and labeled needs-review. Read its `join.txt`, problem HTML, `issues-91704.json`, pinned `18689-proof.md` and #18611 pinned manuscript at `../research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18611.md`, along with `submission/proof.md`, `submission/five.md` and `extension/inversion.md`. #18689 claims a full solution and classification into a balanced triple or a pair. We do not adopt its proof as established. The earlier five-site result is no longer represented as the leading occupation advance.

Worked on the conditional balanced-triple alternative. Let C=L_2 and E count departures 2->3. On this profile, L_3=o(n) and L_1~n/4, so the probability of a departure from 2 to 3 tends to zero. The bounded martingale strong law gives E=o(C). Summation by parts makes returns from 3 contribute o(W(C)). The balanced endpoint clocks then give W(C)~W(n)/2, hence C=n/(log n)^(log 2+o(1)). Reflection covers -2. This exponent requires no extra decay assumption beyond the profile.

An early attempt asserted the return clock 3->2 could be exchanged directly with 2->1. This is false because the destination denominators differ. It was withdrawn before finalization. A precise o(ell(n)) remainder is instead proved under the explicit extra hypothesis that L_3 and L_-3 are each O(n/(log n)^r), r>0. The weighted departure martingale and dyadic bounds then control the true return costs. The endpoint imbalance is bounded by O(n loglog n/(log n)^p) for any p<log 2, which supplies the precision required for the inverse scale. The distance-three assumption follows from the stronger exterior-rate conclusion in #18611's middle-profile case, but is not claimed to follow from the bare profile or #18689.

For canonical w, the already recorded second-order inversion gives the constant 1/4. The admissible oscillatory weight in `extension/inversion.md` gives liminf zero and limsup infinity relative to that canonical expression on any path meeting the hypotheses. The existence or probability of such paths is not asserted. No new literature-wide novelty conclusion is claimed.

Independent standard-library diagnostic, exact rational arithmetic, all 8,191 nearest-neighbour paths up to 12 steps and weight w(k)=k+1:

```sh
python3 -I -B submission/leakage_check.py > submission/leakage_check_output.txt
```

It passed the arrival-clock identities, edge-flow relation, departure-to-return accounting, and martingale centering. These finite computations check algebra and do not prove the asymptotic theorem. The result and proof require expert review. No publication or commit was made.

### 20:07–20:09 UTC · Removing the additional far-side assumption

The coordinator observed that #18689 §3 implies the distance-three rate from the balanced profile. We checked this in detail and then reproved the needed local estimate. First, bounded outgoing clock martingales propagate L_i=n^{1-o(1)} from the linearly occupied centre through any fixed box. On dyadic windows, stop below a fixed n^{1-delta} weight threshold and apply Azuma and Borel–Cantelli to the edge clocks weighted by 1/(a_i a_j). Alternating opposite traversals synchronize their compensators. Summation by parts gives the local potential estimate with O(n^{-1/2+o(1)}) error uniformly on subintervals. The ratio (a_2+a_4)/(a_-1+a_1) tends to zero, so summing windows gives W(L_3)=o(W(n)), and inversion gives L_3=o(n/(log n)^b) for every fixed b>0. Reflection handles -3. Thus the earlier additional condition has been removed in the final theorem. The proof attributes the common-clock method to #18689 §3 and does not use that proposal's global classification. The preceding failed direct clock exchange remains recorded as part of the research history.

Reran `python3 -B extension/check_inversion.py` after the final derivation. It exited zero and printed canonical residuals 0.0834, 0.0541, 0.0398 and oscillatory residuals -0.0296, 0.2759, 0.2615 at t=10^4,10^6,10^8 respectively. These floating-point quadratures are diagnostics, not a proof of the inverse asymptotics.

## 2027-01-01 20:01–20:27 UTC · Edge exclusion and the full occupation law

The final search entry for this problem was timestamped 19:59:53 UTC. It recorded #18611 and #18689, both pending, with no accepted entry or direct research-thread match. The pinned #18689 proof at b5a309aeb0a06c5f5f13a55ebd66474d2c36f4fe had SHA-256 4ae468abfbb5acf32e638678b49479cfe5dc11335d03e7a615b438899288b8a2. The coordinator ran the following from the workspace. The BSS download first failed with curl exit 6 (DNS), then succeeded on authorized retry with the same command. The PDF is version 2 dated 10 September 2012, SHA-256 0b709d586635ef01a9ca568d6b5c70bfd220a45bed301c2e4397617da66dc597.

~~~sh
/usr/bin/python3 -B research/submission-refresh/refresh_five.py round1703
/usr/bin/python3 -B research/submission-refresh/round17_late.py
curl -fsSL --max-time 35 -o research/submission-refresh/round17/sources/1201.0658.pdf https://arxiv.org/pdf/1201.0658
pdftotext -layout research/submission-refresh/round17/sources/1201.0658.pdf research/submission-refresh/round17/sources/1201.0658.txt
sha256sum research/submission-refresh/round17/sources/1201.0658.pdf
sed -n '406,500p' research/submission-refresh/round17/sources/1201.0658.txt
~~~

Read the paused exponential construction and Lemma 3.2 on ordered local visits, and checked the weight shift and Qin's Theorem 1.1 in the cached 2612.44698v1 text. We used the actual monotone weight jumps throughout. An approximation by the derivative of the canonical weight would impose unsupported regularity. The [first edge calculation](edge-late/log.md) gave a lower bound somewhere on a square-root window, too weak to compare paths. Its limsup consequence was initially called an equivalence. The manuscript now states only the implication.

At 20:10–20:13 the coordinator identified the two-sided barrier construction, the induction on fixed outer distances and the coupled convolution argument. The [two-sided barrier log](submission/positive-log.md) records the positive-probability prefix, the role of the one-sided barrier in #18689 §2, the uniform probability at fresh records and the finite count check. It gives eventual geometric control of the whole exterior. The [balance log](edge-late/balance-log.md) records how summation by parts identifies the opposite logarithmic gaps with two convolutions. Taking their ratio cancels the common damping and forces asymptotic balance, then both window integrals grow like log log v in log time v. We corrected the denominator comparison on a doubling to w(t/2) at the current time t and applied the ratio barrier on the wider open interval to handle equality.

At 20:13–20:16 a close-pair discretization was considered for the edge case. Comparing two fixed ordered paths suffices. A large directional displacement costs a logarithmic ratio of weak counts, which is little-oh of the gain per window. Directional-index and jump-level accounting then give a gain larger than the change in ell on each window. See [the separate proof](edge-late/exclusion.md). Two delegated audits checked the direction of the index inequalities, cumulative credit, displacement bounds and the final iteration. One follow-up connection ended with a 403 after returning its first assessment. The other completed. The [exact finite test log](edge-late/jump-log.md) includes the initial failed assertion about whether each finite path reached a modified clock. The repaired test keeps every path and records coverage. It passed 17,812 ordered local prefixes and 2,895 comparable D prefixes, with 10 indices contributing at more than one positive jump.

At 20:17–20:21 we derived the classification using the synchronized-clock, stationary-block and ordered-transfer ideas of #18689. The [main manuscript](submission/core.md) chooses fixed quantile thresholds over the comparison range by averaging, with two explicit transition rules for the resulting interval. Section 4 uses the earlier local contraction from the five-site argument. Section 5 applies the common clock over [√n,n] to propagate the exponent through each fixed distance, then sums the remaining visits using the geometric bounds. Further delegated reviews checked §§1–5, including the quantile changes and delayed transfer normalization. We added explicit separation of direct funding and jump terms. The full claim builds on the prior affirmative proposal and adds exclusion of the edge, the exact exterior count and the hierarchy. It is subject to expert review.

The last checks from this directory were as follows. Complete outputs, inputs and limitations are indexed in [DATA.md](DATA.md) and [README.md](README.md).

~~~sh
python3 -I -B submission/leakage_check.py
python3 -I -B edge-late/jump_check.py
python3 -I -B submission/cuts_check.py > submission/cuts_output.txt
~~~

The integer cuts at q=100, δ=4 and thresholds 192 through 196 gave 2,005 endpoint tests, 6,035 close transitions and 20 inward moves. The independent crossing enumeration reproduced 4,563 qualified returns in 2,047 continuations. The coordinator's final clean replay from the parent directory is `/usr/bin/python3 -B research/submission-refresh/replay17.py 91704`. All eight commands and stream hashes are in that run's report.json, with full outputs beside it. The batch index resolves the run by commit. No problem-specific checker is provided.

## 2027-01-02 UTC · Publication comparison

The coordinator refreshed the problem page, status, accepted results, record graph, all-state issue search and linked conversations. The issue search for this project ran at 2027-01-02T04:15:12.205230+00:00. Listed accepted results at that snapshot were [#18611](https://github.com/OpenRSI-Foundation/physics-commons/issues/18611). See the [submission summary](issue.md) for the comparison and the exact scope. Status descriptions in earlier entries are historical. The [trace manifest](trace/manifest.json) describes the partial export. A local independent replay of 8 commands reproduced 8 stored output file(s) at the reviewed revision.
