# Actual weight edits and H-frame transfer · 2027-01-01 UTC

## 03:11–03:28 · Reproduce the preactivation intervention in parameter space

Read the locked [original plan](../../evidence/q-intervention-plan.md), revision 672b1d2, and the already scored untreated models. Use seed 123 checkpoints with nested H-free prefixes 80, 803 and 8,036. The [implementation](generate.py) edits columns 19 and 36 of the actual first linear map, computing the desired differences in float64 and writing float32. The two probes each have 256 entries, batched in groups of up to 16 with 20,000 angle pairs per microbatch. Keep the same order and maximum-pair rule as the reference prediction code. The extra base run is row zero. Worker shards write temporary files and atomically rename them.

Started the separate weight edit at 03:11:30. Local revision 58008aa at 03:22:39 recorded the code and [analysis plan](plan.md) while generation was running. The previous H scores were visible. The code uses no formation-energy labels to construct replacements. By 03:27 the generation completed with all 261 rows. The weights.npz prediction matrix, its digest and both scoring programs were fixed in 63da862 at 03:27:22 before grading this branch. The [matrix](weights.npz) SHA-256 is `e6257a8f6cf78a6fc96ec258fa099d3ff122f50c469029e8171929e64c10ab2d`.

Commands run from PC-6824, using Python 3.10.15, CPU PyTorch 2.6.0+cu124 and NumPy 2.0.1. The original generation uses the exact local checkpoint archives named in results/frozen/manifest.json. The matrix and stdout were copied from local/weight-edit/weights.npz and local/weight-generation-01.out to this directory. Stderr was empty. The lookup uses the OQMD entry identifiers obtained by mapping cache row numbers through local/oqmd/ids.npy.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B -u verification/weight_edit/generate.py --workers 12 > local/weight-generation-01.out 2> local/weight-generation-01.err
python3 -I -B verification/weight_edit/score.py > verification/weight_edit/summary.json
python3 -I -B verification/weight_edit/verify.py > verification/weight_edit/check_output.txt
~~~

Every unmodified H and H-free output matched the archived probe. Maximum preactivation error 4.09781933e-8. All 66,048 H-free edits preserved the output bytes. The scalar check used independent lookup and summation and differed by at most 2.22e-16. At 803 → 8,036, 39/86 variants showed simultaneous bias and H MAE increases as H-free MAE fell. There were 42 H MAE increases, 81 bias increases and 41 mean-drift sign changes over the three sizes. At 8,036 the two unlabelled anchors improved 76 and 52 variants respectively. The early anchor harmed some variants by as much as 0.75837 eV/atom. [Every row](scores.csv) · [Contrasts](summary.json) · [Worker log](generation.txt) · [Independent check](check_output.txt)

## 03:28–03:36 · The other 13,607 entries

After seeing the probe reversal, fixed the source-mean extension and [all reported comparisons](complement_plan.md) at 315042d, 03:28:41 UTC. Started full_mean.py at 03:28:55. All 165 blocks finished by 03:35:15. Every one of the 768 shared probes reproduced exactly. Copied local/weight-mean/mean.npz to this directory with digest `b65c3eaf794e63c26cb3a2fadb4a41458b9ad4d5a4f7dd4718730acf9f665f74`, along with the stdout as mean_generation.txt. Stderr was empty. Local revision 273e7cf at 03:35:31 fixed the matrix and both new scoring programs before scoring.

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -u verification/weight_edit/full_mean.py --workers 12 > local/mean-generation-01.out 2> local/mean-generation-01.err
python3 -I -B verification/weight_edit/score_mean.py > verification/weight_edit/mean_results.json
python3 -I -B verification/weight_edit/verify_mean.py > verification/weight_edit/mean_check.txt
~~~

Both old and new panels share previously measured H labels. The two transfers fit only prediction offsets on the 256 probes. For the 13,607 remaining crystals the 803 → 8,036 change in MAE was −0.02292525 untreated and +0.07121018 edited. At 8,036 the same-size and early offsets saved 0.08303508 and 0.07448647 eV/atom relative to the edit. Both worsened the 803 scores. Earlier untreated fits still had lower MAE at both scales. Resampled matched rows 1,999 times at seed 682407 with fixed offsets. Scalar validation in original archive order matched 84 summaries within 1.12e-16. [Worker log](mean_generation.txt) · [All panels](mean_results.json) · [Verification and intervals](mean_check.txt)

## 03:37 onward · Reproduce the network outputs on a new machine

The original checkpoint byte hashes include optimizer and run metadata. To make verification independent of those bytes, extracted each of the 108 trained model tensors from each checkpoint after checking the digests. Included each max-pairs limit and the unique inference structures in probe, complement and control order. The [packed data](inference.npz) contain 14,119 structures and 233,936 atoms. The JARVIS table was read from the pinned wheel with its original notice. [Data sources and licence](README.md)

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B verification/weight_edit/pack_inputs.py > verification/weight_edit/pack_inputs.txt
python3 -B verification/weight_edit/replay_inputs.py --mode quick --workers 1 > verification/weight_edit/replay_quick.txt
python3 -B verification/weight_edit/replay_inputs.py --mode mean --workers 12 > verification/weight_edit/replay_mean.txt
python3 -B verification/weight_edit/replay_inputs.py --mode variants --workers 14 > verification/weight_edit/replay_variants.txt
~~~

The standalone inference check reconstructs the local neighbor graph from the saved fractional coordinates, cell and atom types and reruns the original network with fresh row edits. [Quick pass](replay_quick.txt) and [all 41,589 H outputs](replay_mean.txt) agreed exactly. The supplied README gives the C++ build command. The packer uses the original checkpoint files and graph cache. The portable scorer reads the archive and original reference files in this folder.

## 03:48–03:51 · Transfer across distinct element sets

After seeing the complement results, committed [the support and deletion check](system_plan.md) at 8068800. This supplements the paired row bootstrap with whole-system deletion and equal-system weighting. Group by the unordered set of atomic numbers obtained from the packaged input geometry. Reuse the 256 probe offsets. Also transfer the original 80-source anchor to the unmodified fit. The computation changes neither the fitted networks nor the calibration sample.

~~~sh
python3 -I -B verification/weight_edit/systems.py > verification/weight_edit/systems.json
python3 -I -B verification/weight_edit/check_systems.py > verification/weight_edit/systems_check.txt
~~~

Removing the 240 probe element sets left 11,879 structures on 5,564 other sets. Original MAE changes by −0.020487 and edited MAE by +0.083494. The transferred 80-source offset improved the unmodified 8,036 model by 0.028377 per crystal, requiring at least 626 complete element-set deletions to lose the benefit at fixed calibration. The two corrected edits also improved at 8,036, though the trend after early anchoring is fragile to removal of 11 systems. Scalar 60-digit arithmetic reproduced 40 model summaries and all 18 deletion thresholds. [Numerical output](systems.json) · [Independent checks](systems_check.txt)

The main clean archive pass at b4615b2 reproduced the eleven earlier offline outputs and regenerated scores.csv byte for byte. The 240-example forward check compiled its C++ neighbor routine in a fresh directory. Independent ID-only hook results matched the direct parameter edits at every entry before H scoring.

## 03:45–03:57 · Complete portable probe replay

The 14-worker variants command above reran every 256-entry probe for the untreated and 86 edited models, for both H and H-free sets and three sizes. The full comparison to the original matrices gave 133,632 equal float32 values, maximum absolute difference 0.0. This uses the portable weights, coordinates and compiled neighbor calculation. [Complete output](replay_variants.txt)

## 04:10–04:12 · Hook and parameter implementations

The independent H intervention finished at 04:10 UTC with an empty stderr. Before reading the hook scores, we checked the raw archive SHA-256 `90d3e80193746950eb26da44793788f75b0a8882e7dd373398b9df01965f9844`, IDs, variant order and all base forecasts. The original session stored the raw local matrices, mapped the row numbers to entry IDs, and then scored the mapped files. This sequence is distinct from the earlier pre-score Git locks of the direct weight-edit and full-panel matrices.

~~~sh
python3 -B scripts/score_q_intervention.py > verification/weight_edit/hook_summary.json
python3 -B scripts/verify_q_intervention.py > verification/weight_edit/hook_verify.txt
python3 -I -B verification/weight_edit/compare_hook.py > verification/weight_edit/hook_check.txt
~~~

The first two commands were also run in a temporary directory with only their inputs and scripts. The CSV and JSON were byte-identical to the original session's outputs. All three checkpoints matched. The H-free controls were bitwise identical. The H changes produced a maximum absolute implementation difference of 7.152557373e-7, with 43,263 numerical differences. The maximum MAE discrepancy is 5.46569936e-8. The two implementations agree on all 258 joint classifications and 258 decisions about the same-scale anchor. [Complete paired check](hook_check.txt) · [Summary](hook_summary.json) · [Independent variant check](hook_verify.txt)
