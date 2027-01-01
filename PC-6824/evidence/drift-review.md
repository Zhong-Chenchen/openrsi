# Independent review of the common-offset experiment

2026-12-29 17:19–17:36 UTC (2026-12-30 01:19–01:36 China Standard Time). The independent implementation used the four local files [design](design.md), [baseline](baseline.md), [plot aggregates](../results/paper.json) and [split counts](../results/splits.json). It used the summary data only. All losses and means below are in eV/atom.

**An exact integer calculation puts the full-size MAE after any constant H offset at or above 235272/277260 = 0.84856091755.** This exceeds the 33% raw central MAE, even allowing 0.000001 for reading that curve. It uses the single-bin strokes, equal pooling of one 13,863-case full run, and 428 observations outside the plotted window. It discards the contribution of 890 unresolved in-window observations. It needs neither the full-size S19 MAE nor a tail cutoff. The comparison concerns the published central values. Training variation remains unknown.

## Estimand and limits of identification

Write \(X_s=\hat Y_s-Y\) for the error of a uniformly selected fit at scale \(s\) and a uniformly selected H structure. Write \(A_s=E|X_s|\) and \(\mu_s=EX_s\). When the target weights agree across scales, the mean prediction difference is

\[
d=E\hat Y_b-E\hat Y_a=\mu_b-\mu_a.
\]

Subtract \(d\) on H inputs only. The new signed bias is exactly \(\mu_a\), and the new MAE is \(L=E|X_b-d|\). The correction requires predictions alone. All pairings of the residuals across scales produce the same answer for this pooled coefficient. A separate coefficient per fit, the MAE of an ensemble prediction, and nonuniform or mismatched structure weights define different estimands. For example, two fits at scale a with constant errors −1 and +1, and two zero-error fits at b, yield zero MAE after the pooled shift and MAE 1 after fit-by-fit shifts. If the target weights change, the expression for d gains \(E_bY-E_aY\). Aggregate plot values cannot recover that term.

The analysis assumes S19 is the mean of the constituent per-fit MAEs on common H cases, S20 is a pooled histogram of those same signed errors, and the plotted quantity is density conditional on [−1,4]. Equal sample sizes make the average per-fit MAE equal to the pooled absolute moment. Averaging separately normalized histograms with different retained fractions would break the implied pooled counts. The counts of 8, 2 and 1 in the reconstruction describe sampling seeds. They cannot prove which completed fits contributed to a paper plot. S19 bar semantics are unspecified. The numerical tolerance below covers coordinate readout only.

## Compatibility tests and an exact certificate

For a candidate in-window denominator \(D\) and the supplied denominator \(M\), let \(c_i\) denote a supplied flat-bin count. If the same normalized height rounds within 1/20000 counts for both denominators, then

\[
20000\,\min\{r_i,M-r_i\}\le M+D,\qquad r_i=c_i D\bmod M.
\]

This follows by multiplying the two rounding inequalities by D and M and taking their difference. Intersecting these necessary conditions over the single-bin strokes alone leaves one candidate per scale for \(1\le D\le N\). The known maximum rounding errors fall below 1/20000. This check removes dependence on multi-bin endpoints for the denominator test. Its premises still require equal weighting and a shared denominator.

| Scale | Pooled N | Unique M | Outside | Minimum possible MAE with endpoints | Minimum with all outside errors positive | Negative-tail witness value | Witness bias |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1% | 110904 | 109091 | 1813 | 0.263302 | 0.312344 | −2.511058 | 0.009410 |
| 33% | 27726 | 27585 | 141 | 0.799645 | 0.814901 | −5.266339 | 0.722136 |
| 100% | 13863 | 13435 | 428 | 1.531122 | 1.623743 | −4.485134 | 1.332851 |

Minima here mean infima with bin and tail boundaries closed. Place unresolved counts in the first unreported bin, and place each in-window error 0.005 inside its bin from the end nearest zero. Assign the outside observations a common negative value chosen by exact MAE balance. The last two columns give these constructed witnesses. They obey the aggregate constraints, with a residual of less than \(10^{-12}\) in MAE. They make no claim about the true observations, within-run structure, or detailed path simplification. At 1%, replacing a positive tail observation of minimum magnitude 4 by a negative one of minimum magnitude 1 can lower the absolute sum by at most 3 relative to the positive-tail minimum. Thus at least \(\lceil (0.31234400923321065-0.29292284)110904/3\rceil=718\) of the 1,813 outside observations must be negative under the endpoint interpretation. Normalizing the visible distribution as the entire law would lose this constraint.

For the full-size result, let \(I_i=[(i-20)/20,(i-19)/20]\) be a trusted bin, \(T=(-\infty,-1]\cup[4,\infty)\), and \(t=428\). Every common shift c satisfies

\[
N L(c)\ge \sum_i c_i\,\mathrm{dist}(c,I_i)+t\,\mathrm{dist}(c,T).
\]

On each adjacent 0.05 interval, every bin distance is affine and the tail distance is the minimum of two affine functions. Their sum is concave there, so a minimum is attained at an endpoint. Outside the window, projection onto the nearest window boundary weakly improves this objective. The 101 integers \(-20\le k\le80\) therefore suffice. At \(c=k/20\), the integer score is

\[
\sum_i c_i\max(i-20-k,k-i+19,0)+t\min(k+20,80-k).
\]

Dividing the smallest score by \(20N=277260\) gives the opening bound at k = 27. Keeping the union of unresolved-bin supports adds the distance to that union times its mass. The same concavity argument then gives 236199/277260 = 0.85190434971 at k = 29. Trusting all endpoint counts gives 246989/277260 = 0.89082089014 at k = 27. As a stress test with the trusted counts held fixed and all remaining mass unrestricted, the first strict comparison to 0.82631669 occurs at 297 guaranteed outside cases for the single-bin mask and 48 for all endpoints. These thresholds vary the tail guarantee while discarding other count constraints.

## Joint numerical envelopes

The [independent program](../scripts/independent_bounds.py) partitions the residual law into groups of mass \(w_j\) on support sets \(S_j\). All heights are converted to probabilities before optimizing. It permits arbitrary within-bin positions and unbounded positive and negative tails. The following rows use five different amounts of information.

- **E** uses endpoint counts, allocates all unassigned in-window mass to the union of unreported bins, and places the outside count on T.
- **S** uses only single-bin counts with the same rules for unresolved mass and T.
- **F** uses single-bin counts divided by pooled N as guaranteed mass. The balance may lie anywhere on the real line.
- **P** uses endpoint counts divided by pooled N, with the balance unrestricted.
- **R** uses only \(0.90\max(c_i/M-10^{-8},0)\) per single bin, with the balance unrestricted. This sensitivity assumption requires at least 90% retention per scale.

For signed means, the program optimizes \(\pm EX\) subject to \(E|X|\in A=[A_b-10^{-6},A_b+10^{-6}]\) and the support masses. For any multiplier \(u\ge1\), an upper bound is \(h_A(u)+\sum_j w_j\sup_{x\in S_j}(\pm x-u|x|)\), where \(h_I(z)=\max_{s\in I}zs\). The observed means also obey the elementary inequalities \(2E X_+-A_b=\mu_b=A_b-2E X_-\).

For the adjusted loss, let B enclose the anchor mean. Split the admissible shifts into intervals \(J=[l,r]\), midpoint m. Let C be the mass wholly left of J minus the mass wholly right, and W the mass of all remaining groups. On the first two groups the change from \(|x-m|\) to \(|x-d|\) is exactly linear in d. On the remaining groups its absolute size is at most \((r-l)/2\). For \(s=\pm1\), \(d\in J\), and \(EX_b-d\in B\), this gives

\[
 sL\le h_A(u)+h_B(v)+h_J(sC+v)-sCm+W(r-l)/2
 +\sum_jw_j\sup_{x\in S_j}\bigl(s|x-m|-u|x|-vx\bigr),\qquad u\ge s+|v|.
\]

The last condition bounds both unbounded rays. Each supremum needs just the finite support endpoints and zero and m when included. A linear program on those vertices and two tail recession directions chooses the multipliers. The program then recomputes the displayed upper bound, explicitly enforcing the ray condition. All leaf intervals stay in the heap. A premature search stop can widen the reported outer bound. The mass relaxation allows noninteger allocation and limiting tail moments. The numerical optimizer uses floating point with a \(10^{-9}\) outward guard. The tabulated intervals are numerical outer estimates, with no claim of exact finite-count sharpness. The integer comparison above is independent of this solver. For a universal lower bound on a constant-shift MAE, the search covers \([-2\sup A,2\sup A]\). A median minimizes absolute deviation and has magnitude at most twice the absolute moment.

| Model | Bias at 1% | Bias at 33% | Bias at 100% | Lower bounds for any constant, in scale order |
|---|---|---|---|---|
| E | [0.00349, 0.08249] | [0.71303, 0.77656] | [1.32364, 1.61028] | 0.27931 / 0.49793 / 0.89784 |
| S | [0.00293, 0.08268] | [0.60951, 0.77656] | [1.21881, 1.61475] | 0.27929 / 0.48234 / 0.85364 |
| F | [−0.00182, 0.09544] | [0.48731, 0.77656] | [1.21881, 1.61475] | 0.27760 / 0.43714 / 0.80368 |
| P | [0.00281, 0.09544] | [0.68126, 0.77656] | [1.32364, 1.61028] | 0.27760 / 0.47970 / 0.89493 |
| R | [−0.02658, 0.11223] | [0.36199, 0.78131] | [1.01464, 1.61680] | 0.26779 / 0.39658 / 0.73989 |

Here \(a\to b\) means subtracting the difference in mean predictions from model b so its target mean equals that of a. Under E the forward shift intervals are [0.63055, 0.77306], [1.24115, 1.60679] and [0.54708, 0.89724], respectively. Reverse shifts have opposite signs. Same-scale checks give d = 0 and the input MAE within the plotting tolerance. The following six columns give post-intervention MAE with outward decimal rounding.

| Model | 1→33 | 1→100 | 33→100 | 33→1 | 100→1 | 100→33 |
|---|---|---|---|---|---|---|
| E | [0.49793, 0.55140] | [0.90052, 1.04095] | [0.99860, 1.24150] | [0.72816, 0.84615] | [1.32362, 1.66952] | [1.32756, 1.66476] |
| S | [0.48234, 0.59610] | [0.85520, 1.14395] | [0.94006, 1.35228] | [0.63512, 0.84668] | [1.21879, 1.67455] | [1.22576, 1.77162] |
| F | [0.43880, 0.72232] | [0.80511, 1.15733] | [0.87030, 1.35229] | [0.51968, 0.87655] | [1.21879, 1.71200] | [1.22085, 1.90399] |
| P | [0.47970, 0.58508] | [0.89493, 1.05083] | [0.98593, 1.24151] | [0.69073, 0.87207] | [1.32362, 1.70290] | [1.32658, 1.70560] |
| R | [0.39659, 0.81697] | [0.74690, 1.31380] | [0.80874, 1.50962] | [0.40840, 0.92182] | [1.01462, 1.75561] | [1.02066, 2.03611] |

Every forward interval is below its respective unadjusted b MAE, including the least favorable R comparison of 1→33. All three reversals increase loss. The R bounds alone do not settle whether the 100% model can match the raw 33% MAE after a shift. The sign of the 1% bias also depends on assumptions about the undisplayed observations.

## Falsification and implementation review

**Retention counterexample.** Drop the equal-count inference and any lower bound on retained weight. Keep the 33% witness above. At full scale, assign 60% weight to the 100% histogram with its exact normalized counts, placing each bin's observations 0.005 from its edge nearest zero. Put the remaining 40% at −1.77935258525. This law reproduces the displayed conditional histogram and the full raw MAE 1.64356649. Its signed bias is 0.19917575042. Mean alignment to the 33% witness uses d = −0.52296055410 and **increases** MAE to 1.72969415375. This constructed counterexample concerns unknown pooling weights. It violates the equal-count denominator condition for 13,863 full-run cases. Any two such marginals admit a common weighted coupling. The example explains the dependence on identification of retained mass.

The first independent implementation and three runs preceded reading [drift_bounds.py](../scripts/drift_bounds.py). The reviewed file had SHA-256 `0e4cfa62b273f005ed4e79b2d46ebaa530f5f7dac0cefc8b4db9c1b8f7de1c6a`. Its gain integrand \(|x|-|x-c|\) is monotone in x for each fixed c, with direction determined by the sign of c. Endpoint substitution is sound, unseen mass contributes at most \(|c|\) per unit, and optimizing the resulting envelopes over c requires the shift endpoints, zero and bin endpoints only. The separate bias and gain bounds may admit mutually incompatible choices. They still enclose every compatible joint case. For F, P and R, all 27 secondary LP candidate pairs fall within the corresponding rational intervals. Some outer estimates extend about 0.00002 farther because of the interval tolerance. The reverse-direction lower bounds in particular can improve by using Jensen's \(L\ge |\mu_a|\) or the joint optimizer. None of the checks falsified the rational envelopes under their stated assumptions.

Specific qualifications for this version of the main program follow.

- Its positive-plus-negative moment check uses just guaranteed bins. That check by itself does not imply that the missing masses and out-of-window observations can meet the reported MAE. The explicit witnesses above close this gap for these central values.
- The negative-fraction lower bound requires the conventional half-open bin ending at zero. The absolute-moment and loss bounds remain valid with closed-bin relaxations. The 90% mode still runs denominator and seed assertions used by the other modes, even though its bound algebra needs just the normalized bin probabilities and a retained-weight floor.
- Pooling a fitted subset of seeds, dropping different test cases, weighting structures by atom count, or changing the metric from mean per-fit losses to the error of an averaged model can break the cross-figure identification. The published bars alone cannot establish or refute the required pooling. These results concern an output-offset counterfactual. They do not identify a network training mechanism.

## Replay and chronology

Run from the PC-6824 directory. Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1 with HiGHS in single-thread mode. No GPU or stochastic operations. All artifact paths below are local. The public summaries have SHA-256 `9f4777bd30b0a5986152b6fa13bb01ad91691ec49ea7c1a659f427fe47d3bf84` and `7144f92be9af0aaa46933418b79f6db17a746ee87f54440abcadbeb66e5974ca` in the order paper, splits. The final independent script has SHA-256 `376e799c1df8d9e4b026900c090fb20483b63f9f6a22cd9986609edb2db6e4aa`.

```sh
mkdir -p local/raster_check
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/local/raster_check" XDG_CACHE_HOME="$PWD/local/raster_check"
PYTHON_AUDIT=python3
"$PYTHON_AUDIT" scripts/independent_bounds.py --certificates-only
"$PYTHON_AUDIT" scripts/independent_bounds.py --mask endpoints > local/raster_check/bounds-E.json
"$PYTHON_AUDIT" scripts/independent_bounds.py --mask single > local/raster_check/bounds-S.json
"$PYTHON_AUDIT" scripts/independent_bounds.py --mask floor > local/raster_check/bounds-F.json
"$PYTHON_AUDIT" scripts/independent_bounds.py --mask endpoint-floor > local/raster_check/bounds-P.json
"$PYTHON_AUDIT" scripts/independent_bounds.py --mask floor --retained 0.90 > local/raster_check/bounds-R.json
"$PYTHON_AUDIT" scripts/drift_bounds.py results/paper.json results/splits.json > local/raster_check/main-drift.json
```

- 17:19–17:25 UTC. Read the four inputs, evaluated separate positive/negative moments, wrote the independent solver, and ran E, F and S before inspecting the main script. Initial solver hash `e4a5c118ba737e5dab65f9854d058cf43095663fbeba50196f605170b952729d`. First numerical products remain under `local/raster_check` as `endpoints.json`, `floor.json` and `single.json`.
- 17:25–17:29 UTC. Reviewed and ran the rational script. Added P and the 90% R test with the same per-bin discount. Stress-tested negative and positive tail placements and retained fractions. The all-positive 1% tail failed the moment budget. A 60% retained full histogram supplied the constructed failure of universal improvement without a retention condition. A multiplier scan for the single-bin case with retention in [0.9,1] yielded only a 0.82310 lower bound with a common multiplier near 0.689, insufficient to separate 0.82632. The integer distance proof uses the observed-count premise instead.
- 17:29–17:34 UTC. Added the exact integer comparison, the counterexample and the single-bin denominator check. Replayed E, S, F, P and R in new files and verified equality of all numerical envelopes, distance scores and counterexample fields with the prior five runs. All search gaps were below 0.000020. The 800-leaf stopping safeguard was never reached. No label-level inputs were accessed.
- 17:35–17:36 UTC. Matched every displayed bias and adjusted-loss row against the replay files with outward decimal rounding. Verified all four source and program digests recorded above and rechecked the 27 candidate comparisons.
