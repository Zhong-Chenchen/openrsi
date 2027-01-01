# Reversing an adverse leave-hydrogen-out learning curve without target energies

**Increasing the number of H-free training crystals from 8,036 to 80,366 raised the error on H-containing crystals in both reconstructions. Subtracting the mean prediction drift on 256 unlabelled probes brought both larger fits below the smaller fits.** On 11,879 crystals from chemical systems absent from calibration, the corrected predictors beat the small models by 0.02321 and 0.02844 eV/atom. This conclusion survives every joint deletion of up to 16 calibrators and 39 validation systems, even when the deletions use the answers. [Exact deletion test](stress-summary.csv) · [Offline checks and data](DATA.md) · [Chronology](log.md)

This follow-up to [PC-6824](https://openrsi.foundation/openrsi-physics/commons/p/PC-006824/) and [#17783](https://github.com/OpenRSI-Foundation/physics-commons/issues/17783) uses **unedited** networks for the size comparison. The earlier result demonstrated nonidentifiability by editing two unsupported input columns in small fits. Here the adverse trend arises during ordinary source-only training. We test its origin with matched update counts, reciprocal embedding transplants and an intervention on short-bond information. We also test how often and why an unlabelled correction transfers.

![Unedited and anchored errors, calibration repetitions and exact worst-case deletion](scaling.png)

Top panels use all 13,863 H crystals and 256 H-free controls. Each run starts from a fresh initialization. The corrected and raw series coincide at the first size by construction. Bottom left shows the mean and central 95% of 1,999 pooled five-fold errors relative to the small model, varying the unlabelled draw within each fold. Bottom right uses the original fixed probes. Each staircase gives the minimum number of complete validation systems whose removal can erase a strict advantage over the small model, allowing the indicated number of probe deletions.

## What changed with source size?

The models predict the OQMD formation-energy field in eV/atom. Bias is prediction minus reference. MAE averages absolute errors over crystals. A system is the unordered set of distinct elements present, irrespective of stoichiometry. The H-free split has 803,669 candidate training rows and 200,918 additional rows from which the ID controls were taken. All three sizes use nested suffixes of draw 0. All H targets are excluded from fitting, stopping, model selection and computing the correction. The larger study reuses the test population of the earlier work. Prior scores were known. [Protocol before the new scores](plan.md) · [Source and baseline](../../README.md#recovered-baseline)

| Seed | H-free training rows | H MAE | H bias | Residual SD | ID MAE | Unlabelled shift | Corrected H MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| 42 | 8,036 | 0.288207 | +0.041369 | 0.386897 | 0.100120 | 0 | 0.288207 |
| 42 | 24,110 | 0.345355 | +0.192406 | 0.376409 | 0.065242 | 0.145874 | 0.276349 |
| 42 | 80,366 | 0.318061 | +0.165814 | 0.369910 | 0.046733 | 0.128664 | **0.266519** |
| 123 | 8,036 | 0.319327 | +0.101719 | 0.398314 | 0.102165 | 0 | 0.319327 |
| 123 | 24,110 | 0.307253 | +0.140350 | 0.358670 | 0.063909 | 0.036015 | 0.290010 |
| 123 | 80,366 | 0.379933 | +0.263819 | 0.376884 | 0.045220 | 0.168773 | **0.293257** |

From the first to the last size, H MAE rises by 0.029854 [0.021753, 0.038063] and 0.060606 [0.050576, 0.070488]. H bias rises by 0.124445 and 0.162100 while residual SD falls. ID MAE more than halves. The intermediate moves differ in sign. Averaging a short interval of this learning curve could miss the reversal. [Unrounded estimates](duration-estimates.csv) · [All paired contrasts](duration-effects.csv) · [Independent numerical audit](numerical.log)

### A transferable component of the error

For the small and large predictor $a,b$ of a given seed and the calibration set $P$, define

$$
c=|P|^{-1}\sum_{i\in P}(b_i-a_i),\qquad b_i^*=b_i-\mathbf 1_{\{\mathrm H\in i\}}c.
$$

Only predictions on $P$ are needed from the smaller model at calibration time. Every H-free prediction is exactly preserved. For an H validation panel let $R(f)$ be MAE. Adding and subtracting the risk of the corrected predictor gives

$$
R(b)-R(a)=[R(b)-R(b-c)]+[R(b-c)-R(a)].
$$

The first term measures the error removed by cancelling the observed mean drift. The second measures the residual change, including imperfect transfer of the mean. The correction can make accuracy worse when the small predictor supplies a poor reference. Both signs below are empirical tests. We fixed this correction before the new fits, then evaluated the following subset after removing all systems present in the original 256 H probes. The remaining 5,564 systems share individual elements with the probes. They have different full element sets.

| 80,366 fit, disjoint systems | Small MAE | Raw large | Corrected large | Gain over raw large [95%] | Corrected minus small [95%] |
|---|---:|---:|---:|---:|---:|
| 42 | 0.270129 | 0.301969 | 0.246918 | +0.055050 [0.050673, 0.059368] | −0.023211 [−0.029640, −0.017360] |
| 123 | 0.303143 | 0.366589 | 0.274699 | +0.091890 [0.086246, 0.097546] | −0.028444 [−0.036168, −0.021483] |

Each interval resamples entire systems 1,999 times, seed 682457, with paired forecasts, summing losses and dividing by the total number of sampled crystals. Fits and offsets are fixed. Equal-system weight results are also archived. Dependence between related systems and uncertainty across training draws remain. An additional affine correction regressing drift on H fraction with intercept on the same probes gives disjoint losses 0.249220 and 0.274631. The constant rule is used throughout. [Coefficients](duration-lock.json) · [256-row control](../../evidence/advance-r6-results.md)

## Controls for how the drift arose

### Changing the available sample and the update budget separately

Each of six cells was trained twice using the same two seeds. Batch size is 16. A and C or E have identical update counts and learning-rate schedules. B and D also share a schedule. A, D and F are ordinary 25-epoch fits. The source sampler drops incomplete batches. Replaying the sampler verifies that every available row was visited in each short arm. [Control plan](updates-plan.md) · [Checkpoints and sampler summaries](control/) · [Verification log](duration-export.log)

| Cell | Training pool | Updates | H MAE, 42 | H MAE, 123 |
|---|---:|---:|---:|---:|
| A | 8,036 | 12,550 | 0.288207 | 0.319327 |
| B | 8,036 | 37,650 | 0.272541 | 0.302542 |
| C | 24,110 | 12,550 | 0.383914 | 0.341010 |
| D | 24,110 | 37,650 | 0.345355 | 0.307253 |
| E | 80,366 | 12,550 | 0.337975 | 0.310965 |
| F | 80,366 | 125,550 | 0.318061 | 0.379933 |

For a score denoted by its cell, the A-to-D size contribution is $[(C-A)+(D-B)]/2$ and the duration contribution is $[(B-A)+(D-C)]/2$. Both orderings sum to $D-A$. For MAE these contributions are +0.084260 and −0.027113 for seed 42, +0.013197 and −0.025271 for seed 123. Repeating 8,036 examples and extending training on 24,110 each help on this rectangle. The larger pool at either common update budget hurts for both seeds.

At 80,366 the observed path is $F-A=(E-A)+(F-E)$. For seed 42 the pool change adds 0.049767 and duration removes 0.019914. For 123 the pool change removes 0.008362 and duration adds 0.068968. Thus the same adverse endpoint can arise via opposite training paths. Increasing duration changes the OneCycle schedule along with exposure. Changing the pool changes chemistry, reuse and stochastic gradients. The missing 8,036-by-125,550 arm precludes a full interaction estimate at the largest size.

### Where in the network?

Pair models by initialization. Interchange the H atom embedding after LayerNorm and SiLU while retaining the receiving network's other activations and weights. Let $L_{uv}$ be absolute loss with H embedding from $u$ and remaining network from $v$, $u,v\in\{a,b\}$. Define the embedding contribution as $[(L_{ba}-L_{aa})+(L_{bb}-L_{ab})]/2$. Swapping indices gives the remaining contribution. Their sum is $L_{bb}-L_{aa}$. The interaction is $L_{bb}-L_{ab}-L_{ba}+L_{aa}$. We use the same contrasts for signed output. [Intervention plan](path-plan.md) · [Per-crystal swap outputs](paths/) · [Scores](swaps10-estimates.csv) · [Contrasts](swaps10-effects.csv)

| Seed | Larger size | Raw MAE | Small H embedding in large | Embedding contribution to MAE | Remainder | Interaction |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 24,110 | 0.345355 | 0.266614 | +0.050984 | +0.006164 | +0.055514 |
| 123 | 24,110 | 0.307253 | 0.292593 | +0.015120 | −0.027194 | −0.000920 |
| 42 | 80,366 | 0.318061 | 0.270089 | +0.018791 | +0.011063 | +0.058362 |
| 123 | 80,366 | 0.379933 | 0.380790 | +0.011899 | +0.048707 | −0.025511 |

All four order-averaged embedding contributions to MAE are positive. For 123 at 80,366 the direct transplant **worsens** MAE. The interaction has opposite signs across seeds. For signed bias at 80,366, the embedding terms are +0.001885 and −0.013956, and the remaining network terms are +0.122560 and +0.176056. An account based entirely on drift of the initial H embedding misses most of the positive shift in both fits under this pairing.

The final affine output also splits exactly by summing site readouts, each including its share of the intercept, over H and non-H sites and dividing by the total atom count. The corresponding contributions to signed drift at 80,366 are +0.034499 and +0.089946 for 42, +0.097906 and +0.064195 for 123. Restoring the small model's H-site term on the latter reduces MAE to 0.327482. Both readouts include mixed messages. Their decomposition depends on the trained representation. An independent forward-hook calculation recomputed all four versions on 14,119 rows for each comparison, maximum deviation below $5.37\times10^{-7}$. [Seed 42](hook-42.log) · [Seed 123](hook-123.log)

### Short H bonds give a failed explanation

Using only the first 8,036 source geometries, take the fifth percentile of each structure's shortest directed edge, 1.837061 Å. Clip shorter H-incident distances to that value in the radial channel, holding the graph, angle cosines, chemistry and weights fixed. This affects 8,898 H crystals. For each seed subtract the clipped large-minus-small change from the original large-minus-small change. At 80,366 this removes −0.014788 and −0.032962 of the positive bias drift. The MAE changes removed are +0.002371 and −0.017933. Both clipped bias changes exceed the original ones. The archive includes the 1st and 10th percentiles, non-H-edge controls, exposure subsets, small-model radial restoration and CPU baseline. This is a test of information passed to the model, with no change to the physical reference structures. [Geometry](geometry.json) · [All contrasts](evaluation8/contrasts.csv) · [Panel estimates](evaluation8/estimates.csv)

## Can calibration selection explain the effect?

### Random draws of entirely different systems

Partition the 5,804 H systems into five folds with seed 682471. For each validation fold draw $m$ crystals uniformly with replacement from its complement and estimate the shift from those predictions alone. Use the same draw indices across models and nested budgets. Pool the five fold-specific validation errors, giving each crystal weight one. Repeat 1,999 times. This is a retrospective sensitivity study, with five separate calibrations per repetition. [Plan](calibration-plan.md) · [All sample sizes](calibration/summary.csv) · [Individual folds](calibration/folds.csv)

| Seed | Size | Mean MAE at 256 per fold [2.5%, 97.5%] | Pooled wins vs small | All five win vs small | Upper bound on any fold failing vs small |
|---|---:|---:|---:|---:|---:|
| 42 | 24,110 | 0.274878 [0.272248, 0.277978] | 1,999 | 1,991 | 0.018324 |
| 123 | 24,110 | 0.288985 [0.285407, 0.292623] | 1,999 | 1,999 | $1.11\times10^{-9}$ |
| 42 | 80,366 | 0.267784 [0.265210, 0.270535] | 1,999 | 1,999 | 0.00003162 |
| 123 | 80,366 | 0.295929 [0.291521, 0.300626] | 1,999 | 1,998 | 0.005927 |

At 256 all 1,999 pooled scores also beat the corresponding raw larger predictor in every configuration. A single calibration crystal at 80,366 beats the small predictor in only 386 and 524 pooled repetitions respectively. The reported spread concerns calibration choice for fixed models, validation outcomes and folds.

To bound failure without relying on the observed frequency, write $r_i=b_i-y_i$. On a validation fold the function $\ell(c)=\mathrm{mean}_i|r_i-c|$ is convex. Find an interval $[l,u]$ strictly inside its sublevel set below the baseline MAE. The code brackets the two crossings about the median, moves each endpoint inward by $10^{-9}$ and checks both losses. For $D=b-a$ under the finite empirical distribution of the complement, the unlabelled shift is the mean of $m$ IID samples. Applying Markov's inequality to the exponential gives for arbitrary $s,t\ge0$

$$
\Pr(\text{failure})\le
\left(\mathrm{mean}\ e^{s(l-D)}\right)^m+
\left(\mathrm{mean}\ e^{t(D-u)}\right)^m.
$$

Sum these bounds across the five folds and cap at one. Any nonnegative tilts suffice. We search on $[0,256]$, add $10^{-10}$ in log space and check the moments in extended precision. These are conditional numerical bounds. The empirical law, folds, fits and outcomes are fixed. The validation labels determine audit intervals only. A second implementation computes all 47,976 pooled MAEs directly and agrees within $3.34\times10^{-16}$. [Independent replay](calibration-independent.log)

### Exact joint deletion of probes and test systems

Keep the original disjoint evaluation panel. Allow arbitrary removal of up to $k$ of the 256 probes, recompute the calibration, then delete entire validation systems with full access to the outcomes. Define $h(k)$ as the fewest validation systems that can erase a strict advantage in crystal-weighted MAE. At least one system must remain. [Plan](stress-plan.md) · [Exact frontier](stress.csv) · [Actual adverse deletions](stress-witnesses.json) · [Independent replay](stress-independent.log)

| Larger fit | Comparator | $h(0)$ | $h(16)$ | $h(32)$ | First $k$ with $h(k)=0$ |
|---|---|---:|---:|---:|---:|
| 42, 80,366 | Small | 178 | 62 | 11 | 44 |
| 123, 80,366 | Small | 165 | 40 | 6 | 40 |
| 42, 80,366 | Raw large | 1,951 | 1,694 | 1,482 | 102 |
| 123, 80,366 | Raw large | 2,833 | 2,626 | 2,461 | 118 |

**Proof.** Sort the 256 prediction differences. The smallest and largest possible offsets average the lowest and highest $256-k$ differences respectively. Both endpoints are attainable. Fix any retained validation set and let $q_i$ denote the comparator. The total reduction in absolute error from using the correction is

$$
G(c)=\sum_i\big(|q_i-y_i|-|b_i-y_i-c|\big).
$$

A positive $G$ means the correction wins. The denominator is common and positive. The sum is concave in $c$, so its minimum for those retained rows is at one of the two attainable extremes. Taking the minimum over all allowed validation subsets commutes with that finite two-point minimum. At each extreme, deleting the largest positive group sums first minimizes the retained total for a given deletion budget. The first nonpositive total gives the sharp threshold including ties. The implementation scales every binary input to a common integer unit and multiplies by $256-k$ to eliminate the remaining denominator. An independent calculation sorted the retained groups in reverse order, checked all 4,096 endpoint rows, replayed 32 explicit adverse deletions with rational arithmetic and enumerated 240 small cases. The thresholds concern deletions of these observations with fixed fits. [Code](stress.py) · [Full table including 24,110](stress-summary.csv)

## Scope relative to the original observation

[Li et al.](https://arxiv.org/abs/2406.06489) reported a much larger deterioration over 8,036 to 803,669 examples. The reconstruction here measures a tenfold size increase, through 80,366, with a shared source order and two initialization and batching settings. The smaller residual spread here distinguishes these fits from the broadening visible in the original study. The earlier [conditional historical bounds](../offset_levels/README.md) already limit constant offsets under the reported histogram assumptions. The present mitigation has direct evidence for the reconstructed range. Its effect at the original maximum size and the mechanisms of the unavailable historical weights remain open.

[Zhao and Li](https://arxiv.org/abs/2609.00915) address unseen-element prediction with representation changes and target-label comparisons. [Xiao and Tadano](https://arxiv.org/abs/2611.23837) study transferable supervision and alignment. This experiment links a source-size reversal to distinct optimization paths in fitted OQMD models, measures the biases of layer-specific replacements, and quantifies transfer of a correction computed entirely from unlabelled predictions. [Exact reproduction](DATA.md) · [Follow-up submission](../../issue-followup.md)
