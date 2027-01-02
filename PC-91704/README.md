# PC-91704 · A balanced triple almost surely and its outer visit counts

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

[Main proof](submission/core.md) · [Submission summary](issue.md) · [Research log](log.md) · [Data and diagnostics](DATA.md)

Under the weights in [PC-91704](https://openrsi.foundation/openrsi-physics/commons/p/PC-091704/), the proposed theorem gives a unique random centre c with limiting occupation (1/4, 1/2, 1/4) around it. Each adjacent outer site receives asymptotically R(n)=W⁻¹(W(n/2)/2) visits. The total exterior count is asymptotic to 2R(n). For the eventually exact canonical weight this gives n/[2(log n)^(log 2)]. At every fixed distance d≥2 we obtain log(n/L_n(c±d)) ∼ (log 2)(log log n)^(d−1). Expert review is pending.

[Denis Titov, #18689](https://github.com/OpenRSI-Foundation/physics-commons/issues/18689) had already proposed an affirmative answer, allowing a limiting pair or a balanced triple. We credit its barrier, local synchronization, stationary-block description and ordered-jump comparison. The [classification proof](submission/core.md) derives the reduction with a cumulative-mass cut. [Feng-Yuan Kuang, #18611](https://github.com/OpenRSI-Foundation/physics-commons/issues/18611) had obtained a five-site criterion under a logarithmic-power exterior bound and a leakage lower bound. At the January 2 check #18611 was accepted and #18689 was pending.

## New arguments

- [Edge balance](edge-late/balance.md) and [edge exclusion](edge-late/exclusion.md) rule out a fixed pair independently of the global classification. The time-integrated weak shares force amplification of directional discrepancies between two ordered paths. The [window lower bound](edge-late/proof.md) was the first step.
- [Adjacent asymptotics](submission/leakage.md) give the exact inverse scale. Section 5 of the main proof extends it to all fixed layers and sums the tail. The [two-sided construction](submission/positive.md) gives positive probability to centre 0 and records the geometric bounds used for the infinite tail.
- [The earlier five-site argument](submission/five.md) removed a rate assumption in #18611. Its local contraction is used in §4 of the main proof. Earlier drafts retain the limitations known when they were written.

## Proof reviews and data

- [Positive-centre audit](five-review/review.md) tracks the first weaker-rate approach and reviews the final contraction. The proof now explicitly iterates U/P and distinguishes a prescribed window from the existence event.
- [Vanishing-centre audit](edge-review/review.md) checks the clock maximum, alternating weighted crossings and uniform interval estimates. Its finite test covers 2,027,520 comparisons.
- [Earlier profile](submission/proof.md) proves direct endpoint balance under an additional three-site exterior-rate hypothesis. [Earlier necessary bound](extension/proof.md) overlaps the stronger leakage bound in #18611. [Inverse scale](extension/inversion.md) computes its canonical constant and an oscillatory counterexample to universality of the prefactor.
- [Additional exploration](compact-review/log.md) records the limitations of a finite-support approach under convergence assumptions. The development history, failed routes, sources and commands are in [log.md](log.md).

## Reproduction

Python 3.10 standard library, no external data. The finite-path checks verify algebraic identities and the inverse-scale check numerically investigates an integral. These are diagnostics for a mathematical proof that requires expert review.

```sh
python3 -I -B submission/leakage_check.py
python3 -I -B edge-late/jump_check.py
python3 -I -B submission/cuts_check.py
python3 -I -B -X utf8 five-review/check.py
python3 -I -B -X utf8 edge-review/check.py
python3 -B extension/check.py
python3 -B submission/check.py
python3 -B extension/check_inversion.py
```

The outputs include [paired jumps](edge-late/jump_check_output.txt), [moving cuts and barriers](submission/cuts_output.txt), [next-neighbour identities](submission/leakage_check_output.txt), [maximum clock](five-review/check_output.txt), [edge comparisons](edge-review/check_output.txt), [weighted flow](extension/check-output.txt), [original profile](check_output.txt) and [inverse scale](extension/inversion-output.txt). No problem-specific official checker is supplied. [Submission summary](issue.md).
