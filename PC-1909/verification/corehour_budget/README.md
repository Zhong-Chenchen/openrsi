# Equal core-hour finite-archive bound

This folder contains an exact finite-archive accounting result for the public Cheon Li1Si1_02 and Li1Si1_03 summaries. It does not run VASP. The result treats the archived cost of every planned slot as a nonnegative additive cost and randomizes only the execution order of the already archived slots.

Cheon Table 1 reports eight cores for both LiSi batches, 5.18e4 hours and 4.14e5 core-hours for Li1Si1_02, and 6.38e4 hours and 5.11e5 core-hours for Li1Si1_03. The summary files verify 4,853 clean, 93 ionic-limit, 29 other-error, 24 partial and 1 missing slot for the 5,000 planned 320 A3 starts. The 3,000 planned 400 A3 starts contain 2,875 clean, 77 explicit ionic-limit, 27 other-error, 19 partial and 2 missing slots.

## Main bound

Use a common archive budget B = 414,500 core-hours and a maximum of 3,000 starts. If the Li1Si1_02 total archived cost over all planned slots is at most B, every selected 3,000-slot prefix fits. Its 147 non-clean planned slots imply at least 2,853 clean exits for every selected subset. A uniform 3,000-slot sample has expected clean count

    3000 * 4853 / 5000 = 2911.8.

For Li1Si1_03, give a success opportunity to every slot except the 77 explicit ionic-limit rows. This is optimistic because the 27 errors, 19 partial rows and 2 missing rows are all credited if they complete. There are M = 2,923 opportunities. If T is the total nonnegative additive archive cost and T >= T_min = 510,500, then the reverse-suffix stopping proof gives

    E[scoreable successes by B] <= 495642689 / 187136
                                      < 2648.57.

The T_min assumption follows from the 5.11e5 core-hour Table 1 entry under conventional nearest rounding. If that printed aggregate excludes uncharged missing slots, the theorem applies to the recorded-cost accounting with those slots assigned zero cost. If their omitted costs are nonnegative, the T_min sensitivity table remains conservative once the total still exceeds T_min. The 02 full-batch claim needs the separate headroom condition. The displayed 5.18e4 hours times eight gives 414,400 core-hours, leaving 100 core-hours at B. Using only the displayed 4.14e5 total gives 500 nominal core-hours of headroom and requires the rounding convention.

## Reverse suffix proof

For a random permutation, let R_x be the sum of the costs after the x-th scoreable slot. Getting x scoreable completions within B implies R_x >= T-B. Every scoreable slot is in this suffix with probability (M-x)/M. Every non-scoreable slot is in it with probability (M+1-x)/(M+1). Therefore

    E[R_x] <= T (M+1-x)/(M+1).

Markov's inequality gives

    P(S_B >= x) <= min(1,
      (M+1-x) / ((M+1)(1-B/T_min))).

Summing this tail for x=1,...,M gives the expected upper bound above. For all slots, if K is the number left incomplete, the stronger identity is

    K = min { k : sum of the last k costs >= T-B }.

The small exhaustive checker verifies this identity and both tail inequalities on every permutation in six N=5 cost families, every nonempty scoreable mask and every integer budget below the total.

## Win probability

With independent uniform permutations for the two archives, let Q be the number of Li1Si1_02 non-clean slots among the first 3,000. Then

    P(Q=q) = C(147,q) C(4853,3000-q) / C(5000,3000).

Weighting the lower bound 1 - P(Li1Si1_03 >= 3000-q) gives a lower bound exceeding

    0.97773735.

Without any independence assumption, Li1Si1_02 always has at least 2,853 clean slots and the same tail bound gives

    P(Li1Si1_02 > Li1Si1_03) >= 0.87087643.

The compared 03 count is the optimistic scoreable count. Actual clean 03 successes can only be lower.

## Sensitivity and limitations

The scripts print exact fractional bounds for T_min values from 500,000 through 550,000, extra omitted costs, and budgets from 414,000 through 420,000. The upper bound is approximately 2,648.5694307883 at T_min = 510,500 and 2,673.4979960160 at T_min = 500,000. Larger nonnegative omitted costs lower the upper bound for 03, while uncharged 02 costs can invalidate the full-batch-in-budget statement once they exceed its headroom.

This is a finite archive reordering result. It assumes additive archived core-hour costs, a uniform order independent of costs and statuses, and the same eight-core accounting used in Table 1. It does not compare wall time, SCF iterations, memory, setup or restart overhead. It is not a causal starting-volume intervention and does not identify a GNoME-specific mechanism.

Reproduce with

    sh verification/corehour_budget/check.sh > verification/corehour_budget/check_output.txt
