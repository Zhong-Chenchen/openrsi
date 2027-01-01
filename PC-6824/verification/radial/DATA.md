# Reproduction and data dictionary

From the PC-6824 root run `python -B verification/advance-replay/replay.py` to execute the 13 offline commands in a temporary copy. It checks the saved log digests and 82 selected file hashes before and after the run. Exact figure bytes and floating-point serialization depend on the recorded environment. [Full stdout and stderr](../advance-replay/standalone.log) · [Command and hash inventory](../advance-replay/manifest.json)

Run from the PC-6824 root. [Main study](README.md) · [Run history](log.md) · [Prior reconstruction and source preparation](../../README.md#reproduction). PC-6824 has expert review. The tests here are independent research checks. The archived analysis uses Python 3.10, NumPy 2.0.1, SciPy 1.14.1 and Matplotlib 3.8.4 on Linux. Network execution adds PyTorch 2.6.0+cu124, the C++17 graph kernel and an x86 processor with FMA. The archived scoring phase runs offline without PyTorch or the source database.

## Offline checks

Use a writable copy. The first three steps verify existing locks. Subsequent scorers regenerate tables and figures in this directory. Keep the original tables for comparison. Each program exits nonzero on a failing assertion. The locks fix the archived predictions and the data behind the correction. SHA-256 hashes identify the inputs to the individual checks.

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
D=verification/radial
python -B "$D/seal.py" --through 8
python -B "$D/controls_lock.py" swaps10
python -B "$D/controls_lock.py" duration
python -B "$D/evaluate.py" --through 8
python -B "$D/controls_score.py" swaps10
python -B "$D/controls_score.py" duration
python -B "$D/numerical_audit.py"
python -B "$D/calibration.py"
python -B "$D/check_calibration.py"
python -B "$D/stress.py"
python -B "$D/check_stress.py"
python -B "$D/check_probes.py"
python -B "$D/figure.py"
~~~

For short checks, run `check_probes.py` for the separate seed-123 pilot and `check_stress.py` for the complete deletion frontier. `numerical_audit.py` uses NumPy choice and direct paired cluster totals to recompute selected estimates and intervals for all four comparisons. `check_calibration.py` independently computes absolute losses for each random draw and checks exponential moments in extended precision. `check_stress.py` uses an opposite sorting direction and rational arithmetic for the adverse examples. [Checks](numerical.log) · [Calibration](calibration-independent.log) · [Deletion](stress-independent.log) · [Probes](check-probes.log)

## Provenance

- The input is the [public OQMD21 adaptation](https://hf-mirror.com/datasets/nims-spin-theory/Axy_extrapolation/resolve/4e054a0f54e27094f0352494e2ef6fd301c1f7e9/README.md), snapshot `4e054a0f54e27094f0352494e2ef6fd301c1f7e9`, CSV SHA-256 `1b27be26250a2ed4b812a150b4d6a97cfd41401624c25a1b8da7f976ef7a0a30`. See [source ledger](../../evidence/sources.tsv), [protocol](../../evidence/protocol.md) and [population](../../results/population.json). The data card describes the CSV as CC BY 4.0. Credit OQMD, Li et al. and the Xiao–Tadano adaptation. Explicit coordinates and species determine the atom arrays. Some source natoms metadata disagree with the coordinate counts. The benchmark uses the per-atom `e_form` field.
- [Splits](../../scripts/splits.py) uses the last 803,669 of a NumPy RandomState(0) permutation of the 1,004,587 H-free rows. RandomState(0) permutes this pool once more and its last floor(fraction × 803,669) rows form each nested source. The 256 ID controls come from the separate held-out order. A separate RandomState(6824) permutes held-out ID rows and then H rows. The first 256 of each permutation are the controls and the unlabelled calibrators respectively. The packed file starts with those H probes and appends all other H entries in the frozen full-table order. [IDs and counts](../../results/splits.json)
- [Packed inference data](../weight_edit/inference.npz) include all 13,863 H rows followed by 256 ID controls, the entry IDs, cell, fractional coordinates, species, structure pointers and CGCNN table. [Earlier weights](../weight_edit/weights.npz) and the inference archive supply the CPU reference path. [H energies](../../results/h-labels.csv) and [ID references](../../results/frozen/id.csv) join by entry ID only for scoring. The source cache sets H labels to NaN. `probe`, `other_rows`, `disjoint` and `all` refer to 256, 13,607, 11,879 and 13,863 H rows. The disjoint panel excludes each exact element set found on a probe. It remains fixed for the deletion test.
- [Model](../../scripts/alignn_model.py) uses 92 CGCNN element features, radial and cosine expansions with 80 and 40 terms, width 256, two alternating graph/line-graph blocks and two graph layers, LayerNorm and SiLU, mean site pooling and scalar affine readout. [Training](../../scripts/train.py) minimizes squared error with AdamW, decay 0.00001 with the listed parameter exemptions and OneCycle maximum learning rate 0.001, pct_start 0.3. Drop partial 16-row batches. The 100,000 (42) and 20,000 (123) line-pair limits split large batches into microbatches. Each loss sum divides by the actual full batch count before a single optimizer step. The seed comparison changes grouping as well as initial parameters and shuffling.

## Contents

- `fits/` and `control/` contain weights and per-run metadata for six 25-epoch fits and six duration controls. The compressed arrays contain model tensors, H/ID probe predictions and, for the controls, per-row visit counts. The JSONs include training histories and hashes of the originating checkpoints. Optimizer state stays in the training directory. `control/pred-*.npz` gives the additional prediction vectors. [Three primary training probes](../../results/advance-r6/) also include the design, progress, arrays, independent checks and every pairwise decomposition. These separate 256-row pilot intervals resample crystals with seed 682431. The main tables resample whole chemical systems.
- `forecasts/` contains eight sets of predictions, H first and then ID, in the order in `entry_id`. The five columns are raw, H-incident floors 1%, 5%, 10%, and non-H 5%. `source_minima.npz` and `exposure.npz` supply source minima and the paired H/non-H counts for each of those three quantiles. `paths/` records four reciprocal combinations per crystal, with H and non-H readout contributions in that order. Model pair order is small/small, small embedding/large rest, large embedding/small rest, large/large.
- `lock8.json` and `evaluation8/` are final. Versions 5–7 preserve partial stages, including the CPU baseline. `swaps3` contains early 24,110 swaps, `swaps10` covers both sizes. `duration-lock.json` binds cells A–F and their coefficients, in mean, intercept, H-fraction slope order. `*-estimates.csv` and `*-effects.csv` contain the raw and paired tables. Gain means original loss minus edited loss. A comparison ending `vs_A` uses edited minus small. Crystal means weight rows, system means give each element set equal weight. The two-order effect and intervention definitions appear in the [report](README.md).
- `calibration/samples.npz` contains a 13,863-element fold assignment and a 5 × 1,999 × 1,024 matrix of zero-based draw indices. `loss.npz` stores the six-by-1,999 pooled MAEs for each model pair. `folds.csv` records comparator-specific risk crossings and tilts. `summary.csv` gives means, percentiles and win counts. Every draw uses the complement of its own fold.
- `stress.csv` records each of two extremizing offsets per deletion count and comparator. Divide integer totals by `unit` to recover sums in eV/atom. `previous` and `remaining` straddle the first nonpositive retained total. A blank previous means the inequality already failed. Group count as minimum deletions is the sentinel for no nonempty failure. `stress-witnesses.json` lists deleted entry IDs and atomic-number strings for the original and 16-removal tests. `stress-summary.csv` reports the smaller threshold across both endpoints. Ties count as failures throughout.

## Recompute predictions from the stored weights

The energy-free forward pass can run on CPU. Select `--device cuda` for a compatible GPU. The predictor and readout scripts compare existing arrays at tolerance 0.00003 eV/atom. A second implementation inserts a hook into the normal network forward pass.

~~~sh
mkdir -p local/graph_build
g++ -std=c++17 -O3 -mfma -ffp-contract=off -fPIC -shared scripts/neighbors.cpp -o local/graph_build/neighbors.so
python -B "$D/predict.py" cpu-803 cpu-8036 cuda-42-8036 cuda-42-24110 cuda-42-80366 cuda-123-8036 cuda-123-24110 cuda-123-80366 --device cpu
for seed in 42 123
do
    python -B "$D/paths.py" control "$seed" 8036 24110 80366 --device cpu
    python -B "$D/paths.py" swap "$seed" 24110 80366 --device cpu
done
python -B "$D/hook_check.py" --device cpu
~~~

## Train independently

Prepare `local/oqmd` and the pinned `local/web/jarvis.whl` with the [original commands](../../README.md#reproduction), and compile the kernel above. Run the following in a new working copy with empty training directories. This sequential version uses one idle physical CUDA device 0. The original multi-device launchers and dates are in [log.md](log.md). Numerical trajectories can vary across devices and reduction order.

~~~sh
mkdir -p local/advance-r6 local/radial local/duration
python -B scripts/advance_r6_plan.py
python -B "$D/geometry.py"
python -B "$D/train_second.py" 8036 24110 80366 --device 0
python -B scripts/train.py local/advance-r6/ref-8036-cuda --fraction 0.01 --seed 123 --draw 0 --epochs 25 --device cuda --max-pairs 20000 --probe 256
python -B scripts/train.py local/advance-r6/ref-24110-cuda --fraction 0.03 --seed 123 --draw 0 --epochs 25 --device cuda --max-pairs 20000 --probe 256
python -B scripts/train.py local/advance-r6/ref-80366-cuda --fraction 0.1 --seed 123 --draw 0 --epochs 25 --device cuda --max-pairs 20000 --probe 256
for seed in 42 123
do
    python -B "$D/duration.py" "$seed" 0 8036 24110 80366
done
~~~

Use `--device cuda` for all three seed-123 commands to record the same device string expected by the exporter. For a new run, make an isolated analysis directory containing only the scripts, protocols and recalculated geometry summaries. This keeps new locks independent of the archived versions. The commands below use the same root and resolve the previously archived CPU reference inputs.

~~~sh
mkdir -p local/rebuild
cp "$D"/*.py "$D"/*.md "$D"/geometry.json "$D"/source_minima.npz "$D"/exposure.npz local/rebuild/
D=local/rebuild
python -B "$D/export_fit.py" local/advance-r6/ref-8036-cuda local/advance-r6/ref-24110-cuda local/advance-r6/ref-80366-cuda local/radial/seed42-8036 local/radial/seed42-24110 local/radial/seed42-80366
python -B "$D/duration_export.py" local/duration/fit-42-8036 local/duration/fit-42-24110 local/duration/fit-42-80366 local/duration/fit-123-8036 local/duration/fit-123-24110 local/duration/fit-123-80366
~~~

Run the prediction block again with `D=local/rebuild`, then use the offline commands with that value of `D`. The original `check_probes.py` compares against the archived pilot by checkpoint hash. Generate the matching pilot with `scripts/score_advance_r6.py --require-complete`, `scripts/mechanism_advance_r6.py --require-complete`, `scripts/verify_advance_r6.py --require-complete` and `scripts/archive_advance_r6.py` in the fresh copy before that check. Compare the new metrics to the published tables. The compact archive supports exact arithmetic and score replay independently of retraining.
