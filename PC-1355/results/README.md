# Result files

* `final-56.csv`, `final-215.csv`, `final-angle5.csv` contain each saved
  low/near/high/age snapshot and the corresponding defect and order measures.
  The settings are (gap/a, angle/degree) = (5.6,3), (2.15,3), (5.6,5).
* `final-maps.csv` pools ratios within each pin map; `final-summary.csv` gives
  the mean, SEM and contributing-map count for every observable and condition.
  `nan` denotes an undefined value, including a no-defect denominator or an
  SEM based on only one map.
* `temperature-pairs.csv`, `temperature-paired-summary.csv`,
  `aging-blocks.csv`, and `aging-deltas.csv` specify the comparisons in the
  paper. `orientation-original.csv` and `orientation-replicate.csv` contain
  independent nine-tile results for all eight high-stage frames and the first
  and last five aging frames for each of four N=4,356 histories.
* `tiled-bicrystal.csv` gives the target-density four-size construction.
  `bicrystal.csv` records the original five registration offsets and four gaps;
  `tiled-bicrystal-before-rescaling.csv` and
  `tiled-bicrystal-rescaled-first.csv` preserve intermediate experiments.
* `study-*` are the original interrupted-session analyses, while `newage-*`
  and `final-*` add the newly completed second aging maps without replacing
  them. `recomputed-*` are a fresh complete reanalysis of the final snapshots.
* `*-audit.json`, `*-check.log`, `orientation-verified.json`, and
  `check_output.txt` contain numerical integrity and reproduction checks.
  `artifact-manifest.sha256` hashes every included source and raw-data file;
  `src/manifest.py --check` verifies both hashes and coverage.
  The failed initial synthetic test and network sandbox failure are retained
  with private paths redacted. `duplicate-refresh.json` and
  `duplicate-final.json` record the read-only duplicate searches;
  `related-issue-14844.log` summarizes an inspected
  different-model issue.
* `diagnostics.png` is the initial plot; `aging-diagnostics.png` shows both
  independent maps per protocol. Per-frame curves are correlated histories.

The main table columns are defined in [methods.md](../methods.md) and the
paper. Plots are descriptive and do not constitute independent data.

## Review controls

* `review_relax.csv` contains all five initial and final measurements. The relaxed positions and boxes are the arrays `xy0` through `xy4` and `box0` through `box4` in `review_relax.npz`, in increasing order of registration offset. The linked and adjacent columns count sites. `review_relax.txt` records stopping criteria and residuals.
* `review_null_draws.csv` contains all 32 × 500 matched frame/draw records. The last four columns count selected pairs under fixed and randomized centres. Columns ending in `shuffle_all` permute missing entries with the observed jumps. The other two keep the finite mask fixed. The shared random marks are applied to both geometries. `review_nulls.txt` gives the aggregate scores and randomization quantiles.
* `review_size_draws.csv` contains 64 × 500 frame/draw records at Γ⁻¹=0.0140. The middle-size rows reuse the corresponding draws above. `review_sizes.txt` gives each map, each size, and the large-minus-small contrast. For each draw within a map, divide twice the sum of selected pairs by the sum of defects over the eight frames. Then average equally across maps. This is an algorithmic linking fraction.
* `verify_review.txt` records independent direct force, topology, dense assignment, orientation, linking and aggregation checks. All inputs are the saved RP trajectories and the existing geometric construction.
