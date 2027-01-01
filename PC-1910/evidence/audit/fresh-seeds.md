# Do the two same-formula examples survive fresh training?

On the first pair, **five of six fresh seeds** satisfy all four error inequalities at 0.10 eV/atom. On the second pair, one of six satisfies the stricter 0.05 test. Both pairs were found by searching the original three seeds. The [follow-up plan](fresh-seed-plan.md) fixed the pairs, tolerances, sizes and six seeds before refitting. This tests variation in training on a common partition. The crystal targets had already been seen in the exploratory analysis.

## Four inequalities per seed

At 20,000 and 55,000 training structures, require *each* of the two test crystals to have absolute error strictly below the stated tolerance. Values below are maxima over these four errors, in eV/atom. The last row averages forecasts over the six seeds separately for each crystal and training size before taking errors.

| Seed | H4Na2NiO10Se2 at 0.10 | CaFeLaO6V at 0.05 |
|---|---:|---:|
| 1913 | 0.059633 | 0.061201 |
| 1914 | 0.087043 | 0.109268 |
| 1915 | 0.072648 | 0.077744 |
| 1916 | 0.105427 | 0.052566 |
| 1917 | 0.091474 | 0.115727 |
| 1918 | 0.038782 | 0.026650 |
| Six-seed ensemble | 0.069586 | 0.073668 |

For the first pair the only failed inequality concerns MProw-54101, the **better covered** partner, at 20,000 rows in seed 1916. The other structure, MProw-67036, keeps 17 of 19 sites above the development threshold, and stays below 0.10 in all twelve fresh fits. For the second pair MProw-117233 misses at 20,000 for seeds 1913–1917. Seed 1917 also misses on MProw-120535. All four structures pass their respective tolerances in every fresh 55,000-row fit.

Combining the discovery and replication seeds gives 8/9 and 4/9 successes respectively. The first three seeds were used for selection, so the fresh counts have a different interpretation. The two same-formula error floors are 0.26578712 and 0.05158476 eV/atom, rounded down. The second is only 0.00158 above the threshold. [All errors](fresh-seed-check.txt) · [Discovery denominators and geometry](quarter-pairs.md) · [Trial-by-trial logs and weights](../fresh-seeds/)

## Matched-bin sensitivity

After the two fixed tests, we summarized the complete fresh panel at all three earlier boundaries without choosing further examples. The table keeps exactly the same structures on each side at both sizes. A formula contributes only if represented on both sides. Each crystal counts once per row, independently of how many pairs include it. The MAE and hit counts use the six-seed mean forecasts. Each hit has absolute error below 0.10 eV/atom. The last column counts individual seeds with strictly lower group MAE at 55,000 than at 20,000.

| Poor fraction cut | Formulas | Side | Crystals | MAE at 20k → 55k | Hits at 20k → 55k | Seeds improving |
|---|---:|---|---:|---:|---:|---:|
| 25% | 26 | Below | 114 | 0.02483 → 0.01813 | 111 → 112 | 6/6 |
| 25% | 26 | At or above | 64 | 0.06924 → 0.05912 | 55 → 56 | 5/6 |
| 50% | 50 | Below | 87 | 0.08071 → 0.04844 | 61 → 75 | 6/6 |
| 50% | 50 | At or above | 67 | 0.14416 → 0.10988 | 41 → 44 | 6/6 |
| 75% | 57 | Below | 66 | 0.11913 → 0.08738 | 43 → 48 | 6/6 |
| 75% | 57 | At or above | 75 | 0.18924 → 0.13887 | 40 → 48 | 6/6 |

The 50% high group's MAE falls in each new seed. Its 55k MAE still exceeds that of its matched low group in each seed. Comparing the 25%, 50% and 75% rows directly would mix different formula supports. [Complete size-specific and persistent counts at both tolerances, individual MAEs and replay errors](fresh-panel-check.txt)

## Reproduction

Run from PC-1910. The first command needs only NumPy and the committed files. It verifies all twelve model file digests and row lists. For the four nominated crystals it computes 48 output values by averaging unmerged per-site outputs in float64 from [direct periodic site features](../fresh-seeds/site-inputs.npz) and checks every individual decision. The second command uses the full MP graph cache. It multiplies the sparse unmerged feature matrix and averages each structure in float64, independently of the float32 PyTorch training readout. Over 3,265 rows, 157,212 sites and 12 fits, the largest absolute deviation from the stored 39,180 forecasts was below 0.000002 eV/atom.

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B scripts/check_new_seeds.py
python3 -B scripts/replay_seed_panel.py
~~~

For rebuilding, follow the [source hashes](source-hashes.txt) and use a separate Linux copy with the pinned MP file in `.cache/data`. Use Python 3.10, NumPy 2.0.1, SciPy 1.14.1 and PyTorch 2.6.0 on CPU. The training script reuses existing model files after validating the input fingerprint. To force new fits, start the separate copy with an empty `evidence/fresh-seeds` directory. Run the following before the two checks above.

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B scripts/graphs.py M
python3 -B scripts/coverage_sites.py M --orders 5
python3 -B scripts/check_mp_witness.py --site-inputs evidence/fresh-seeds/site-inputs.npz
python3 -B -u scripts/fit_new_seeds.py --workers 6
~~~

The original [analysis protocol](../../protocol.md) specifies the development cutoff and graph architecture. The twelve files contain row IDs, predictions, input fingerprint and all linear weights and biases. Each companion text file contains the software versions, training losses and archive hash. [Training output](fresh-training.txt) · [Independent geometry output](mp-witness-check.txt)
