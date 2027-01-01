# Separating early acceleration from a change in the relaxation path

A follow-up to [PC-1909, #17784](https://github.com/OpenRSI-Foundation/physics-commons/issues/17784). We use the [Cheon et al. Li–Si archive](https://arxiv.org/abs/2012.02920), two archived workflows applied to the same starting cells and a common 2,000-ionic-frame budget. A denotes the default, B the variant with POTIM 0.8. The earlier [five-batch comparison](../li15_budget/coordination_README.md) established the number of clean exits. This study asks whether a faster traversal of the *same sampled path* suffices to explain them. All numbers refer to archived runs, with the exceptions explicitly identified as counterfactual replays.

**All 94 recoveries exhibit early acceleration. At least 16 of the 27 fast recoveries reach a structure outside a 0.10 Å neighborhood of every recorded default frame.** This lower bound permits an arbitrary choice of frame, periodic images, global translation and a permutation within each chemical species. A control comparison with the same atom count and similar initial volume and B duration gives 5 of 27. All 16 departures are detectable at one of the sampled milestones at least 50 B updates before termination.

![Two clock alignments and separation from the entire recorded path](paired.png)

## Paired evidence

Of 800 B identifiers, 789 have a clean or explicitly ionic-capped B path. Of these, 770 also have an eligible A path. We verified atom ordering, starting coordinates modulo integer shifts and starting lattice for all 770. The maximum initial coordinate and cell discrepancies were zero. Initial forces and energies already differ slightly in some pairs. Printed driver settings include different core counts. Attribution is to the paired workflow change. The publicly released data do not isolate POTIM from every other numerical change.

| Transition A to B | Pairs | 2t better on first 50 | 2t better over common window | Ten consecutive deviations >0.1 Å | Still above at the end of that window |
|---|---:|---:|---:|---:|---:|
| Both clean | 671 | 657/660 | 637 | 137 | 79 |
| Ionic cap to clean | 94 | 94/94 | 80 | 46 | 35 |
| Clean to ionic cap | 1 | 1/1 | 1 | 0 | 0 |
| Both at ionic cap | 4 | 4/4 | 4 | 2 | 2 |

The first calculation preserves the recorded site indices. At update $t$ from zero, wrap each fractional difference component into the central unit interval, multiply by the common initial lattice and take the RMS norm over atoms. Average over $1\le t\le\min(n_B-1,\lfloor(n_A-1)/2\rfloor)$ or the first 50 updates when available. Compare A at $2t$ with A at $t$ on the same window. Eleven common successes have too short a window for the first-50 result. The ten-frame column counts the first contiguous run of discrepancies at $2t$. Subsequent merging is possible.

In the 94 recoveries, the median first-move norm ratios B/A are 1.999998 for fractional atom moves mapped into the starting lattice and 2.000011 for the cell update. The median of each run's first-50 mean RMS displacement is **0.007335 Å at 2t versus 0.210778 Å at t**. The same 94/94 preference holds separately for log volume, relative lattice norm, absolute free energy per atom and RMS force-vector differences. The 82 recoveries outside the initial 23-pair sample give 82/82 on displacement. Whole-window medians are 0.030752 and 0.400505 Å. Common successes have a median frame-count ratio of 1.9920. These observations give direct evidence for early step rescaling.

A strict twice-as-fast path and a deterministic common stopping test evaluated on corresponding states would require A to stop by frame $2(n_B-1)+1$ whenever B stops. For 27 of the 94 recoveries this is at most 1,999, yet A reached 2,000 without clean termination. These assumptions jointly fail. The geometric certificate below also rejects arbitrary recorded-frame matching for a subset. The remaining 67 recoveries extend beyond the shared time horizon. Their terminal differences alone cannot distinguish branching from extra effective relaxation time.

## A lower bound that allows all recorded frames and permutations

Let $M$ be the invertible initial lattice with lattice vectors in rows. For fractional coordinate arrays $X$ from A and $Y$ from B, the squared target discrepancy is the minimum of

$$
N^{-1}\sum_i\left\|(x_i-y_{\pi(i)}-k_i-t)M\right\|_2^2
$$

over permutations preserving species, $k_i\in\mathbb Z^3$ and $t\in\mathbb R^3$. We deliberately compare positions using the same reference cell. This removes bulk strain from the displacement measure. We fix the lattice basis in the files. The test does not consider alternative basis transformations, arbitrary rotations or interpolated frames between recorded updates.

For each fractional axis $j$, drop the other coordinates and minimize the mean squared scalar residual to obtain $b_j$. The permitted assignment can now vary by axis, giving a relaxation. The implementation [transport.py](transport.py) uses the following finite calculation.

1. Sort both species separately on the unit circle. Within one species fix a translation and consider the sorted lifted targets assigned to sorted source values. An inversion can be removed by the squared-distance rearrangement inequality. If the spread of lifts is $\delta>1$, exchange their extreme assignments and shift the new lower and upper assignments by $-1$ and $+1$, respectively. The change of squared cost for those two matches is $2(\delta-1)(\Delta x-1)<0$ as the sorted source span $\Delta x<1$. Thus one can use an ordered lift of span at most one. Such lifts consist of cyclic shifts of the sorted target, adding one at the wrap, plus a common integer. Equal endpoints allow tied orderings.
2. For each cyclic pairing of each species compute mean $\mu_s$ and population variance $v_s$ of source minus lifted target. Let $p=N_{\rm Li}/N$. Minimizing the common translation removes the pooled mean. Minimizing the relative integer offset of the species leaves
$$
p v_{\rm Li}+(1-p)v_{\rm Si}+p(1-p)\operatorname{dist}(\mu_{\rm Li}-\mu_{\rm Si},\mathbb Z)^2.
$$
Take its minimum over the two finite shift indices.
3. Write $h_j=1/\|(M^{-1})_{:j}\|_2$ and $U=M^{-1}\operatorname{diag}(h)$. Each Cartesian residual projected on column $j$ of $U$ equals its fractional component times $h_j$. For every admissible assignment, apply Cauchy–Schwarz to each such projection, the spectral norm to their sum and the smallest singular value to the original fractional vector. The RMS discrepancy is therefore bounded below by
$$
L=\max\left\{\max_j h_j\sqrt{b_j},\
\frac{\sqrt{\sum_j h_j^2 b_j}}{\|U\|_2},\
\sigma_{\min}(M)\sqrt{\sum_j b_j}\right\}.
$$
4. Take the minimum of $L$ over **all** recorded A frames. If it exceeds 0.1 Å plus a numerical guard of $10^{-9}$ Å, the entire recorded path is excluded at that tolerance. A small lower bound is inconclusive. We also compute an upper bound using the recorded index correspondence, zero translation and componentwise periodic wrap, taking the best A frame.

| B query | Starts | Excluded at 0.10 Å | Explicit match below 0.10 Å | Undecided |
|---|---:|---:|---:|---:|
| Recoveries at last common double-rate update | 94 | 32 | 61 | 1 |
| Fast recoveries at termination | 27 | 16 | 10 | 1 |
| Later recoveries at last common double-rate update | 67 | 16 | 51 | 0 |
| Both clean at last common double-rate update | 671 | 66 | 600 | 5 |

The fast-recovery terminal exclusion counts are 17, 16 and 14 at 0.05, 0.10 and 0.20 Å. Of the 23 fast recoveries outside the original exploration, 13 pass the 0.10 exclusion test. Counting later termination too gives 57/94 terminal exclusions. This metric describes sampled geometry. It supplies neither the first failed electronic iteration nor proof of different relaxed basins. [Per-start bounds](transport.csv) · [All sensitivity thresholds](transport-groups.csv)

## Controls and timing

After seeing terminal results, match the 27 fast recoveries to 27 distinct members of the 646 shared successes with B length at most 1,000. Require the same atom count. Minimize the total of squared log ratios of initial volume and B length. All matches are within a factor of 1.086 in volume and 1.062 in length. B length is an outcome, so this describes comparable durations. Shorter A trajectories can make control exclusions easier. Both facts limit causal interpretation.

At the endpoint 12 matched pairs exclude only the recovery, one only the control, four both and ten neither. At updates 1, 25 and 50 no pair has an exclusion. At update 100 the counts are 3 versus 2 among 27, at 200 they are 9 versus 2 among 26, and at 400 they are 14 versus 4 among 23. Milestones use pairs with both B paths still observable. The first *sampled* detection is an upper bound on the first geometry departure. [Match design](milestones-plan.md) · [All matches](matches.csv) · [Milestones](milestone-summary.csv)

## Switching and computation budget

The initial 100-frame volume rule [appeared beneficial in 23 pairs](../trajectory_followup/README.md). Across 789 valid B trajectories it fires before termination ten times. Restarting A at the original input with only the remaining ionic budget recovers `600044` but loses `700001`, whose B run succeeds at 695 frames. The other eight switches retain success. The rule adds 3,517 frames and gains zero clean exits.

The exploratory [two-window rule](cycle-plan.md) also requires noncontracting oscillations and mean consecutive full-force cosine at most −0.95. It fires only at frame 213 in `600044`. The A path completes in 181 more frames, giving 394 in total. Across the 789 usable histories, the retrospective replay changes 781 to 782 clean exits and 426,379 to 424,773 frames. The sole gain was known during design. The 747 additional comparable starts give zero switches. This finding measures feasibility under exact replay from the first frame. A new run would incur start-up, electronic and wall-clock costs. The 11 malformed or otherwise ineligible B histories give conservative 800-start replay ranges of [781,792] and [782,793]. [Every action](replay.csv) · [All denominators and costs](payouts.csv)

## Scope and reproduction

The [GNoME question](https://openrsi.foundation/openrsi-physics/commons/p/PC-001909/) asks about particular failed composition batches and changes to starting structures or volume. Their failed trial files remain unavailable. This result identifies differences in ionic progress on the **public Li–Si analogue** and a way to test a proposed explanation on new archives. The [silica experiment](../trajectory_followup/README.md) separately studies the timing and specificity of electronic-failure proxies. The earlier [starting-generator analysis](../retry/effect.md) applies to the published GNoME-related batch counts. Each source supports a different inference.

[Commands, data and outputs](DATA.md) · [Research log](log.md) · [Offline audit](audit.log) · [Independent raw-frame check](independent.log) · [Independent transport check](transport-verify.log)
