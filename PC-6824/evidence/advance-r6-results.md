# r6 natural-scaling CUDA probe results

All three CUDA checkpoints, the independent replay and the paired decomposition completed on 2027-01-01. This exploratory report covers the seed-123 training probes. [Complete 13,863-structure study](../verification/radial/README.md) · [Compact archive](../results/advance-r6/) · [Standalone check](../verification/radial/check-probes.log)

## Frozen design

The design was generated before H-label scoring by `scripts/advance_r6_plan.py`. The three source-only fits use the nested S19 split at 8,036, 24,110 and 80,366 rows, draw 0, seed 123, 25 epochs, batch size 16, `drop_last=True`, `max_pairs=20000`, and the same reconstructed LayerNorm ALIGNN as the earlier 8,036 fit. The fixed ID and H probes contain 256 rows each. The manifest records the full cache and code hashes. `source_y[hydrogen]` is checked to be all NaN and every training subset is checked to be disjoint from the H rows.

Training uses only source labels. H labels from `results/h-labels.csv` enter `scripts/score_advance_r6.py` only after a completed checkpoint and are never used for fitting, early stopping, checkpoint choice, hyperparameter choice, or correction. The H score therefore remains a final evaluation of a prelocked run.

## Scoring and decomposition

For each completed run, the scorer checks that `ids.npy[h_rows]` and `ids.npy[id_rows]` reproduce the frozen entry-ID order before computing H MAE/bias/RMSE and ID MAE/bias/RMSE. The mechanism script compares every completed pair of scales, including adjacent and direct 8,036-to-80,366 comparisons. Let `p_old` and `p_new` be predictions on the same probe and `c = mean(p_new - p_old)`. The prediction-only anchored output is `p_new - c`. The raw MAE change is decomposed exactly as

```text
mean_shift_component = MAE(p_new) - MAE(p_new - c)
centered_shape_component = MAE(p_new - c) - MAE(p_old)
raw_change = mean_shift_component + centered_shape_component
```

The same quantities are computed on the H-free ID probe using source energies as a negative control. The script also stores 1,999 paired bootstrap intervals with seed 682431. The mean anchor uses only predictions and is fixed before reading H labels.

## Current run state

At the time of this draft, the 8,036 CUDA run is active in `local/advance-r6/ref-8036-cuda`, and the coordinating session has active 24,110 and 80,366 runs in the corresponding directories. The final machine-readable score, decomposition and independent verification outputs are respectively `local/advance-r6/scores.json`, `local/advance-r6/mechanism.json` and `local/advance-r6/verification.txt`. They are intentionally absent or partial until the relevant checkpoints finish.

## Interpretation limits

The probe has 256 H-free and 256 H rows and is shared across scales. It can test a fixed prediction drift and a prediction-only mean correction. It cannot replace the coordinating session's full 13,863-crystal H evaluation, independent seed-42 runs, or short-range radial intervention. The CUDA fit is a reconstruction of the pinned public protocol and should be reported with its code and cache hashes. Any numerical trend is retrospective exploratory evidence and must not be described as a pre-registered claim.

The completed 8,036 CUDA checkpoint uses the same split, seed and epoch schedule as the prior CPU checkpoint. Fixed probe row order is identical. The final H prediction correlation is 0.998264 and the ID correlation is 0.999517, while the maximum absolute CPU/CUDA prediction differences are 0.231198 eV/atom on H and 0.211459 eV/atom on ID. This hardware-dependent drift is retained as a limitation rather than silently treating the CUDA run as bitwise equivalent. The new scale comparison should therefore use the three CUDA runs under one device family, with the prior CPU fit serving as a protocol and row-order audit only.

## First completed scale transition

The 8,036-to-24,110 CUDA transition is now complete on the fixed 256-row probe. H MAE changes from 0.30666847 to 0.30497120 eV/atom, a raw change of −0.00169727. The H prediction mean shifts upward by +0.03601500 eV/atom. The prediction-only mean-shift component is +0.01850569 eV/atom, with bootstrap interval [0.01472484, 0.02201764]. After subtracting that shift, the centered-shape component is −0.02020296 eV/atom, with interval [−0.03607122, −0.00502519]. These components sum to the raw change. H bias rises from +0.09667836 to +0.13269336 eV/atom.

The H-free ID negative control changes MAE from 0.10216485 to 0.06390935 eV/atom. Its mean-shift component is −0.00271358 [−0.00439454, −0.00100759] and its centered-shape component is −0.03554191 [−0.04861498, −0.02373067].

## Completed transition to 80,366

On the 256 fixed H probe rows MAE rises from 0.30666847 to 0.39344103 eV/atom. The unlabelled prediction shift is +0.16877317. Removing it gives MAE 0.30263477. The shift and centered components are +0.09080626 and −0.00403369. The H-free probe improves from 0.10216485 to 0.04521984. An independent offline check reconstructed all 18 paired intervals across six decompositions. [Paired effects](../results/advance-r6/mechanism.csv) · [Verification](../results/advance-r6/verification.txt)
