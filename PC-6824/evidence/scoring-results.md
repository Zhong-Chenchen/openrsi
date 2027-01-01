# A prediction-locked test on the 13,863 H-containing OQMD structures

**Increasing sample count and increasing training duration give different outcomes at small scales.** On all H structures the mean signed error rose monotonically between 80 and 8,036 source structures while absolute error fell. With 80 training structures held fixed, increasing the update budget tenfold improved H-free error and worsened H error on the two locked probes. A prediction-only correction improved H MAE for all three preplanned forward comparisons. The historical experiment begins its large reversal near the upper endpoint of these new fits.

## What was locked

The [source-only training design](design.md), [interventions](feature-plan.md), [fraction rule](fraction-plan.md) and [scoring plan](scoring-plan.md) specify the contrasts. The plotting study and historical H aggregates were known. The working cache holds NaN for all 13,863 H energies. Before reading the individual H energy fields we saved the IDs, forecasts, variant outputs, checkpoint hashes, score code and independent check in local Git revision **fa2341e99abffaf42e2c86dcd558a97f944f6a0a**, at 2026-12-31 15:58:59 UTC. This is a local chronology. The [manifest](../results/frozen/manifest.json) binds the three prediction tables, plans, original CSV hash and scoring algorithm. The original training cache was rechecked for masking after scoring.

The [public adaptation](protocol.md) supplies 803,669 H-free source and 200,918 held-out H-free rows. Sample order is shared across sizes (draw 0) and models start from the same initialization (seed 123) except for the stated seed check. One final checkpoint per fit is used. The graph and optimizer settings are reconstructed. The sources omit the historical checkpoints, the actual list of training IDs and part of the configuration. [Architecture and forward checks](graph-check.md) · [Training code](../scripts/train.py) · [Exact split calculation](../scripts/splits.py)

All losses below use eV/atom. A fixed H population $T$ is weighted equally by crystal. Bias is the average of forecast minus reference. MAE averages its absolute value. Each row of [all.csv](../results/frozen/all.csv) gives entry_id, number of H atoms, number of sites from the explicit coordinates and the three final predictions. The [probe](../results/frozen/probe.csv) contains the same 256 target IDs for all five fits and 32 intervention columns. The [H-free control](../results/frozen/id.csv) stores 256 IDs, source labels and five predictions. The [target extract](../results/h-labels.csv) contains only entry_id and e_form in the frozen full-frame order. Data credit belongs to OQMD, Li et al., and Xiao & Tadano. The two energy extracts retain the adaptation's CC BY 4.0 terms. They are selected columns and rows from the [pinned adaptation](https://hf-mirror.com/datasets/nims-spin-theory/Axy_extrapolation/resolve/4e054a0f54e27094f0352494e2ef6fd301c1f7e9/databases/OQMD.csv). [Data card](https://hf-mirror.com/datasets/nims-spin-theory/Axy_extrapolation/resolve/4e054a0f54e27094f0352494e2ef6fd301c1f7e9/README.md)

## Complete H evaluation

| Source records | Updates | Mean forecast | Bias | H MAE |
|---:|---:|---:|---:|---:|
| 80 | 125 | −0.695900 | 0.002396 | 0.464967 |
| 803 | 1,250 | −0.639377 | 0.058919 | 0.338207 |
| 8,036 | 12,550 | −0.608554 | 0.089742 | 0.314972 |

For each smaller anchor $a$ and larger model $b$, compute $d=\operatorname{mean}_{T}(f_b-f_a)$ and $Z_i=\#H_i/\#\mathrm{sites}_i$. The candidates subtract $d$ or $d Z_i/\bar Z$ from the later predictions on H structures. Each restores the earlier bias because the mean correction is $d$ and the target reference mean is common. H-free forecasts are preserved exactly. This is a transductive operation requiring unlabelled H inputs. The only statistic using reference energy is the final evaluation. [Derivation](drift.md) · [Composition variant](fraction.md)

| Earlier → later | d | Constant MAE | Constant minus raw, 95% interval | Fraction MAE | Fraction minus raw, 95% interval |
|---|---:|---:|---:|---:|---:|
| 80 → 803 | 0.056523 | 0.324625 | −0.013581 [−0.014423, −0.012657] | 0.320128 | −0.018078 [−0.019010, −0.017142] |
| 80 → 8,036 | 0.087346 | 0.292543 | −0.022429 [−0.023671, −0.021105] | 0.294987 | −0.019985 [−0.021324, −0.018460] |
| 803 → 8,036 | 0.030823 | 0.304825 | −0.010147 [−0.010601, −0.009658] | 0.305764 | −0.009208 [−0.009702, −0.008644] |

The common-shift improvement from the 80 anchor at 8,036 is about 7.12% of raw MAE. The fraction rule improves most at the shorter 80 → 803 comparison. The fitted shifts depend only on predictions. The table reports all planned combinations. The full-frame results show why positive bias drift alone cannot diagnose rising MAE. At the last step bias increases by 0.030823 while uncorrected MAE falls by 0.023235. [All outcomes and intervals](../results/scores.json)

## Training-duration and seed controls

| Training size, epochs, seed | H probe bias | H probe MAE | H-free probe MAE |
|---|---:|---:|---:|
| 80, 25, 123 | −0.043652 | 0.515887 | 0.373234 |
| 80, 250, 123 | −0.010606 | 0.527770 | 0.363562 |
| 803, 25, 123 | 0.027817 | 0.335042 | 0.231016 |
| 803, 25, 42 | −0.026101 | 0.379292 | 0.223233 |
| 8,036, 25, 123 | 0.078428 | 0.295361 | 0.102893 |

At 80 structures, going from 125 to 1,250 updates worsens H loss by **0.011883** [0.003024, 0.020874] while improving H-free loss by **0.009673** [0.001794, 0.017704]. The OneCycle horizon also changes. With update count and learning-rate schedule matched at 1,250, switching from 80 repeated rows to the 803-row source fit lowers probe H loss by **0.192728** [0.149651, 0.235324] and H-free loss by **0.132546** [0.094966, 0.171792]. This comparison changes both the chemistry sampled and examples per epoch. At 803 the alternative initialization and shuffle increase H MAE by 0.044249 and reverse the sign of probe bias. The probe is a subset of the full frame, and its scores differ appreciably from the full averages. [80-long history](../results/ref-80-long.json) · [803 history](../results/ref-803.json) · [803 seed control](../results/ref-803-seed42.json) · [8,036 history](../results/ref-8036.json)

## Where does the drift enter?

The computational intervention replaces the H response inside the atom embedding, holding all H-free responses fixed. Write $v_{ij}$ for a row-level prediction or absolute error with H embedding from model $i$ and the other network components from $j$. Use retraced values for both diagonals. Averaging the two orders of replacement gives

$$
D_H=\tfrac12(v_{ba}-v_{aa}+v_{bb}-v_{ab}),\qquad
D_R=\tfrac12(v_{ab}-v_{aa}+v_{bb}-v_{ba}).
$$

Then $D_H+D_R=v_{bb}-v_{aa}$ row by row even when the readout is nonlinear. The interaction $v_{bb}-v_{ba}-v_{ab}+v_{aa}$ is also recorded. The following means use the common H probe.

| Pair and intervention | Prediction change via H | Via rest | MAE change via H, 95% interval | Via rest |
|---|---:|---:|---:|---:|
| 80 → 803, pre-normalization | 0.050741 | 0.020728 | 0.018724 [0.012439, 0.024997] | −0.199568 |
| 80 → 803, post-activation | 0.051545 | 0.019924 | 0.019314 [0.012900, 0.025703] | −0.200159 |
| 803 → 8,036, pre-normalization | 0.034697 | 0.015914 | 0.002717 [−0.011460, 0.016402] | −0.042398 |
| 803 → 8,036, post-activation | 0.023599 | 0.027012 | 0.001161 [−0.012275, 0.014162] | −0.040843 |

The early H embedding shift incurs a loss that is more than offset by improvements elsewhere. At the second step, both H-factor MAE intervals contain zero. The two H-active feature columns absent throughout training kept their original float32 weights. Their freeze exactly matches the retrace. Freezing the entire H preactivation at initialization changes MAE by −0.009478, −0.021665 and +0.000347, respectively. Freezing only the shared source-null direction gives +0.002870, +0.004748 and −0.001112. No single freeze has a uniformly beneficial point estimate. The effects depend on the matched hidden coordinate basis. This is an intervention on model outputs, with no DFT site-energy attribution. [Early swap](embedding-swap.md) · [Late swap](../results/swap-803-8036.json) · [8,036 pathway check](../results/pathways-8036.json)

## What is established

All intervals are percentile intervals from 1,999 paired row resamples, seed 682431, with the models and unlabelled corrections fixed. The two probes use their own row lists. Related structures, seed uncertainty, shared training data and retrospective choices limit population inference. These are conditional resampling summaries. [Score code](../scripts/score_frozen.py) · [Independent implementation](../scripts/verify_scores.py) · [Complete output](../check_output.txt)

The paper's reported H error at 8,036 is 0.292922. Our corresponding raw error is 0.314972 for one reconstructed fit. The numerically similar corrected 0.292543 uses an additional intervention. The reported rise out to 803,669 comes from the historical figures. Under their explicit histogram assumptions, a common offset can mitigate only part of that rise and a purely additive drift fails the bound. The new controlled fits test the small-size behavior and separate a source-size contrast from an optimization-duration contrast. The origin of the large-scale reversal remains open. [Historical bounds and counterexample](drift-review.md) · [Comparison with prior research](prior-audit.md)
