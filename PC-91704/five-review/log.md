# Review log

2027-01-01 UTC. Read the local snapshot of original problem #17962 at `research/submission-refresh/round17/refresh-20270101T171655Z/issues-91704.json`, pinned #18611 at `research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18611.md`, and `PC-91704/submission/proof.md`.

Checked the max-clock increment and winning-site implications, the weaker-rate full and partial doubling bounds, geometric summation using slow variation, and the three possible limits of the odd-site share. Separately checked the later proposed bare-F refinement for §5 and for crossings where the center and an exterior site both have macroscopic local time. The remaining sublinear-center case is outside this review.

Command from the workspace root, completed with exit status 0:

    python3 -I -B -X utf8 PC-91704/five-review/check.py > PC-91704/five-review/check_output.txt

The script enumerated 81,915 finite path states with exact fractions and 40,960 depth-13 paths. It found 3,958 positive and 882 negative max-clock increments, with every asserted finite implication passing. The diagnostic weight is w(k)=k+1. The calculation is an algebraic check, not a simulation or proof of the stochastic asymptotics.

No commit or publication was made. The unrelated `PC-91704/extension/` directory was already untracked and was not modified by this review.

2027-01-01 around 19:30–19:31 UTC. Read `PC-91704/submission/five.md` and independently audited §§1–3 and §5, with special attention to the variable center-ratio contraction and dependence on the exterior count. Added the revised-proof addendum to `review.md`. Found that the §2 summation must iterate U/P before converting to U/u, and identified ambiguous wording of the fixed-window event equivalence. Recorded a concrete correction and the narrower event statements. Verified the remaining reviewed rate estimates use F=o(n), including the application in the positive-center crossing argument. Section 4 was treated as an input to the §5 audit. No files outside the requested review note and this log were changed in this follow-up, and no commit was made.
