# PC-6824 · Inverse scaling in leave-H-out OQMD ALIGNN

From PC-6824, run `python -B verification/advance-replay/replay.py` in the [recorded environment](verification/radial/DATA.md). A temporary copy passed all 13 offline commands and matched 82 archived checksums. [Full verification output](verification/advance-replay/standalone.log) · [Command manifest](verification/advance-replay/manifest.json)

## Reversing a natural increase in error

Training on 8,036 versus 80,366 H-free structures raises H MAE from 0.28821 to 0.31806 and from 0.31933 to 0.37993 eV/atom in two seeded runs. Subtracting a prediction drift estimated on 256 unlabelled H crystals brings the larger models to **0.26652 and 0.29326**. Both beat the smaller predictor on 11,879 crystals from different chemical systems even after any joint deletion of up to 16 probes and 39 whole test systems. The crossed 8,036 and 24,110 controls show a pool-size penalty and a duration benefit for both seeds. The two endpoint runs reach the adverse outcome through different training paths.

[Research report](verification/radial/README.md) · [Data, weights and commands](verification/radial/DATA.md) · [Exact deletion thresholds](verification/radial/stress-summary.csv) · [Experiment log](verification/radial/log.md) · [Follow-up submission](issue-followup.md)

## Earlier study of unsupported input columns

This research record follows the [official expert-review problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-006824/). Signed error is predicted minus reference formation energy in eV/atom, weighted equally over crystals unless specified. The first study locked forecasts and comparisons before extracting H formation energies. The subsequent interventions are retrospective. They use only the source alphabet, network weights and unlabelled inputs to choose the replacements and compute offsets. [Reading and reproduction guide](submission/README.md) · [Work log](log.md)

## Which change can reverse the learning curve?

Two columns of the first layer are active on H and zero for every one of the 85 H-free source elements. Changing only those columns can therefore preserve the entire source predictor while changing the H response. On 13,607 crystals outside a 256-entry probe, replacing H's first-layer response by the mean over source elements changed the **direction** of the MAE curve. The same 803 and 8,036 training runs underlie every row.

| Predictor | H MAE at 803 | H MAE at 8,036 | Change |
|---|---:|---:|---:|
| Original | 0.33827 | 0.31534 | −0.02293 |
| Source-mean edit | 0.42809 | 0.49930 | +0.07121 |
| Edit corrected with same-size original probe mean | 0.43164 | 0.41626 | −0.01538 |
| Original corrected with original 80-source probe mean | 0.32217 | 0.28959 | −0.03258 |

The paired difference between edited and original changes is +0.09414 [0.08815, 0.09979]. H-free probe MAE falls from 0.23102 to 0.10289. Across 86 source-derived H replacements, 39 show both higher H bias and higher H MAE as this H-free error falls. The 66,048 H-free controls are identical to their originals. The 256 probe predictions alone set the offsets applied to the other structures. After excluding every chemical system present in the probe, the unmodified 8,036 model's MAE falls from 0.29943 to **0.27105** on the remaining 11,879 crystals with the 80-source correction. [Derivation, score tables, independent checks and portable model tensors](verification/weight_edit/README.md)

These interventions establish one sufficient mechanism in the reconstruction. The historical study spans 8,036 to 803,669. Under the stated assumptions on the published histogram, even an oracle choosing among any three common offsets leaves at least 0.305099 eV/atom, above the historical 8,036-model MAE of 0.292922. With the matching H-fraction distribution and full-size absolute moment, every constant per-H correction also leaves more than 0.2966. These bounds constrain simple explanations of the historical increase. [Three offsets and a four-offset counterexample](verification/offset_levels/README.md) · [Per-H proof](verification/offset_levels/fraction.md)

## Locked test on all 13,863 H crystals

In a reconstructed ALIGNN, increasing the H-free source from 80 through 803 to 8,036 rows raised H bias from +0.00240 to +0.05892 to +0.08974 eV/atom. H MAE fell from 0.46497 to 0.33821 to **0.31497**. A correction using only the mean predictions of the 80 and 8,036 models reduced the latter to **0.29254**. All six prespecified adjustments improved MAE. The largest source fit here reaches the start of the published large-scale reversal. [Full results, data descriptions and intervention equations](evidence/scoring-results.md) · [Pre-score manifest](results/frozen/manifest.json) · [Machine-readable results](results/scores.json)

At a fixed 80 source rows, extending training from 125 to 1,250 optimizer steps worsened H probe MAE by 0.01188 and improved H-free probe MAE by 0.00967. With 1,250 steps in both fits, the 803-row model improved H probe MAE by 0.19273 over the extended 80-row fit. Swapping H preactivations in the 80/803 comparison gives an adverse H contribution of +0.01872 and an offsetting −0.19957 from the rest of the network. This offers a small-scale mechanism check. The historical high-data error increase is addressed separately with aggregate bounds.

### New source-equivalent q intervention

Using the two H-active columns 19 and 36 that have zero support in every H-free source list, I set each checkpoint's H preactivation to each of all 85 source-element preactivations, plus their source mean, while preserving every source-domain first-layer response by a rank-one q edit. The intervention changes H predictions substantially. Mean drift changes sign across ref-80, ref-803 and ref-8036 for **41 of 86** source-equivalent representations. C changes from −0.67268 to +1.05685 eV/atom, while source_mean changes from −0.13754 to +0.23693. An independent all-variant ID control gives exactly zero drift for all 86 variants at all three scales. A label-free mean anchor helps many variants but has negative gains for some, including Z15 at ref-8036. [Full q intervention results](evidence/q-intervention-results.md) · [Raw lock](results/q-intervention-raw.json) · [Scores](results/q_intervention_scores.csv)

### Quick offline replay

Use Python 3.10 and NumPy 2.0.1 in PC-6824. The supplied independent check recalculates all 75 contrasts and their 1,999-draw intervals directly from compact tables. It uses the label extract and the prediction files frozen in local revision fa2341e99abffaf42e2c86dcd558a97f944f6a0a. The task specifies expert review. [Complete independent check output](check_output.txt)

~~~sh
mkdir -p local/replay
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B scripts/score_frozen.py > local/replay/scores.json
cmp results/scores.json local/replay/scores.json
python -B scripts/verify_scores.py
~~~

## Conditional partial result

A readout that subtracts the change in mean H predictions relative to a smaller model uses the common unlabelled H inputs. Under the stated pooling and histogram assumptions, the 1% anchor removes 0.486245–0.838441 eV/atom of the reported 1.350645 increase by full scale. The remaining spread matters. An independent integer certificate gives a full-size MAE floor of 235272/277260 for **every** constant shift, even above the raw 33% loss. A low-retention construction reverses the intervention's benefit when the weight assumptions are relaxed. [Derivation and limitations](evidence/drift.md) · [Separate proof, numerical envelopes and counterexample](evidence/drift-review.md)

On the adapted dataset two of the H input's nine active CGCNN columns receive zero support at every scale. The other seven appear in all 59 reconstructed lists. Under uniform sample marginals the probability of any source element being absent anywhere across the five runs from 33% onward is below 0.000694. The result addresses the binary appearance of species and channels. Frequency, local environments and optimizer trajectories can still vary. [Exact rank, probability and affine nonidentifiability calculations](evidence/support.md) · [Contribution in relation to earlier work](evidence/protocol.md)

The historical counterfactual evaluates output drift. Our separate end-to-end reconstruction uses the public fork and a documented set of inferred options. We keep all H energies out of fitting, stopping, model selection and diagnostic contrasts. [Study plan](evidence/design.md) · [Embedding tests](evidence/feature-plan.md) · [Per-H correction plan](evidence/fraction-plan.md)

## Recovered baseline

In Li et al.'s S19 the H MAE rises from 0.292922 to 1.643566 between 8,036 and 803,669 training structures. The representative ID series falls from 0.092448 to 0.020060. A separate image reading of Fig. 5e recovers a factor of 5.6045, versus 5.61094 from S19 vectors. The public OQMD21 adaptation gives 13,863 H structures, 200,918 H-free ID structures and a source pool of 803,669. All 11 plotted counts match. The values above come from published graphics. Historical model weights and exact ordered training IDs remain unavailable. [Detailed baseline](evidence/baseline.md) · [Independent readout](evidence/raster-check.md) · [Li et al.](https://arxiv.org/abs/2406.06489)

## Reproduction

Run commands from this repository. The reference numerical environment used Python 3.10.15, NumPy 2.0.1, scikit-learn 1.6.0, SciPy 1.14.1, Pillow 10.4.0 and Poppler 22.02.0. The vector measurement uses only Python's standard library. Input files are local and excluded from Git. The download ledger contains exact URLs, digests and failures. The data are credited to OQMD, Li et al. and Xiao & Tadano. The reviewed public adaptation contains crystal structures. Its data card describes CC BY 4.0 for the CSV. [Sources and versions](evidence/sources.tsv) · [Scope and data lineage](evidence/protocol.md)

~~~sh
mkdir -p local/tmp local/cache local/web local/replay
export TMPDIR="$PWD/local/tmp" XDG_CACHE_HOME="$PWD/local/cache" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
curl -q -fsSL https://arxiv.org/src/2406.06489 -o local/web/arxiv-source.tar
curl -q -fsSL https://arxiv.org/pdf/2406.06489 -o local/web/2406.06489.pdf
curl -q -fsSL --limit-rate 12M https://hf-mirror.com/datasets/nims-spin-theory/Axy_extrapolation/resolve/4e054a0f54e27094f0352494e2ef6fd301c1f7e9/databases/OQMD.csv -o local/web/OQMD.csv
python scripts/extract_figures.py local/web/arxiv-source.tar > local/replay/paper.json
cmp results/paper.json local/replay/paper.json
python scripts/verify_raster.py --run independent
python scripts/prepare_oqmd.py local/web/OQMD.csv local/oqmd > local/replay/population.json
cmp results/population.json local/replay/population.json
python scripts/splits.py local/oqmd results/paper.json > local/replay/splits.json
cmp results/splits.json local/replay/splits.json
~~~

The source archive and CSV are checked by digest before processing. The cache contains no H energy values. The original CSV should be isolated from fitting code. Splits use a common ID set and nested training subsets per seed. The metadata field natoms disagrees with the actual coordinates for some structures. The cache uses the explicit arrays and checks H membership separately. [Log and failure history](log.md) · [Related results and comparison](evidence/prior-audit.md)

### Aggregate-only replay

The committed plot and split summaries suffice for this calculation. The independent mask options, full LP replay and numerical tolerances appear in the review. The integer comparison runs with the certificates-only option.

~~~sh
python scripts/drift_bounds.py results/paper.json results/splits.json > local/replay/drift.json
cmp results/drift_bounds.json local/replay/drift.json
python scripts/paired_drift.py > local/replay/prevalence.json
cmp results/paired_drift.json local/replay/prevalence.json
python scripts/independent_bounds.py --certificates-only > local/replay/certificates.json
python scripts/independent_bounds.py --mask single > local/replay/bounds-S.json
cmp results/bounds-S.json local/replay/bounds-S.json
~~~

### Reconstructed ALIGNN and source geometry

For the geometry checks use a C++17 compiler and an x86 CPU supporting FMA. The main implementation uses PyTorch 2.6.0+cu124 on CPU, with one thread and the full, expanded bond and angle lists. The separate DGL comparison requires the pinned fork and DGL 1.1.2. The rational projection uses SymPy 1.13.2. The two optional geometry reuse checks have their own timing scope. [Graph audit](evidence/graph-check.md) · [Stable bond classes](evidence/quotient-graph.md) · [Scalar reuse](evidence/shared-frontend.md)

~~~sh
mkdir -p local/graph_build local/experiments
curl -q -fsSL https://files.pythonhosted.org/packages/cb/6f/fd3abb5f2c01d3ca9b06f351b0abac099d2c621cd3bfec129646e558baed/jarvis_tools-2024.4.20-py2.py3-none-any.whl -o local/web/jarvis.whl
g++ -std=c++17 -O3 -mfma -ffp-contract=off -fPIC -shared scripts/neighbors.cpp -o local/graph_build/neighbors.so
python scripts/feature_support.py > local/replay/feature_support.json
python scripts/support_counts.py > local/replay/support_counts.json
cmp results/feature_support.json local/replay/feature_support.json
cmp results/support_counts.json local/replay/support_counts.json
python scripts/train.py local/experiments/ref-80 --fraction 0.0001
python scripts/train.py local/experiments/ref-803 --fraction 0.001
python scripts/train.py local/experiments/ref-8036 --fraction 0.01
~~~

The first two CPU fits used the graph code at revision 1c83926. The current optimized version produced byte-identical output in the separate 4,096-structure check. Existing checkpoints require the original code hashes on resume. Each new run stores its final weights, optimizer, schedule, RNG state, timestamps and probe predictions under its output directory. Time and memory fields depend on the machine. The scripts use final epochs. The probe is selected before label scoring.

### Controls, complete prediction sweep and original-label audit

The swap and freeze directories must be fresh. These commands extend the three fits above. The check on the pinned CSV independently rebuilds the released subset for comparison. The new lock has machine-specific checkpoint hashes. Compare the CSVs, keeping the archived lock available for the historical scoring replay.

~~~sh
python -B scripts/train.py local/experiments/ref-803-seed42 --fraction 0.001 --seed 42
python -B scripts/train.py local/experiments/ref-80-long --fraction 0.0001 --epochs 250
python -B scripts/check_pathways.py local/experiments/ref-8036
python -B scripts/swap_embeddings.py local/experiments/ref-80 local/experiments/ref-803 local/experiments/swap-80-803-01
python -B scripts/swap_embeddings.py local/experiments/ref-803 local/experiments/ref-8036 local/experiments/swap-803-8036-01
python -B scripts/predict_all_h.py local/experiments/ref-80
python -B scripts/predict_all_h.py local/experiments/ref-803
python -B scripts/predict_all_h.py local/experiments/ref-8036 --workers 6
python -B scripts/freeze_scores.py --out local/replay/frozen
cmp results/frozen/all.csv local/replay/frozen/all.csv
cmp results/frozen/id.csv local/replay/frozen/id.csv
cmp results/frozen/probe.csv local/replay/frozen/probe.csv
python -B scripts/score_frozen.py --source local/web/OQMD.csv --labels local/replay/h-labels.csv > local/replay/scores-from-source.json
cmp results/h-labels.csv local/replay/h-labels.csv
cmp results/scores.json local/replay/scores-from-source.json
~~~

## Fixed seed-123 probe archive

All three original-session CUDA fits completed at 8,036, 24,110 and 80,366 source structures with draw 0, seed 123, 25 epochs, batch size 16 and `max_pairs=20000`. [Frozen design](results/advance-r6/design.json) · [Probe scores](results/advance-r6/scores.csv) · [Independent verification](results/advance-r6/verification.txt)

Run `python -B verification/radial/check_probes.py` for the offline probe check. The [rebuild guide](verification/radial/DATA.md#train-independently) includes the training-side steps for preparation, scoring, decomposition, verification and archiving. [All H crystals and controls](verification/radial/README.md)

## Review record

[Earlier submission](issue.md) · [Follow-up](issue-followup.md) · [Follow-up trajectory](trace/) · [Research timeline](log.md)

The [research log](log.md) includes a final table of clean reproduction runs. The [trajectory](trace/) covers the earlier research and follow-up. Its [manifest](trace/manifest.json) describes the omissions. Commit identifiers in the experimental logs refer to local development history.
