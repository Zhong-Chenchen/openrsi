# PC-6824 · Reading and reproduction guide

## Two-seed follow-up through 80,366 training crystals

The verification directory includes twelve fits, all intervention outputs, five-fold calibration, exact adverse deletion thresholds and independent checks. For a short offline audit run `python -B verification/radial/check_stress.py` and `python -B verification/radial/check_probes.py` from PC-6824. [Main result](../verification/radial/README.md) · [Standalone checks](../verification/radial/DATA.md) · [Calculation history](../verification/radial/log.md) · [Follow-up submission](../issue-followup.md)

## Earlier submission through 8,036

This is a partial result. [Overview](../README.md) · [Chronological log](../log.md) · [Problem statement](https://openrsi.foundation/openrsi-physics/commons/p/PC-006824/)

## Mechanism and mitigation

1. [Reconstructed ALIGNN baseline](../evidence/scoring-results.md) gives training, support, epochs, matched-update controls, feature swaps, initial H scoring and the data licence. [Original prediction lock](../results/frozen/manifest.json) · [Initial independent check](../check_output.txt)
2. [Source-preserving weight edits](../verification/weight_edit/README.md) proves the two-column identity, reports all 86 variants, tests the source mean on 13,607 additional crystals and evaluates offsets on 5,564 element sets absent from the probe. The fit parameters, inputs and forecast arrays are included. [Original preactivation protocol](../evidence/q-intervention-plan.md) · [Direct edits and offline reconstruction log](../verification/weight_edit/log.md)
3. [Hook-based q intervention](../evidence/q-intervention-results.md) runs all 85 source elements plus source_mean on ref-80, ref-803 and ref-8036. It records 41/86 sign reversals in mean drift, exact source-preserving certificates, an all-variant ID negative control and label-free mean anchoring. Raw matrices, entry-ID mappings and LF CSV scores are in results/.
4. [Three-level offset limit](../verification/offset_levels/README.md) and [per-H shift limit](../verification/offset_levels/fraction.md) derive the separate conditional claims for the original large-scale curve. See [figure extraction](../evidence/baseline.md), [independent reading](../evidence/raster-check.md) and [original integer and LP audit](../evidence/drift-review.md) for the data assumptions. [Paper comparison](../evidence/prior-audit.md)

The measurements use eV/atom. The networks were reconstructed through 8,036 training rows. The 803,669-row analysis uses the original paper's aggregate plots. Each interval and sign test applies to the panel specified in its report. This problem uses expert review.

## Offline checks

Run from PC-6824 in a separate copy with Python 3.10 and NumPy 2.0.1. The first group checks the complete tables and the two complementary implementations of the H corrections. Some scripts regenerate local output tables.

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B scripts/verify_scores.py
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

[Scores on all variants](../verification/weight_edit/scores.csv) · [Probe check](../verification/weight_edit/check_output.txt) · [Complement check](../verification/weight_edit/mean_check.txt) · [Element sets and deletion checks](../verification/weight_edit/systems_check.txt)

The last three commands check a second implementation that directly replaces H preactivations. [Comparison across all 66,048 H and 66,048 H-free outputs](../verification/weight_edit/hook_check.txt) · [Second implementation's full scores](../results/q_intervention_scores.csv)

To recompute model outputs on CPU from the packaged inputs, use PyTorch 2.6.0 and the [offline inference instructions](../verification/weight_edit/README.md#offline-forward-pass-from-the-saved-tensors). This works from the saved tensor arrays and C++ neighbor code. To reconstruct the source-only fits, use [the archive and training commands](../README.md#reproduction).

The two exact historical-figure audits require only the Python standard library.

~~~sh
python3 -I -B verification/offset_levels/levels.py
python3 -I -B verification/offset_levels/enumerate_three.py
python3 -I -B verification/offset_levels/check_fraction_dual.py
python3 -I -B verification/offset_levels/sweep_fraction.py
~~~

[Discrete offsets](../verification/offset_levels/check_output.txt) · [Lipschitz grid](../verification/offset_levels/fraction_check.txt) · [Exact rational sweep](../verification/offset_levels/fraction_sweep.txt) · [Failed attempts and numerical settings](../verification/offset_levels/log.md)
