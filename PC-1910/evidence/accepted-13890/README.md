# Cross-model check on the accepted version of #13890

We repeated the training in Qingyun Qian's [accepted solution](https://github.com/OpenRSI-Foundation/physics-commons/issues/13890) at [revision b2a907b](https://github.com/QingyunQian/OpenProblemHunter/tree/b2a907b738a1666e82d9cc463326ff950268c8d9/problems/materials/PC-001910-matched-coverage). This is a follow-up to our earlier baseline replay and to the locked JARVIS and MP panels. The matched-pair question had already been evaluated on our models. This is an exploratory cross-model check on the same JARVIS structures.

## What reproduced

The author archive supplies the [source hashes](SHA256SUMS), [original training output](published.txt) and paired aggregation. Qian's bootstrap on that original output gave a [byte-identical aggregation](paired-replay-13890.txt), SHA-256 434b368d776ba6fb720d5111b2efbba489787a52dc80bc38998ffc8fdab9dc03. Qian's text and data are CC BY 4.0 and code is Apache-2.0. The original train.txt is stored as published.txt with its content intact. The author-supplied SHA256SUMS refers to the upstream file names.

On CPU with Python 3.10.15, PyTorch 2.6.0+cu124, SciPy 1.14.1 and NumPy 2.0.1, the [unmodified training replay](train-replay-13890.txt) and a [second replay adding forecast export](diagnostic-replay-13890.txt) produced identical stdout, SHA-256 6b5a738e4f4eb66ff6eb8f9473d96093f6b90786075a78e2d2c4f9936508af21. The [exporter](../../scripts/export_accepted.py) checks the training source hash and inserts an evaluation-only block after the epoch loop. It forwards the complete development plus test batch sequence and requires every absolute error to equal the original float32 result. Both exported tables contain the 463 native test rows, site counts, poorly covered site counts and forecasts in eV/atom. The two sets of 463 counts match our earlier coverage files exactly. All 11 and 13 formula differences from the local stdout are recovered from these rows using float32. The newer fixed-pair diagnostics use the native CSV targets and float64 arithmetic.

| Training size | Published development MAE | Local MAE | Published high−low | Local high−low, 50,000-draw interval |
|---:|---:|---:|---:|---:|
| 20,000 | 0.090092 | 0.092349 | −0.038594 | −0.049900 [−0.130269, 0.010967] |
| 55,000 | 0.054877 | 0.055462 | −0.018970 | −0.020805 [−0.060946, 0.009193] |

The local fits differ from the author’s weights or predictions at the level of the reported statistics. The cause is unresolved. At either size both versions yield high-minus-low intervals spanning zero on the size-specific support. For the local replay that support has 11 formulas at 20k (low 0.06760, 17/19 below 0.10, high 0.04600, 16/19) and 13 formulas at 55k (low 0.03768, 20/22, high 0.04274, 15/18). Each side mean counts each crystal once. The contrasts give each formula equal weight. [Complete aggregation](check_output.json)

## What changes on fixed structures

We use the [same definitions](../../derivation.md) for the native JARVIS test throughout. Five formulas support both a persistently low and a persistently high fraction of poorly covered sites. These give 11 low, 9 high and 21 low×high pairs. The zero-gap MAE is 0.082122 eV/atom. On the local retraining of the accepted network the gap MAE falls from 0.177752 to 0.092728. Although the gain over zero is negative at both sizes, its change is positive, +0.085024. One formula, C6CuFeK2N6, contributes about 0.31601 / 5 of that change. Dropping any single formula yields changes from 0.027276 to 0.107805. One other formula, B2FeLi2MnO6, supplies 14 of the 21 pairs. Clustering at formula level matters.

| Predictor on identical native test rows | Fixed high−low MAE 20k → 55k | Paired change in gap advantage, enumerated percentile interval | Persistent high-group successes |
|---|---:|---:|---:|
| Retrained #13890 | −0.101779 → −0.060243 | +0.085024 [0.004973, 0.204763] | 5/9 |
| Our graph ensemble | +0.038434 → +0.024184 | +0.082425 [0.005668, 0.198656] | 3/9 |
| Composition ensemble | +0.077425 → +0.074767 | −0.000000016 [−0.000000048, 0.000000000] | 3/9 |

A persistent success requires absolute whole-crystal error below 0.10 eV/atom at **both** training sizes. Of nine high rows, the two graph models share exactly JVASP-147142 and JVASP-44786 as persistent successes. The composition-only model succeeds on both. In the low group all three predictors succeed on the same nine of eleven. These overlaps show the limits of interpreting an isolated accurate high-coverage-distance example as evidence of a learned structural extrapolation. The gap comparison asks whether the graph resolves differences between structures of identical composition. The two graph estimates of the absolute error contrast even have opposite signs, and their five-formula intervals overlap zero at each size. The common gain in gap prediction is sensitive to individual formulas and conditional on one split. The models also differ in training, capacity and ensembling.

The [independent calculation](../../scripts/replay_persistence.py) uses the absolute difference of signed residuals for gap loss, lists all 20 rows and all absolute errors, and enumerates every ordered resample of five formulas with replacement. Each of the 3,125 outcomes gets weight 1/3,125 with linearly interpolated percentiles. This eliminates Monte Carlo error conditional on five formulas. The underlying small-sample uncertainty remains. [Persistence IDs, exact resampling and individual errors](persistence.json)

## Reproduce from compact tables

From PC-1910, the first command requires NumPy and the second uses the standard library. The saved [20k](accepted-20000.csv) and [55k](accepted-55000.csv) forecasts are outputs of our local refit.

~~~sh
python -B scripts/accepted_replay.py
python -B scripts/replay_persistence.py
~~~

## Repeat training

Use a fresh scratch directory containing Qian's pinned train.py, train.txt, bootstrap.py and paired.txt. Put the SHA-256-checked Figshare [JARVIS zip](https://ndownloader.figshare.com/files/38521619) in PC-1910/.cache/data. From PC-1910, with the author files under .cache/accepted-13890, run

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 OMP_NUM_THREADS=1
export JARVIS_DATA_DIR="$PWD/.cache/data"
python -B scripts/export_accepted.py .cache/accepted-13890/train.py .cache/accepted-13890/export.py
cd .cache/accepted-13890
python -B bootstrap.py > rebuilt-paired.txt
cmp paired.txt rebuilt-paired.txt
python -B train.py > plain.txt
python -B export.py > with-export.txt
cmp plain.txt with-export.txt
~~~

The local export opens new files exclusively. Compare both generated CSVs with the local copies when using the same environment. A different environment can change trained forecasts. The offline replay asserts the hashes of the archived run.
