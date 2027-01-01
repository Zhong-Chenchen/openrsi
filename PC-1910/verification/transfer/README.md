# Accurate crystal energies beyond element-conserving interpolation

**Twenty OQMD crystals across 18 formulas pass a strict 0.10 eV/atom test at both 20,000 and 55,000 training structures. Even an oracle choosing a different composition-preserving convex mixture of training energies for every test structure misses all 20 at both sizes.** In each case the correct elemental fractions are attainable. For 12 of these crystals every individual fitted network also passes. Fresh training draws give 12 and 21 such ensemble examples on their respective matched panels. The same scalar criterion yields zero persistent examples in the two comparison databases. [Case list](mixture/joint.csv) · [Draws](replications/summary.csv) · [Proofs and reproduction](DATA.md) · [Log](log.md)

This is a contribution to [PC-1910](https://openrsi.foundation/openrsi-physics/commons/p/PC-001910/). [Li et al.](https://arxiv.org/abs/2406.06489) motivate checking representational overlap. [#13890](https://github.com/OpenRSI-Foundation/physics-commons/issues/13890) and our [#17785](https://github.com/OpenRSI-Foundation/physics-commons/issues/17785) assessed matched structures. Here we exhibit directly verifiable obstructions to three ways of interpolating and ask which high-order responses the fitted predictor needs. The original 75% example and the later tolerance scan play no role in panel selection. All targets and errors refer to whole crystals. [Challenge #4734](https://github.com/OpenRSI-Foundation/physics-commons/issues/4734)

![Left, worst graph error and best attainable mixture error; right, a certificate at two sizes](transfer.png)

The shaded upper-left region on the left is the strict graph hit with both mixture errors at least 0.10. The smaller of the two lower bounds is plotted against the larger of the two graph errors. Axes switch to logarithmic spacing above 0.10. Overlapping symbols occur. The right panel shows the entire attainable interval for one example. The orange point comes from the ensemble and the dotted line marks the DFT field.

## A checkable example

OQMD **1505989**, AsGaNdPdRh, has reference energy −0.885862926 eV/atom. Its same-formula low-p control is 1505992. All six individual fits at each size are accurate, with maximum error 0.050497. The following error floors allow the oracle to use the true answer when selecting the weights. A larger floor is a stronger obstruction.

| Quantity | 20k | 55k |
|---|---:|---:|
| Fraction of sites above the coverage threshold | 0.80 | 0.60 |
| Ensemble absolute error | 0.025796 | 0.026958 |
| Training rows containing only eligible elements | 11 | 31 |
| Training-reference mixture error floor | 0.433665 | 0.206224 |
| Training-prediction mixture error floor | 0.343594 | 0.266713 |
| Five-neighbor poor-site replacement error floor, including all distance ties | 0.130558 | 0.234138 |
| Least certified hidden-space margin over six fits | 0.001758 | 0.002494 |
| Error upper bound under independent high-order perturbations | 0.036217 | 0.096141 |

The last row remains below tolerance even if the contributions requiring at least five local species vary independently over their signed ranges. This post hoc example is the only one satisfying all columns of [the intersection test](mixture/joint.csv). On new draws its largest individual error is 0.06309 and 0.07285 and the smallest mixture floor is 0.24052 and 0.18795 respectively. It loses matched high-p membership in both redraws, including a drop to zero poor sites at the larger size in the last draw. Its 20-neighbor interval also admits a hit. [Exact entry-level values](hull/cases.csv) · [Tied neighbor intervals](hull/ties.csv) · [Repeated fits](replications/cases.csv)

## What the experiment measures

Train from scratch using crystals with at most four distinct elements. Hold out repeated reduced formulas containing at least five elements. Use one nested training order at a time. Average the seed forecasts before taking the absolute error, count each crystal once, and call a strict error below 0.10 eV/atom a hit. A second threshold is 0.05. The descriptor uses a 4 Å periodic neighborhood, two tapered Gaussian radial sums per species, a fixed seven-coordinate species projection per radial channel, Euclidean distance and a same-central-species requirement. Translation, rotation and atom order leave those sums invariant. The fitted one-step graph network receives the full species-resolved sums and central identity. [Equations](../../derivation.md) · [Model code](../../scripts/learn.py)

Use the 75th percentile of 2,500 development crystals' site distances to the 55k training prefix. For the three data sources the fixed thresholds are 0.8225814051, 0.3334180526 and 0.4801388228. A site is poor if its distance to the nearest actual training site exceeds this threshold. Write $p_n$ for the poor-site fraction. Low means $p_{20000}<1/2$, high means $p_{55000}\ge 1/2$. Nesting makes these groups persistent. Each formula must have structures on both sides. Single-size comparisons including movers and all pairwise quarter-bin contrasts use their own overlapping support. The original 20k/55k nested training sets share a single development set, and the test structures are identical at both sizes.

| Source and seeds | Supported formulas | Low MAE, hits at 20k → 55k | High MAE, hits at 20k → 55k | High hits at both |
|---|---:|---|---|---:|
| OQMD, 1910–1915 | 54 | 0.10244, 65/95 → 0.06567, 73/95 | 0.08609, 50/63 → 0.05000, 57/63 | 49/63 |
| Materials Project, 1913–1918 | 50 | 0.08071, 61/87 → 0.04844, 75/87 | 0.14416, 41/67 → 0.10988, 44/67 | 35/67 |
| JARVIS U5, 1910–1912 | 5 | 0.06598, 9/11 → 0.03431, 11/11 | 0.12848, 3/9 → 0.06905, 5/9 | 2/9 |

The full OQMD panel contains 12,374 H-free structures with 3,386 formulas. Its single-size binary comparison has 374 and 105 supported formulas. Materials Project (MP) contains 3,265 structures and JARVIS 463. The OQMD and MP chemistry overlap across databases and the label conventions differ. Each comparison stays within a single source. The OQMD adaptation and MP snapshot lack complete per-job DFT settings. U5 recomputes one consistent unary reference from the JARVIS data. [All bins](bins.csv) · [JARVIS tables](lookup/jarvis-anchored.csv) · [Source audit](../../evidence/pairwise/source-audit.txt) · [OQMD audit](../../evidence/oqmd/README.md)

The formula-weighted high-minus-low MAE difference at 55k is +0.00496 [−0.00382, +0.01363] on OQMD and +0.07755 [+0.03855, +0.11958] on MP. Formula weighting and crystal weighting can give different signs. In the fixed high group, selecting the lower half by ensemble disagreement gives 27/31 two-size hits on OQMD versus 20/31 by poor fraction. MP gives 18/33 by either rule. A high $p_n$ alone is a weak guide to which crystals will be accurate. [Paired contrasts](contrasts.csv) · [Selective prediction and split-seed checks](diagnostic.csv)

## Three interpolation tests

**1. Can the energy be obtained by mixing actual training crystals?** Let $x_j$ be atomic fractions of training row $j$ and $e_j$ its per-atom formation energy. For a query with fractions $x$, consider every nonnegative vector $w$ satisfying $\sum_j w_j x_j=x$. Summing coordinates gives $\sum_j w_j=1$. A positive weight on a row containing an absent species violates a zero coordinate of $x$. The compatible rows therefore give an exhaustive search. The attainable scalar set is the closed interval

$$
[L,U]=\left[\min_w\sum_j w_j e_j,\quad\max_w\sum_j w_j e_j\right].
$$

The smallest possible absolute error is $\max(0,L-y,y-U)$ at query energy $y$. A positive mixture proves feasibility. A dual vector $d$ with $d\cdot x_j\le e_j$ for every eligible training row gives $d\cdot x\le L$ by multiplication and addition. Repeat for $-e$ to upper-bound $U$. We solve the linear programs numerically, reconstruct the primal weights as fractions, round the dual coefficients to a fixed grid and subtract a common slack from every coordinate to restore all inequalities. The [independent verifier](check_mixture.py) uses integers and fractions on the exact stored numbers. The maximum primal-dual bracket width over all six panels is below $2.70\times10^{-10}$ eV/atom. This proof is invariant to any common additive change of elemental references, since every feasible energy and the target shift by the same linear form in $x$.

| High group | Mixture feasible at both | Also graph hits at both | Reference mixing fails at ≥1 size | Fails at both | Both failures with all seeds accurate |
|---|---:|---:|---:|---:|---:|
| OQMD | 43/63 | 33 | 32 | **20** | 12 |
| MP | 67/67 | 35 | 1 | 0 | 0 |
| U5 | 9/9 | 2 | 0 | 0 | 0 |

At 0.05 the corresponding OQMD counts are 43, 14, 14 and 10 through the two-size exclusion. All 20 main exclusions also hold using the fitted ensemble predictions on the training rows. OQMD's low group gives 19 persistent examples among 73 feasible structures. The different densities of the finite training sets matter. These tests address an energy interpolation family with exact elemental conservation. They allow arbitrary access to structure, identity and outcome for choosing weights. They leave nonlinear functions of composition, signed weights and other unconstrained estimators open. [Both tolerances and controls](mixture/summary.csv) · [All attainable ranges](mixture/cases.csv) · [Rational verification](mixture-independent.log)

**2. Is the query a convex interpolation in the fitted network?** For each separate network take its 32 pooled final hidden features $z$, immediately before the affine output. A direction $v$ with $v\cdot z-\max_j v\cdot z_j>0$ separates the query from all training convex mixtures. This follows from linearity for any mixture, irrespective of the search algorithm. For compressed training coordinates $\tilde z_j$ use a per-coordinate error cap $b$ determined from the full-precision matrices. Subtract $|v|\cdot b+10^{-10}$ from the computed margin. Every positive claim has this lower bound above $10^{-7}$. Nonpositive certificates remain undecided. Independent uncompressed replay checked every direction for all 332 structures.

Of the accurate high-p cases with feasible composition, **24 OQMD, 12 MP and 2 U5** separate for every seed and size, also at the stricter margin $10^{-4}$. Among OQMD's 20 scalar exclusions, 13 also meet this stricter condition. Jointly concatenated seed representations separate *all* 332 high and low cases at both sizes, so that looser diagnostic alone has little discriminatory power. A scalar may lie inside the reachable energy range despite hidden-space separation. [Margins and per-seed errors](hull/cases.csv) · [Summary](hull/summary.csv) · [Independent replay](hull-independent.log)

**3. Can nearby real training sites substitute for poorly covered sites?** Keep every covered site unchanged, allow each poor site an arbitrary convex mixture of fitted ensemble site readouts among its $k$ closest same-center training sites, and average over the crystal. The sum of scalar intervals is the interval of sums, so the two endpoints are attained by selecting individual minima and maxima. The rule uses the network's fixed internal decomposition. It requires no local DFT energy. At $k=5$, among 49, 35 and 2 raw high-p persistent hits, 16, 10 and 0 lose the possibility of a hit at one or both sizes. Direct all-training-site distances with every fifth-place tie included give the same counts. At $k=20$ these numbers drop to 4, 3 and 0 under the recorded ranking. Equal-weight replacement at $k=5$ gives only 6, 22 and 2 persistent hits in the entire high groups. Five OQMD examples simultaneously pass the hidden and scalar exclusions and fail the tied five-site rule at **both** sizes. [Every intervention](lookup/results.csv) · [Full-tie intervals](hull/ties.csv)

## Which chemically unsupported responses matter?

For one center, fix its identity and same-species radial channels. Let $S$ be the other species with nonzero inputs. Write $f(T)$ for the site readout keeping both radial channels for $T\subseteq S$ and zeroing the others. The anchored coefficient is

$$
b_T=\sum_{V\subseteq T}(-1)^{|T|-|V|} f(V).
$$

Summing over $T\subseteq S$ gives coefficient $(1-1)^{|S\setminus V|}$ on each $f(V)$, so the sum recovers $f(S)$. Keeping $|T|\le3$ preserves every training prediction for every parameter choice because each training crystal has at most four species including the center. The `seen` rule retains the empty term and subsets jointly present at some training center of the same species. Every actual training motif contains all its own subsets. Masking can take the radial vector off the physical manifold. The decomposition depends on the zero anchor. The order counts distinct species. [General anchored decompositions](https://web.maths.unsw.edu.au/~fkuo/pubs/ksww09-decomp.pdf) · [Species and body-order context](https://arxiv.org/abs/2402.07472)

For an edited pooled prediction $q$, bound any independent multipliers in $[-1,1]$ on removed terms by $|q-y|+\mathrm{mean}_{i,s}\sum_{T\text{ removed}}|b_{i,s,T}|$, where $i$ indexes sites and $s$ seeds. The triangle inequality gives a sufficient test for simultaneous success at both sizes. The more restrictive pooled-scalar family has worst error $|q-y|+|f-q|$ for a given crystal by choosing the sign.

| High group | Original | Up to four species | Seen subsets | Up to three species | Independent-term robust for four |
|---|---:|---:|---:|---:|---:|
| OQMD / 63 | 49 | 46 | 7 | 26 | 36 |
| MP / 67 | 35 | 24 | 19 | 5 | 13 |
| U5 / 9 | 2 | 3 | 2 | 0 | 0 |

There are 27 and 13 genuinely five-species-exposed robust hits in OQMD and MP. Same-formula gap advantage is the MAE of predicting zero difference minus the graph gap MAE, averaged within formula then over formulas. Its change from 20k to 55k is +0.01148 [0.00489, 0.01862] on OQMD and +0.02162 [0.00793, 0.03524] on MP. Removing all five-species-and-higher responses gives +0.01145 and +0.02527. This isolates a lower-order extension that suffices for part of the accuracy. The harsher `seen` results show considerable sensitivity to which lower-order responses remain. [All edits](interaction/results.csv) · [Gap comparison](interaction/gaps.csv) · [U5 gaps](lookup/jarvis-gaps.csv)

## Changing the training sample

We kept the test set, original threshold and development rows, drew two additional source permutations and trained three new seeds at both sizes on each. Comparing three seeds throughout gives the counts below. The first row uses the first three of the original six seeds.

| Draw | High on fixed support | Two-size hits | Feasible hits | Two-size exclusions | Distinct formulas | Exclusions passing each seed |
|---|---:|---:|---:|---:|---:|---:|
| 93254 | 63 | 50 | 34 | 20 | 18 | 16 |
| 93255 | 39 | 27 | 18 | 12 | 12 | 10 |
| 93256 | 55 | 45 | 31 | 21 | 21 | 20 |

Only 7 and 2 of the original 63 retain matched high membership. Of the 20 original scalar witnesses, 15 and 18 stay accurate, 3 and 11 stay accurate with both mixture exclusions, and 1 and 0 also retain fixed high membership. This distinguishes a repeatable phenomenon from a stable list of individual structures. The source draws share test labels and overlap the original 55k prefixes in 3,026 and 3,139 rows. The point counts describe those particular fits. [Draw-by-draw table](replications/summary.csv) · [All matched MAEs](replications/bins.csv) · [Independent weight and support checks](repeat-independent.log)

## Interpretation and checks

The graph can interpolate some continuous motif responses while extrapolating in other coordinates. This study rules out each specified convex family on explicit members of the test population. It cannot identify a unique microscopic energy contribution, an error guarantee for a new database or a property of all representations. The primary 50% pair test still yields zero OQMD or MP pairs with gap at least 0.20 and both members within 0.10 at both sizes, despite individual successes. In particular, the mixture obstruction allows no inference that every high-p structure requires resolving an unusually large same-formula energy gap.

The OQMD graph and composition comparison and rank rule were fixed before these fits. Anchors, neighbor substitution, representation separation, scalar tests and redraws are successive exploratory follow-ups with earlier outcomes known. Formula intervals are conditional percentile intervals from 3,999 whole-formula resamples (seed 191057). Their scope excludes randomness in model fitting and multiple-study selection. U5 has five formulas. [Chronology and failed runs](log.md) · [Complete reproduction instructions](DATA.md) · [Independent CSR audit](../transfer_audit/audit-report.md)
