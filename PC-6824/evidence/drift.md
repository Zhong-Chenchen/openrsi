# A prediction-only control and distribution-free bounds for the published scale reversal

**Conditional partial result.** In Li et al.'s reported endpoint comparison, a single unlabelled mean-prediction constraint can remove a material part of the increase in H MAE. Even the optimal common shift cannot recover the smaller model's H error. This conclusion concerns how outputs changed. Identifying the internal learning mechanism requires additional interventions.

All errors below use eV/atom. We analyze the public S19 and S20 plots of the historical experiment. We have neither its predictions nor its model checkpoints. The bounds are a retrospective counterfactual evaluation. They do not assert that a new training run will follow these curves. [Source figures](https://arxiv.org/src/2406.06489) · [Baseline recovery](baseline.md) · [Analysis decisions](design.md)

## Intervention

Let $T$ be the common list of H-containing crystals. Let $f_{nj}$ be the predictor trained at source size $n$ in run $j$, with $J_n$ runs. Draw a crystal uniformly and a run uniformly. Write $e_n=f_{nj}(X)-Y$, $A_n=E|e_n|$ and $B_n=E e_n$. For any two sizes $a,b$ compute

$$
 d_{ab}=\frac1{|T|}\sum_{x\in T}\left(\frac1{J_b}\sum_j f_{bj}(x)-\frac1{J_a}\sum_j f_{aj}(x)\right),\qquad
 g_{bj}(x)=f_{bj}(x)-d_{ab}\,\mathbf 1\{H\in x\}.
$$

This is a change to the final readout. Append an H-presence feature and constrain the target-population mean to that at the anchor scale. This determines its coefficient uniquely. The shift is shared by the runs at scale b, and scoring averages their individual absolute errors. It does not score the ensemble-mean prediction. All H-free outputs and all differences between H predictions within a run are invariant. A deployment uses model predictions on unlabelled target inputs. It is transductive on this fixed set. The comparison across populations requires a fresh argument. No DFT energy enters this calculation. [Prediction-only implementation](../scripts/mean_anchor.py)

Since $Y$ is the same for both predictors on each crystal, $d_{ab}=B_b-B_a$ and the resulting bias is $B_a$. This identity allows a check using only historical residual summaries. The numerical shift intervals below are **evaluation bounds**. No value in them is substituted into a new model as a fitted hyperparameter. We consider all nine ordered pairs among the three available distributions, including reversals and identity controls.

## Assumptions for applying the calculation to the paper

1. The S19 H points are arithmetic MAEs over the same experiments summarized by S20, with equal weights over runs and the common H test cohort. Allow ±0.000001 for the S19 digitization. This represents graphics precision, with no claim about seed uncertainty.
2. The S20 step curves are ordinary density histograms over the displayed range $[-1,4]$ with width 0.05. Each trusted horizontal single-bin segment supplies its bin mass after accounting for the displayed range's normalization. A segment simplified across multiple bins is omitted from the primary calculation. Unplaced probability, including out-of-range mass, can take **any value on the whole real line** in the main inequalities.
3. For the primary application, assume 13,863 H cases in each of 8, 2, 1 runs at 1%, 33%, 100% respectively, with residuals pooled before plotting. These counts come from the recovered population and the public sampling code. Under this assumption only one integer denominator for the displayed range at each scale survives the count quantization check. The lower mass per trusted bin is its integer count divided by the total number of run–crystal observations. Full error arrays or an original plotting script could test these assumptions. **We did not recover those files.**

A sensitivity calculation uses only at least 90% retention in the displayed window at each scale. It uses the normalized graphical heights less $10^{-8}$ of probability per observed bin, times 0.9, irrespective of the number of runs. In this calculation the count-rationalized values encode the plotted heights, with maximum rounding discrepancy below $2\times10^{-10}$ mass per bin. We also show the separate effect of trusting the two end bins of simplified spans. The inequalities themselves apply whenever the input lower masses and MAE intervals hold.

## Elementary bounds

At one scale suppress its subscript. For disjoint observed bins with closures $[l_k,u_k]$ let $p_k$ be lower bounds on the mass guaranteed in each bin, $w=1-\sum_k p_k$. Endpoints are treated conservatively in every inequality. Select submass $p_k$ within each bin and put any surplus in the arbitrary remainder. Write $A\in[A^-,A^+]$. Since $B=2E(e)_+-A=A-2E(-e)_+$,

$$
 B^- =2\sum_k p_k(l_k)_+-A^+\ \le B \le\ A^+-2\sum_k p_k(-u_k)_+ =B^+.
$$

For a proposed translation $c$, put $h_c(e)=|e|-|e-c|$. It belongs to $[-|c|,|c|]$ by the reverse triangle inequality. It is nondecreasing in $e$ for $c\ge0$ and nonincreasing for $c\le0$. Therefore the gain $G(c)=A-E|e-c|$ satisfies

$$
 L(c)=\sum_k p_k\min\{h_c(l_k),h_c(u_k)\}-w|c|\le G(c)
 \le \sum_k p_k\max\{h_c(l_k),h_c(u_k)\}+w|c|=U(c).
$$

Take $I=[B_b^--B_a^+,B_b^+-B_a^-]$ or $\{0\}$ for identical models. The b-scale gain is in $[\min_I L,\max_I U]$ and the new error in $[\max(0,A_b^- -\max_I U), A_b^+ -\min_I L]$. Each envelope is affine between consecutive bin endpoints and zero because the ordering of the two terms can change only at zero. Enumerating all such knots in $I$ and the endpoints of $I$ suffices. The code uses exact rational arithmetic from the input decimal numbers, rounds lower bounds down and upper bounds up, and takes no distributional model for the tails. The printed intervals are outer bounds. They need not be sharp or jointly attainable at their endpoints. [Executable calculations](../scripts/drift_bounds.py)

A universal floor for **every** additive offset, even one chosen with labels, follows by using $I=[-2A_b^+,2A_b^+]$ for $\max U$. Outside this interval $E|e-c|\ge |c|-A_b\ge A_b$. Let this floor be $F_b$. For any coupling with the common crystal identity,

$$
 E|f_b(X)-f_a(X)-c|=E|e_b-e_a-c|\ge F_b-A_a^+.
$$

This separates a necessary crystal-dependent or fit-dependent change from a common offset. The inequality does not require estimating the pairing of seeds. It cannot assign a latent change to individual atoms.

## Results with single-bin segments only

| Source | MAE from S19 | Guaranteed mass | Signed bias interval | MAE floor over all shifts |
|---:|---:|---:|---:|---:|
| 8,036 | 0.292922 | ≥0.981389 | [−0.001818, 0.095435] | 0.277613 |
| 265,210 | 0.826316 | ≥0.842169 | [0.487316, 0.776555] | 0.434166 |
| 803,669 | 1.643566 | ≥0.904926 | [1.218814, 1.614743] | 0.803703 |

| Anchor → model | Subtracted shift | MAE after intervention | MAE gain |
|---|---:|---:|---:|
| 1% → 33% | [0.391882, 0.778372] | [0.438816, 0.722316] | [0.104001, 0.387499] |
| 1% → 100% | [1.123380, 1.616560] | [0.805124, 1.157322] | [0.486245, 0.838441] |
| 33% → 100% | [0.442259, 1.127426] | [0.870305, 1.352267] | [0.291301, 0.773260] |
| 33% → 1% | [−0.778372, −0.391882] | [0.484909, 0.876545] | [−0.583622, −0.191988] |
| 100% → 1% | [−1.616560, −1.123380] | [1.137754, 1.711994] | [−1.419071, −0.844833] |
| 100% → 33% | [−1.127426, −0.442259] | [1.080290, 1.903981] | [−1.077664, −0.253975] |

All self-controls have zero gain. For 1% → 100%, at least 36.0% and at most 62.1% of the MAE rise is removed by this intervention, under these assumptions. All three forward interventions improve H MAE. All three reversals worsen it. At a common 1% anchor the minimum possible corrected full-size MAE exceeds the maximum corrected 33% MAE. A residual inverse slope survives. Even permitting an arbitrary common offset leaves at least 0.510781 eV/atom of mean absolute prediction change after the best translation between 1% and full. The lower bound uses the unrounded floor in the code.

### How widespread is the drift?

For any threshold $t$ and any $x$, the events $e_a\le x$ and $e_b\ge x+t$ intersect with probability at least the sum of their probabilities minus one. That intersection implies $f_b-f_a\ge t$ at the same crystal. We maximize the following certified lower bound on the fraction of such comparisons over the 0.05 grid,

$$
 \max\left(0,\max_x\left[\sum_{u_{ak}\le x}p_{ak}+\sum_{l_{bk}\ge x+t}p_{bk}-1\right]\right).
$$

For 1% → full at least **61.2205%** move up by at least 0.25, **36.1519%** by at least 1, and **11.8679%** by at least 2 eV/atom. The observation unit is a crystal and a draw of the fitted models with the given marginal frequencies. The constraints hold for any coupling respecting those frequencies and the common crystal population. These bounds rule out an explanation entirely driven by very few high-error observations. [All thresholds and pairs](../results/paired_drift.json) · [Code](../scripts/paired_drift.py)

### Sensitivity to missing mass

The 90% retention calculation yields lower gain bounds of 0.009354, 0.329776 and 0.133967 eV/atom for 1% → 33%, 1% → full, and 33% → full. The full-size universal floor is 0.737877. Trusting endpoints of simplified spans and the primary count model instead gives gain lower bounds 0.241236, 0.592739 and 0.402084 and floor 0.894950. The assumed retention and pooling matter. A density normalized to a finite range alone cannot identify its missing mass. [All enclosures](../results/drift_bounds.json)

### What this test identifies

The squared-error projection of the change in predictions onto a single constant on the H population is $d_{ab}$, since $E[(D-c)^2]=\operatorname{Var}(D)+(ED-c)^2$ for $D=f_b-f_a$. Our intervention removes that component. Its benefit under **absolute** loss is a separate empirical consequence of the reported marginals. In general, correcting a mean need not improve MAE. Any error spread inside the H group survives the readout change. This is a controlled decomposition of a historical change in output, with the source-size, update-count and internal-representation mechanisms left to separate experiments.

### Sharper obstruction to any H intercept

For the last model the recovered window contains 13,435 of 13,863 observations. Keep the 12,545 confident single-bin counts, require 428 observations outside the window, and give the remaining 890 zero loss. Minimizing the sum of distances to the respective sets over every possible constant shift gives the lower bound $235272/277260 > 0.84856$. This already exceeds the raw 33% error even at its upper coordinate tolerance of 0.82631669. Thus a size-dependent H intercept by itself cannot explain the entire last rise. This comparison uses the inferred denominators. A separate stress test where only 60% weight is guaranteed in-window constructs an increase in MAE after mean alignment. [Independent proof, dual envelopes and counterexample](drift-review.md) · [Single-bin results with tail support](../results/bounds-S.json)
