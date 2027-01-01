# Derivation: equal-core-hour finite-archive comparison

## Inputs and status accounting

The public Cheon Table 1 gives 5,000 planned Li1Si1_02 starts at nominal volume 320 A3 and 3,000 planned Li1Si1_03 starts at nominal volume 400 A3. Both rows use eight cores. The local summary parser gives

| batch | clean | ionic-limit | other error | partial | missing | planned |
|---|---:|---:|---:|---:|---:|---:|
| Li1Si1_02 | 4,853 | 93 | 29 | 24 | 1 | 5,000 |
| Li1Si1_03 | 2,875 | 77 | 27 | 19 | 2 | 3,000 |

For the 02 lower result, all 147 non-clean planned slots are failures. For the 03 upper result, all slots except the 77 explicit ionic-limit rows are treated as scoreable opportunities. Thus M = 3,000 - 77 = 2,923. This gives the comparator every error, partial and missing slot as a potential success.

## Cost model and Table 1 condition

Let c_i >= 0 be the archived core-hour cost of planned slot i, including any slot with a known zero charge. Let T = sum_i c_i. A random permutation is drawn uniformly without replacement. Scan the permutation and execute a slot only when its cost fits in the remaining budget B = 414,500. The scan stops at the first slot that would exceed B. This is an archive reordering calculation.

The Table 1 values are rounded. The displayed 02 computation time 5.18e4 hours times eight is 414,400 core-hours, while the displayed total is 4.14e5 core-hours. The 02 full-batch claim therefore requires T_02 <= 414,500 under the chosen rounding and coverage convention. If uncharged missing slots have omitted positive cost U_02, this condition becomes 414,400 + U_02 <= 414,500 when the displayed time product is used. With only 4.14e5 as the nominal displayed total, the corresponding nominal headroom is 500 core-hours. If the table total covers only completed jobs, the result is stated for the reported-cost archive unless an upper bound on U_02 is supplied.

For 03, use T_min = 510,500 from the displayed 5.11e5 core-hour total under conventional nearest rounding. The theorem below is monotone in T for T>B, so any larger nonnegative omitted cost only reduces the tail bound. If the 5.11e5 entry is not a lower bound on the full planned-slot archive total, the numerical theorem is conditional and the relaxed sensitivity row T_min = 500,000 should be used instead.

## Reverse-suffix stopping identity

For a fixed permutation and T>B, let C be the number of slots completed before the first unaffordable slot and K=N-C. Let R_k be the sum of the last k costs in the permutation. Since every cost is nonnegative, the first C slots fit and the first C+1 slots do not. Therefore R_K = T - sum(first C costs) >= T-B, while R_{K-1} = T - sum(first C+1 costs) < T-B. Hence

    K = min { k >= 0 : R_k >= T-B }.

This is an exact reverse cumulative crossing, stronger than merely observing an implication. It also yields the all-slot Markov bound used in the earlier finite-budget audit.

## Scoreable tail bound

Let S_B be the number of scoreable slots completed within B in the 03 permutation. For x from 1 to M, let R_x be the cost after the x-th scoreable slot. The event S_B >= x implies that the prefix through the x-th scoreable slot costs at most B, so R_x >= T-B.

For a fixed scoreable slot, symmetry among the M scoreable slots gives probability (M-x)/M of lying after the x-th scoreable slot. For a fixed non-scoreable slot, symmetry among that slot and the M scoreable slots gives probability (M+1-x)/(M+1). If T_s and T_f are the costs in the two classes,

    E[R_x] = ((M-x)/M) T_s + ((M+1-x)/(M+1)) T_f
            <= ((M+1-x)/(M+1)) T.

The inequality holds because (M-x)/M <= (M+1-x)/(M+1) and all costs are nonnegative. Markov then gives

    P(S_B >= x)
      <= min(1, (M+1-x) T / ((M+1)(T-B))).

For fixed B, this expression decreases with T. Substituting T_min = 510,500 and summing the integer tail gives

    E[S_B]
      <= sum_{x=1}^{2923} min(1, (2924-x) 510500 / (2924 (510500-414500)))
      = 495642689 / 187136
      < 2648.57.

## Li1Si1_02 lower count and win probability

If T_02 <= B, any 3,000 selected slots fit. Since only 147 of the 5,000 planned slots are non-clean, every 3,000-slot subset has at least 2,853 clean slots. Under a uniform subset, the expected clean count is 3,000*4,853/5,000 = 2,911.8.

With independent permutations, let Q be the number of 02 non-clean slots in the first 3,000. Its hypergeometric mass is

    P(Q=q) = C(147,q) C(4853,3000-q) / C(5000,3000).

Combining this with the 03 tail bound at x=3,000-q gives a lower bound exceeding 0.97773735 for the probability that 02's clean count is strictly greater than 03's optimistic scoreable count. Without independence, x=2,853 gives a lower bound above 0.87087643.

## Independent verification

The script derive_corehour.py parses and hashes the local public summaries, evaluates all displayed fractions and prints the sensitivity table. The script small_exhaustive.py is a separate implementation. It enumerates every permutation for six N=5 cost vectors, every nonempty scoreable mask and every integer budget below the total. It verifies the reverse stopping identity, the all-slot tail/expectation bound and the scoreable tail bound. The file check_output.txt is the complete captured output.
