# A controlled change in H representation reverses the direction of the error curve

On the fixed 256-crystal H probe, the unmodified graph network's MAE falls from 0.33504 to 0.29536 eV/atom as H-free training rows grow from 803 to 8,036. After setting H's first-layer response to the mean over the 85 source elements at each checkpoint, MAE rises from 0.48259 to 0.52208 and bias rises from −0.00228 to +0.31536. Held-out H-free MAE falls from 0.23102 to 0.10289 in both cases. Holding the training run fixed, the representation change therefore changes the sign of this size contrast. The unmodified 8,036 fit still has lower error than either adjusted version of the source-mean edit.

## What changes

Let W be the first 256 × 92 linear map, b its bias, h the H input vector and q the vector with ones at zero-based coordinates 19 and 36. Every one of the 85 source vectors x has qᵀx = 0, while qᵀh = 2. At each checkpoint choose v among the 85 source preactivations and their arithmetic mean. Set

    W′ = W + (v − Wh − b) qᵀ / 2.

Then W′x + b = Wx + b and W′h + b = v. Every source-only graph built from that alphabet has the same prediction in exact arithmetic because the remaining computation is deterministic. This holds even for a source composition absent from an individual short prefix. At inference time the script physically edits two columns of the float32 layer. It checks each source-element preactivation exactly and verifies that the discrepancy at H is below 4.1 × 10⁻⁸. All 66,048 H-free comparisons (86 × 3 × 256) reproduce the original prediction bytes. Unmodified H and ID predictions match the earlier archives exactly.

This is an existence result for ambiguity among models with identical source-domain outputs. Varying v changes only a source-invisible direction at each fitted checkpoint. The earlier training experiments also found that the unsupported columns received no direct source-gradient signal. This intervention shows sensitivity to which extension of the learned map is used on H. It does not show that these columns themselves drifted during the historical training.

## All 86 fixed interventions

The models, sample IDs, label-free choices and checks are in the [plan](plan.md) and the [original specification](../../evidence/q-intervention-plan.md). The rows are related interventions on the same three models. Counts describe the specified list. The comparison is per crystal, with no weighting by number of atoms.

| Training-size change | H bias increases | H MAE increases | Both increase as ID MAE decreases | H MAE increases after same-size anchoring | After 80-source anchoring |
|---|---:|---:|---:|---:|---:|
| 80 → 803 | 53 | 24 | 17 | 29 | 22 |
| 803 → 8,036 | 81 | 42 | 39 | 35 | 32 |
| 80 → 8,036 | 79 | 28 | 28 | 30 | 25 |

For 41 of the 86 representations, the mean prediction difference from the unmodified checkpoint takes both signs across sizes. At 8,036 the edited biases range from −1.27439 to +1.13528 and MAEs from 0.29484 to 1.40977. A positive bias change does not force MAE to increase.

To anchor a variant's predictions, subtract their unlabelled mean minus a reference mean. The same-size reference is the unmodified model at that size. The early reference is the edited model with the same variant at 80 training rows. At 8,036 the two rules respectively help 76 and 52 of 86 variants, with median gains of 0.03446 and 0.01595. Their worst losses are 0.02360 and 0.75837. On the source-mean edit the respective corrected MAEs are 0.45414 and 0.46798. The rules use predictions alone on the fixed set. Labels enter evaluation only. [All 258 rows](scores.csv) · [Contrasts and ranges](summary.json) · [Scalar check](check_output.txt)

## Transfer to the 13,607 other H crystals

We fixed one follow-up after the probe scores, using the source mean named in the original plan. The [follow-up protocol](complement_plan.md) covers every H entry. The 256 probe structures determined two offsets using predictions alone. We then applied each offset, without fitting on the remaining structures, to the other 13,607 entries. The earlier study had already scored the unmodified networks across the full frame. This split tests transfer across structures for the new intervention, conditional on the same fitted checkpoints.

| Prediction on the other H structures | Bias at 803 → 8,036 | MAE at 803 → 8,036 |
|---|---:|---:|
| Unmodified | +0.05950 → +0.08995 | 0.33827 → 0.31534 |
| Source-mean edit | +0.00554 → +0.30398 | 0.42809 → 0.49930 |
| Edit anchored to same-size unmodified probe mean | +0.03563 → +0.06704 | 0.43164 → 0.41626 |
| Edit anchored to 80-source edited probe mean | −0.17338 → −0.19258 | 0.43397 → 0.42481 |

The unmodified MAE change is −0.02293 [−0.02762, −0.01836] and the edited change is +0.07121 [+0.06500, +0.07714]. Their paired difference is **+0.09414** [+0.08815, +0.09979] eV/atom. With only a change in the extension of the first layer to H, the same source fits give opposite directions for the held-out error curve. This establishes a sufficient mechanism in the reconstruction. A growing spread or shift in downstream responses can also change H predictions.

At 8,036 the same-size correction subtracts 0.23693275 and saves 0.08304 [0.07944, 0.08646] eV/atom of MAE. The early correction subtracts 0.49655759 and saves 0.07449 [0.06694, 0.08141]. Both slightly worsen the 803 result. Both improve the edited 8,036 model and leave it less accurate than the unmodified fit. For all 13,863 H crystals together the raw edited MAE is 0.47283, 0.42909 and 0.49972 at the three sizes. The same-size and early corrections computed on all 13,863 reduce the last number to 0.42138 and 0.41395 respectively.

Intervals are percentiles of 1,999 matched row resamples, seed 682407, with model parameters, probe offsets and the treatment held fixed. Related structures may have correlated errors. These are descriptive intervals for the specified fits. This comparison covers 803 to 8,036, while the [historical figure analysis](../offset_levels/README.md) concerns 8,036 to 803,669. [All estimates](mean_results.json) · [Independent scalar checks and seven intervals](mean_check.txt)

## Transfer to chemical systems absent from the probe

The 256 probes span 240 distinct sets of elements. For a stricter retrospective check we discarded every crystal containing exactly one of those sets, irrespective of stoichiometry. This leaves **11,879 crystals in 5,564 systems**. The largest system contains 49 structures. All offsets still come from prediction differences on the original 256 probes. This procedure excludes element sets shared with the calibration probe. All source training inputs are H-free. [Specification](system_plan.md)

| Model | MAE at 803 → 8,036 | Change with equal system weights | Systems to erase the crystal-weighted change |
|---|---:|---:|---:|
| Original | 0.31991 → 0.29943 | −0.01468 | 39 |
| Source-mean edit | 0.40249 → 0.48598 | +0.11067 | 607 |
| Edit with original same-size anchor | 0.40742 → 0.39191 | −0.01675 | 33 |
| Edit with edited 80-source anchor | 0.40072 → 0.39165 | −0.00375 | 11 |
| Original with original 80-source anchor | 0.30082 → 0.27105 | −0.02012 | 89 |

The first numerical column weights each crystal once. The next averages within each system and weights each system once. Both show a reversal under the edit. The edited-minus-original difference of MAE changes is +0.103981 by crystal and +0.125349 by system. In particular, a practical correction also works on the **unmodified** 8,036 network. Subtract the original 8,036 minus 80 prediction mean difference on the 256 probes, 0.12208047 eV/atom, from its H predictions. The improvement on the element-set-disjoint panel is 0.028377 eV/atom per crystal and 0.033699 with equal system weights. The signed bias moves from +0.10601 to −0.01607. On the entire 13,607 complement the MAE falls from 0.31534 to 0.28959. All shifts use prediction means. The labels were already available from earlier work, and the checks are retrospective.

To test sensitivity to repeated chemistries, let each crystal contribute its signed error contrast, for example |error before correction| − |error after correction|. Sum within each element set. Multiply by the sign of the overall sum, and keep the calibration offsets fixed. For any fixed number of deleted sets, removing the largest such group totals minimizes the signed sum left. Division by the remaining number of crystals preserves its sign. The first deletion count with nonpositive remainder is therefore sharp. This requires **626 systems** to remove the original model's 8,036 correction benefit, and 659 to remove the edited-minus-original contrast. The uncorrected original size trend is more sensitive, requiring 39 deletions. These are finite deletion sensitivities, independent of any sampling model.

`systems.py` sorts contributions and accumulates from the retained end. `check_systems.py` forms sets from the atomic numbers, joins the archive in input order, uses 60-digit decimal arithmetic and subtracts the worst complete systems one at a time. All 18 boundaries agreed, with absolute residual sums at least 0.0140 eV/atom on either side of the crossings. [All estimates and counts](systems.json) · [Independent check](systems_check.txt)

## Independent implementation

The original study session computed the replacement separately by inserting the desired H vector directly after the first linear layer. This bypasses float32 weight rounding. We aligned the original checkpoint digests, cache rows, public entry IDs and 86 replacement identities. All 66,048 H-free predictions agreed byte for byte. On H, 43,263 of 66,048 edited outputs differed in float32, with a maximum absolute difference of 7.16 × 10⁻⁷ eV/atom and maximum MAE difference below 5.47 × 10⁻⁸. Across all three size comparisons, the same 17, 39 and 28 variants respectively had simultaneous increases in H bias and H MAE as ID MAE decreased. All 258 joint decisions and all 258 same-size anchor benefit decisions agree. [Cross-check output](hook_check.txt) · [Hook score summary](hook_summary.json) · [Independent probe checks](hook_verify.txt)

## Inputs and reproduction

The local commit 63da862 fixed the prediction matrix and score code before scoring these predictions. In [weights.npz](weights.npz), `h_ids` and `id_ids` are the ordered 256-entry OQMD ID lists. Each of `80_h`, `803_h`, `8036_h` and the corresponding `_id` arrays has 87 rows by 256 crystals. Row zero is the original model, followed by the labels in `names`. The `_gaps` arrays store maximum absolute preactivation discrepancies. The prediction-only data use the [same OQMD adaptation and labels](../../evidence/scoring-results.md). The [main README](../../README.md) gives the environment and checkpoint build commands.

From the PC-6824 root with NumPy 2.0.1, the portable replay is

~~~sh
python3 -I -B verification/weight_edit/score.py
python3 -I -B verification/weight_edit/verify.py
python3 -I -B verification/weight_edit/score_mean.py
python3 -I -B verification/weight_edit/verify_mean.py
python3 -I -B verification/weight_edit/systems.py
python3 -I -B verification/weight_edit/check_systems.py
python3 -B scripts/score_q_intervention.py
python3 -B scripts/verify_q_intervention.py
python3 -I -B verification/weight_edit/compare_hook.py
~~~

The first script regenerates the CSV and emits summary.json to stdout. The second joins OQMD entry IDs and applies scalar sums to re-evaluate every score. It also compares the bytes of all source controls. The contents of the matrix are bound to [a digest](weights.sha256).

Local revision 273e7cf froze [mean.npz](mean.npz) and its [digest](mean.sha256) before scoring. The array `entry_id` lists the 256 probes followed by the remaining 13,607 IDs in the archived order. The three prediction vectors are named 80, 803 and 8036. The third command emits the JSON for all panels. The fourth independently joins entry IDs and uses scalar summation to verify 84 means and MAEs.

## Offline forward pass from the saved tensors

[inference.npz](inference.npz) contains the 108 inference tensors of each of the three unmodified models, the pair limit, the element input table and the exact coordinates, cells, atomic numbers and offsets for all 13,863 H crystals and the 256 H-free probes. It uses the H order of mean.npz followed by the ID control order. All arrays load with `allow_pickle=False`. The coordinates are a reordered extract from OQMD as distributed by Li et al. and adapted by Xiao and Tadano, with the CSV attribution and CC BY 4.0 terms in [the source record](../../evidence/protocol.md). The JARVIS Tools 2024.4.20 atom input table carries the [NIST notice](JARVIS-LICENSE.rst). The accompanying networks were trained for this reconstruction.

Use Python 3.10, NumPy 2.0.1 and CPU PyTorch 2.6.0. Compile the local graph routine from the PC-6824 root. The default run checks 240 predictions on the H probe, ID controls and the first 16 additional H crystals. The two longer commands use Linux fork workers and allow a smaller worker count.

~~~sh
mkdir -p local/graph_build
g++ -std=c++17 -O3 -mfma -ffp-contract=off -fPIC -shared scripts/neighbors.cpp -o local/graph_build/neighbors.so
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B verification/weight_edit/replay_inputs.py
python3 -B verification/weight_edit/replay_inputs.py --mode mean --workers 12
python3 -B verification/weight_edit/replay_inputs.py --mode variants --workers 14
~~~

The [quick pass](replay_quick.txt), [41,589 full-panel predictions](replay_mean.txt) and [133,632 variant and base predictions](replay_variants.txt) agree exactly on the recorded CPU. The comparison threshold is absolute 10⁻⁵ eV/atom. The variants pass checks 87 rows at three sizes on both 256-entry probes. [Pack recipe](pack_inputs.py) · [Pack output](pack_inputs.txt) · [Digest](inference.sha256)

The original generation scripts `generate.py` and `full_mean.py` check the machine-specific checkpoint bytes before inference. The portable commands use the packed network tensors directly. Fresh training can produce different checkpoint file hashes because of machine metadata and timing. Compare the forecast tables when rebuilding from the original source. [Variant generation log](generation.txt) · [Full H generation log](mean_generation.txt) · [Experiment record](log.md)
