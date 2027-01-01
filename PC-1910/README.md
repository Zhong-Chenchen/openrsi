# PC-1910 · Matched crystal gaps at low site coverage

From PC-1910, run `python -B verification/advance-replay/replay.py` in the [recorded environment](verification/transfer/DATA.md). A temporary copy passed all 14 offline commands and matched 179 archived checksums. [Full verification output](verification/advance-replay/standalone.log) · [Command manifest](verification/advance-replay/manifest.json)

## Follow-up · Which interpolants can be excluded?

In OQMD, 20 high-poor-fraction crystals across 18 formulas are accurate within 0.10 eV/atom at both training sizes, while every element-conserving mixture of training reference energies misses that tolerance at both sizes. Two fresh draws give 12 and 21 such examples on their own matched supports. MP and JARVIS give zero under this joint test. A separate test finds 24, 12 and 2 accurate high-p cases respectively with feasible elemental composition but certified separation in each fit's final representation. [Study](verification/transfer/README.md) · [Proofs and offline replay](verification/transfer/DATA.md) · [Case table](verification/transfer/mixture/joint.csv) · [Follow-up submission](issue-followup.md)

## Earlier matched-gap study

This is an exploratory partial result for [Physics Commons PC-1910](https://openrsi.foundation/openrsi-physics/#commons/p/PC-1910). It compares 5+-element crystals with poorly covered environments to crystals of the same reduced formula, using fixed individual structures at 20,000 and 55,000 training records. The comparison includes a composition-only network and a zero-gap benchmark. [Derivation and precise estimands](derivation.md) · [Complete standalone check output](check_output.txt) · [Research log](log.md)

For two crystals with formula **H4Na2NiO10Se2**, any predictor using the formula alone must miss at least one by 0.26578 eV/atom or more. A graph predictor stayed below 0.10 for both crystals at both training sizes in **five of six fresh seeds**. One crystal had 17/19 poorly covered sites at both sizes. The six-seed mean had a worst error of 0.06959. A second example at 0.05 reproduced in just one fresh seed. The examples came from an exploratory quarter-bin scan. These reruns tested sensitivity to initialization and shuffling on the same split. [Selection, failures and independent replay](evidence/audit/fresh-seeds.md)

The primary Materials Project (MP) panel has 50 supported formulas and 162 same-formula low/high pairs. The formula-weighted graph advantage over predicting a zero energy gap is 0.01347 eV/atom at 20,000 and 0.03545 at 55,000. Its paired change is 0.02197, with a 95% formula-bootstrap interval of [0.00956, 0.03444]. Removing MP formulas present in the JARVIS 5+ test list leaves 46 formulas and 76 pairs, with paired change 0.02147 [0.00853, 0.03487].

The JARVIS reference-standardized panel has only five supported formulas and 21 low/high pairs. Its zero-gap advantage is −0.07857 and 0.00134, for paired change 0.07991 [0.00517, 0.19611]. The interval is highly unstable because it resamples only five formulas. Same-side comparisons among persistently poorly covered MP crystals contain only five formulas despite having 59 pairs. There, the graph has a larger mean gap error than zero at both sizes. These are exploratory, post-fit diagnostics on finite, observational datasets. They do not establish a causal size effect or a general out-of-distribution guarantee.

## Whole-crystal results

The fixed low group has $p_{20000}<0.5$ and the fixed high group has $p_{55000}\ge0.5$. Every formula in this table has both groups. Each cell reports a crystal-weighted MAE in eV/atom followed by the count below the strict 0.10 eV/atom tolerance. The following tables and search counts use the original fits with seeds 1910–1912.

| Dataset | Training | Low graph, MAE and successes | High graph, MAE and successes | High composition, MAE and successes |
|---|---:|---:|---:|---:|
| JARVIS U5 | 20,000 | 0.06598, 9/11 | 0.12848, 3/9 | 0.18110, 3/9 |
| JARVIS U5 | 55,000 | 0.03431, 11/11 | 0.06905, 5/9 | 0.13213, 6/9 |
| MP M5 | 20,000 | 0.07587, 60/87 | 0.14710, 37/67 | 0.18026, 26/67 |
| MP M5 | 55,000 | 0.04883, 76/87 | 0.10962, 43/67 | 0.13930, 48/67 |

Each formula gets equal weight in the following high-minus-low graph MAE contrasts. JARVIS gives 0.03987 [−0.04396, 0.13989] and 0.03863 [−0.01481, 0.10052] at the two sizes. MP gives 0.08800 [0.04289, 0.13735] and 0.07798 [0.03852, 0.12190]. These formula-weighted contrasts differ from subtracting the crystal-weighted columns above. Corresponding success-fraction contrasts and the composition control are in [summary.csv](evidence/pairwise/summary.csv). The larger per-size matched supports, including migrants, are in [U5 bins](evidence/results/U5/bins.csv) and [M5 bins](evidence/results/M5/bins.csv).

## Same-formula gap results

For each eligible formula average the absolute error of every high-minus-low predicted energy gap, then average formulas equally. The baseline gap is zero, as for any deterministic composition-only predictor. A positive advantage is the baseline gap MAE minus the graph gap MAE. Differences are formed within the same formula before bootstrapping.

| Dataset and group | Formulas / pairs | Zero-gap MAE | Graph gap MAE, 20k → 55k | Advantage change, 95% interval |
|---|---:|---:|---:|---:|
| JARVIS U5, low × high | 5 / 21 | 0.08187 | 0.16044 → 0.08053 | 0.07991 [0.00517, 0.19611] |
| MP M5, low × high | 50 / 162 | 0.15675 | 0.14327 → 0.12130 | 0.02197 [0.00956, 0.03444] |
| MP M5, high × high | 5 / 59 | 0.01894 | 0.08476 → 0.07951 | 0.00525 [−0.03339, 0.04362] |

For MP low × high, leaving any one formula out gives a paired change between 0.01986 and 0.02453. The individual-seed changes are 0.02235, 0.02659 and 0.01882. For U5 they are 0.07932, 0.08954 and 0.07112. Seeds share the same split and are sensitivity checks, not independent datasets. Exact composition-network gap losses, high × high results for both datasets, native JARVIS sensitivity, formula-level observations, success fractions and bootstrap limits are in [summary.csv](evidence/pairwise/summary.csv) and [per-formula.csv](evidence/pairwise/per-formula.csv).

The U5 and J5 models were separately refitted on different target conventions. Changes between their results combine label changes with refitting. The native J5 low/high advantage change is 0.08243 [0.00567, 0.19866], on the same five formulas and 21 pairs.

## Can a composition-only forecast explain the successes?

For two held-out structures of the same reduced formula, a reference gap of at least twice the strict error tolerance rules out simultaneous success by any formula constant. We test both structures at both sizes and inspect the individual graph seeds as well as their average. The fixed half split has zero 5+ graph certificates at 0.10 and 0.05 eV/atom. The full error-tolerance intervals on these same pairs give two all-seed MP examples at higher tolerances. [All 204 panel-pair rows](evidence/audit/large-gap-frontier.csv)

A separate post-fit test pools adjacent prespecified quarter bins at each of their three boundaries. At the 75% poor-site boundary, the original 0.10 eV/atom test succeeds in all six graph fits on both structures of **H4Na2NiO10Se2**. Their reference gap is 0.53157425 eV/atom and the largest of the twelve errors is below 0.05754. One crystal has 17/19 poor sites at both sizes. Its partner goes from 11/19 to 7/19, so it only enters the primary low bin at the larger size. At the 0.05 sensitivity tolerance a second pair, **CaFeLaO6V**, passes all six fits. This gives 1/39 and 1/49 eligible pairs respectively in the 75% analysis. We verified the raw structures, labels and all 156 nearest distances in a separate periodic-image calculation. [Evidence and denominators](evidence/audit/quarter-pairs.md) · [Direct geometry check](evidence/audit/mp-witness-check.txt)

In the separate exact-four-element tests at the fixed half split, there are two MP graph-ensemble certificates at 0.10 and 25 at 0.05, versus zero and two in reference-standardized JARVIS. [Four-element results](evidence/audit/certificate-summary.md)

## Data, split and models

JARVIS 3D uses the OptB88vdW archive published as [Figshare file 38521619](https://ndownloader.figshare.com/files/38521619). MP uses [Matbench mp_e_form](https://ml.materialsproject.org/projects/matbench_mp_e_form.json.gz), with the [documented target and dataset](https://hackingmaterials.lbl.gov/automatminer/datasets.html). Both held-out tests retain all records with at least five elements whose reduced formula occurs at least twice. The JARVIS test has 463 records and 157 formulas, and MP has 3,265 records and 976 formulas. Each training pool contains at most four elements. Each dataset uses an independent seed-93254 permutation and a 2,500-record development set.

U5 derives a common JARVIS formation-energy reference by subtracting the composition-weighted [JARVIS unary table at commit 48d2921](https://github.com/usnistgov/jarvis/blob/48d2921e423626a63e544a4d51889bc5bf5b9a95/jarvis/analysis/thermodynamics/unary.json) from the published relaxed energy per atom, then refits on those targets. The [source audit](evidence/pairwise/source-audit.txt) reconstructs the saved labels and verifies row IDs, formulas and atom counts. The original JARVIS field names and rounding require care. The archive's nominal `optb88vdw_total_energy` is used as eV/atom, consistent with the inspected exporter, and the native formation field can differ from this common-reference reconstruction. The MP target follows the snapshot's own conventions, and its full DFT settings are unavailable in the file. The datasets are fitted and evaluated separately. Source hashes and counts are in [source-hashes.txt](evidence/audit/source-hashes.txt) and [the derivation](derivation.md).

Both predictors use a one-step, species-resolved periodic radial representation. The graph network applies trainable 64- and 32-unit SiLU hidden layers to each site's center species and two neighbor-species radial sums, then averages site outputs. The composition control uses the same architecture, optimizer, seeds and training schedule with cell element fractions in place of the radial input. Each size is trained from scratch for 48 epochs using CPU PyTorch 2.6.0, Huber loss with $\delta=0.1$, AdamW and three seeds 1910–1912. The three predictions are averaged. Details, coverage thresholds and strict comparisons are in [protocol.md](protocol.md), [derivation.md](derivation.md), and [learn.py](scripts/learn.py).

The geometry split, thresholds, models and fixed groups were locked before their respective scores. The specific gap comparisons, overlap restriction and interpretation in this README were selected after earlier score tables were visible. The certificate audit is post-fit and exploratory. The 10,000-draw bootstrap resamples whole formulas, not pairs or model seeds, and its uncertainty is conditional on the fitted models, split and selected support. It does not account for hyperparameter exploration, training-split variation, database dependence, or multiple comparisons. Small gaps can be sensitive to the published rounding and structures need not have identical DFT convergence settings.

## OQMD21 independent coverage and ridge control

The initial ridge stage used only the prepared OQMD21 ids, pointers, atomic numbers, fractional coordinates, cells, H mask, source_y array and manifest in the adjacent PC-6824 workspace. The [later graph audit](verification/transfer/witness.log) checked the selected training records and all 12,374 test entries against the source CSV. The cache contains 1,018,450 unique structures, 1,004,587 H-free finite-target rows and 13,863 H rows with NaN source_y. Its manifest records 1,216 coordinate/natoms discrepancies and one missing natoms value. The source is an OQMD formation-energy field from the public Xiao–Tadano adaptation. Complete per-calculation DFT convergence settings are unavailable.

Applying the same seed-93254 split gives 983,656 at-most-four-element training candidates and 3,386 repeated 5+ formulas across 12,374 test structures. The two prefix coverage scores use the same two 4 Å radial channels and 75th development-site percentile as the main analysis. OQMD vectors are drawn in ascending atomic-number order from z.npy. MP and JARVIS vectors in this repository are drawn after lexicographic element-symbol sorting. OQMD's development threshold is 0.8225814050621226. Fixed low/high support has 374 formulas and 1,367 pairs at 20k, 105 formulas and 256 pairs at 55k, with 54 formulas in both supports. [Coverage lock and input audit](evidence/oqmd/README.md)

The independent ridge uses element fractions as its composition input and appends the mean and population standard deviation of the 14 local radial descriptors for the structure input. Both centered ridge fits use alpha 1.0, an unpenalized intercept and the at-most-four-element training prefixes. Development MAE for composition/structure is 0.4078735167/0.3914053167 at 20k and 0.4131422227/0.3947063443 at 55k. Across all OQMD test structures, structure-ridge MAE is 0.5778481173 and 0.5823813030, compared with 0.6537252606 and 0.6608245362 for composition. Among 1,527 structures poor at both sizes, 23 structure predictions pass 0.10 eV/atom at both sizes. On fixed low/high support, pair-weighted zero-gap MAE is 0.0557928601 and 0.0806024117, while structure-ridge gap MAE is 0.0762503279 and 0.0924947390. Among 127 persistent-poor low/high pairs, zero have nonempty strict minimax intervals and 11 pass the 0.10 tolerance at both sizes. This is a negative ridge control and is not a result from the main session's true graph-network training.

The corrected ridge script writes ridge-predictions-unlabeled.csv and ridge-prediction-lock.json before it indexes test source_y. The first run used an earlier ordering that indexed y_test before fitting and is retained under evidence/oqmd/preread/ with its source, hashes and timeline. [Independent ridge-table check](evidence/oqmd/ridge-check.txt) · [Independent periodic-image check](evidence/oqmd/geometry-check.json) · [Follow-up submission](issue-followup.md)

From the PC-1910 root, the OQMD cache-dependent replay is

    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B scripts/oqmd_coverage.py --tag full
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B scripts/oqmd_ridge.py
    python3 -B scripts/check_oqmd_ridge.py
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B scripts/check_oqmd_geometry.py

The first two commands read the adjacent prepared structure cache. The two checkers read only local evidence files or the same structure arrays and do not require OQMD.csv.

## Relationship to accepted work

[#4734](https://github.com/OpenRSI-Foundation/physics-commons/issues/4734) identified the ambiguity of site-level error. All errors here are for whole structures or differences of whole-structure energies. [#13890](https://github.com/OpenRSI-Foundation/physics-commons/issues/13890) was accepted on December 31, 2026. Its revised issue reports a trained site network, 2,500 held-out at-most-four-element control MAEs of 0.09009 and 0.05488, and formula-weighted coverage contrasts whose intervals include zero. This result adds a fixed-crystal, same-formula gap comparison, an explicit composition-only control, and an independently fitted second dataset. The [local prior-work audit](evidence/audit/prior-1910-20261231.json) preserves the refreshed index, issue and comment hashes.

An older #13890 version at [commit ec833355](https://github.com/QingyunQian/OpenProblemHunter/tree/ec833355b999802746dd0a14da7a9ca25314a3e7/problems/materials/PC-001910-matched-coverage) was reproduced to all printed digits in its 12 supported rows, with a 6.11e−16 threshold difference. The [run](evidence/baseline/13890-run.txt) and [comparison](evidence/baseline/13890-diff.txt) are saved.

We subsequently retrieved [the accepted revision](https://github.com/QingyunQian/OpenProblemHunter/tree/b2a907b738a1666e82d9cc463326ff950268c8d9/problems/materials/PC-001910-matched-coverage) and repeated its original bootstrap and model training. The published aggregation was reproduced byte for byte. Two local training runs agreed exactly with one another, with development MAE 0.09235 and 0.05546 versus the published 0.09009 and 0.05488. All 926 poor-site counts agree with our original JARVIS comparison. On the same 21 pairs the retrained network's advantage over a zero gap rises by 0.08502 [0.00497, 0.20476], yet remains negative at both sizes. Of nine persistently poorly covered crystals, only two meet the 0.10 tolerance at both sizes under both graph predictors, and the composition-only control also succeeds on those two. [Tests, exact enumeration and reproduction](evidence/accepted-13890/README.md) · [Individual errors](evidence/accepted-13890/persistence.json)

## Reproduce

From this directory, the standalone analysis uses only the Python 3.10+ standard library and the committed compact coverage, target and forecast tables. It checks the existing coverage/prediction locks and label hashes, reconstructs all summaries, runs an independently written gap calculation, and repeats the MP overlap sensitivity. It requires no network access or original archives.

```sh
sh scripts/check_pairwise.sh
python3 -B scripts/check_certificate_lock.py
python3 -B scripts/check_large_gap_frontier.py
python3 -I -B scripts/quarter_pairs.py
```

The subsequent twelve-model test uses the saved weights and NumPy. Run `python3 -B scripts/check_new_seeds.py` for the two fixed pairs. [Complete training, geometry and full-panel replay instructions](evidence/audit/fresh-seeds.md)

The complete captured output is [check_output.txt](check_output.txt). To recheck the labels against the full original archives, place the JARVIS zip, MP gzip and unary JSON under `.cache/data/` with the names and SHA-256 hashes listed in [source-hashes.txt](evidence/audit/source-hashes.txt), then run the following with NumPy and SciPy installed.

```sh
export PYTHONNOUSERSITE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=''
python3 -B scripts/export_pair_labels.py
```

The source audit verifies original archive hashes, joins every test row and requires a byte match with the compact label files. Full structure-to-prediction reproduction additionally requires NumPy 2.0.1, SciPy 1.14.1, PyTorch 2.6.0 and the original archives. On a separate copy, `graphs.py J`, `graphs.py M`, `coverage_sites.py J`, `coverage_sites.py M`, `uniform.py`, then `learn.py U --orders 5` and `learn.py M --orders 5` rebuild the inputs and graph/composition fits. Prefix each filename with `python3 -B scripts/`. Those steps consume substantial CPU time and storage and write their output tables. The full training was completed in the earlier logged session and was not rerun for this report.

The task package specifies expert review and has no official checker. The supplied check verifies the archived computation rather than certifying the scientific claim. Related published context is [Li et al., arXiv:2406.06489](https://arxiv.org/abs/2406.06489) and [Merchant et al., 2023](https://doi.org/10.1038/s41586-023-06735-9). The round6 refresh on 2027-01-01 records #13890 as accepted and #4734 as an upheld challenge. Its local snapshot and discussion hashes are preserved by the parent research workspace and summarized in the final log entry.

## Review record

[Earlier submission](issue.md) · [Follow-up](issue-followup.md) · [Follow-up trajectory](trace/) · [Research timeline](log.md)

The [research log](log.md) includes a final table of clean reproduction runs. The [trajectory](trace/) covers the earlier research and follow-up. Its [manifest](trace/manifest.json) describes the omissions. Commit identifiers in the experimental logs refer to local development history.
