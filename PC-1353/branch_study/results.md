# Paired kinetic restrictions at Γ = 85.47008547

The sample contains the 15 matched offsite and lattice pin layouts generated with seeds 135320–135334. Each layout has 1,400 particles and seven pinned particles. The motion model, initial configurations, equilibrium warm-up, source trajectories, and topology filters are defined in the parent project's `baseline.md`, `kinetics.md`, `src/mc.cpp`, `src/branch.cpp`, and `src/mesh.hpp`.

For a placement, seed, mode, and region, define the dimensionless displacement statistic

$$M_r = \frac{\sum_b\sum_{i\in r(b)} |x_i(t_b+16\tau_B)-x_i(t_b)|^2/(d/2)^2}{\sum_b |r(b)|},$$

where the labels $r(b)$ are the mobile particle identities within $8d$ or beyond $24d$ of their nearest pin at the segment start. The 16 non-overlapping segments start at $t_b=16b\tau_B$ for $b=0,\ldots,15$. Each branch restarts from the observed source state and uses the source's particle selection, proposal and acceptance random numbers at that time. The finite-sample denominator pools particle–segment observations inside each layout. The independent replicate unit for uncertainty is the layout seed.

Write $D=M_{\rm near}-M_{\rm far}$. For a restriction $F$, the branch contrast within a given layout is $R_F=D_{\rm open}-D_F$. A positive $R_F$ says that the restriction lowers the near-minus-far MSD. The paired offsite-versus-lattice comparison is $R_{F,\rm offsite}-R_{F,\rm lattice}$. The other recorded contrasts use the same construction separately for near and far MSDs. The offsite and lattice configurations share the same original random anchors and assignment to lattice sites. One is pinned at the anchors and the other at their assigned lattice sites, after which their full preparation and dynamics differ.

The isolated-count mode rejects thermally admissible moves that would change the number of connected, isolated adjacent 5–7 components in the periodic Delaunay graph. The fixed count includes components touching a pinned particle. It permits rearrangement and exchange when the total count stays fixed, and it can reject mergers involving larger clusters. The frozen mode rejects any move that changes the Delaunay graph. These symmetric kinetic filters leave the Gibbs measure invariant, but conditional sectors and finite-time paths differ. The trajectories have finite warm-up and this check does not establish equilibrium. Neither filter isolates the effect of one identified dislocation event.

The run was first restricted to four evenly distributed block indices 0, 5, 10, and 15, then extended to the remaining 12 after the processing speed became clear. This extension was chosen after partial per-layout results had appeared and is exploratory. Source RNG draws are consumed across omitted blocks, so each selected block receives the same random sequence as it would in a contiguous 16-block replay. When merging, the script combines the per-block squared-displacement sums and counts before dividing. The 16-block grid differs from the original primary statistic's overlapping time origins.

Every open continuation is required to reproduce its source coordinates frame by frame and its accepted flip log is checked against the stored Delaunay graphs. Each filtered branch has a direct periodic triangulation and topology census at frames 1, 73, and 144 of every segment. Each initial-to-final energy change is independently checked by direct all-pair cutoff summation. The two matched pilot placements were checked against the saved full 16-block filtered continuations, exactly, on all frames. Per-run endpoint arrays, event logs, summary statistics and checksums are stored under `series/` and `series_remaining/`.

The summary uses the mean of 15 map-level values, a two-sided Student t interval with 14 degrees of freedom, and a percentile interval from 20,000 matched-seed bootstrap samples. The uncertainty reflects map-to-map and finite-trajectory variation under these protocols. It does not estimate systematic errors from finite size, initial preparation, choice of lag, phase classification, or the relationship between Monte Carlo steps and experimental dynamics.

## Results

All values below are in units of $(d/2)^2$. The columns report equal-weight averages across maps after separately pooling the particle–segment observations within each map.

| Branch | Placement | Near MSD | Far MSD | Near minus far |
|---|---|---:|---:|---:|
| Open | Offsite | 1.610823 | 1.649431 | -0.038609 |
| Open | Lattice | 1.418687 | 1.632282 | -0.213595 |
| Fixed isolated count | Offsite | 1.581635 | 1.648696 | -0.067060 |
| Fixed isolated count | Lattice | 1.412006 | 1.636281 | -0.224275 |
| Frozen graph | Offsite | 1.419950 | 1.615602 | -0.195652 |
| Frozen graph | Lattice | 1.388993 | 1.591824 | -0.202831 |

The open offsite near-minus-far average is -0.03861 with t95 [-0.10722, 0.03000]. Thus this sample's absolute near-pin excess is compatible with both signs. The open offsite-minus-lattice difference in $D$ is +0.17499 with t95 [0.10890, 0.24107]. It was positive in all 15 paired seeds. The corresponding difference is +0.15721 under fixed isolated count and +0.00718 under the frozen graph.

The table below compares each restricted branch with its matching open continuation. The paired column is the offsite value minus the lattice value. Brackets are 95% Student t intervals over seeds.

| Restriction | $R_{F,\rm offsite}$ | $R_{F,\rm lattice}$ | Paired difference |
|---|---:|---:|---:|
| Fixed isolated count | +0.02845 [0.00322, 0.05368] | +0.01068 [-0.01294, 0.03430] | +0.01777 [-0.01253, 0.04807] |
| Frozen graph | +0.15704 [0.08567, 0.22841] | -0.01076 [-0.03330, 0.01177] | +0.16781 [0.09847, 0.23714] |

The paired bootstrap intervals are [-0.00899, 0.04468] for fixed isolated count and [0.11255, 0.23380] for the frozen graph. The corresponding paired contrasts are positive for 11/15 and 15/15 seeds. Directly comparing the two restricted kernels gives $R_{\rm frozen}-R_{\rm isolated}=+0.15003$, t95 [0.08222, 0.21785] for the paired placement difference. The interventions overlap and this last contrast is a kinetic sensitivity comparison.

Near and far respond differently. In offsite layouts the fixed isolated-count restriction changes the near MSD by open minus restricted +0.02919, t95 [0.00392, 0.05445], and the far MSD by +0.00074, t95 [-0.00924, 0.01071]. Freezing the graph changes the near MSD by +0.19087, t95 [0.11578, 0.26597], and the far MSD by +0.03383, t95 [0.02577, 0.04189]. The corresponding frozen effects in lattice layouts are +0.02969, t95 [0.01024, 0.04914], and +0.04046, t95 [0.02783, 0.05309]. The far group must therefore be included in the near-minus-far comparison.

The first four-block grid alone gave a fixed-count paired difference of -0.04463, t95 [-0.09973, 0.01047]. The full 16-block estimate is +0.01777, t95 [-0.01253, 0.04807]. The increase in coverage was exploratory and this difference illustrates finite-origin sensitivity.

Aggregated across 192,568,320 attempted moves per placement and branch, fixed isolated count vetoed 35,082 of 344,119 topology-changing proposals for offsite pins and 9,021 of 209,292 for lattice pins. Frozen connectivity vetoed 340,579 and 218,617 topology-changing proposals, respectively. Offsite open, fixed-count and frozen acceptance fractions were 0.634885, 0.634692 and 0.633126, while mean accepted squared jump per attempted move was 0.001729300, 0.001728659 and 0.001723196 in simulation length-squared units. Differences in these elementary rates accompany the restrictions.

The full-grid results and all additional intervals, extrema, sign counts, and leave-one-out means are in `summary_full.csv`, with per-map values in `series_rows_full.csv`. The independently recomputed original overlapping-origin estimates for these same offsite and lattice layouts are -0.02626 and -0.21128. Their time-origin grid differs from this branch analysis.

The recorded data do not identify a physical mechanism for the reported experimental solid excess. In this finite model, the broad frozen-graph intervention changes the offsite-versus-lattice contrast more strongly than the fixed-isolated-count intervention. Both interventions can reroute many paths, the absolute offsite excess is uncertain, and an isolated 5–7 component count is not a one-to-one label for the unbinding of a particular dislocation pair.

## Validation

Across the 30 independent layouts, all 69,120 selected open frames reproduced the original coordinates exactly, and their replayed graphs matched the cached source graphs. The filtered branches passed 2,880 independent periodic triangulation checks. A subsequent independent reading verified the stored endpoint MSDs, event-veto accounting, file digests and energy differences for all 180 branch files. The maximum independent endpoint energy discrepancy was $7.84\times 10^{-11}$. The pilot pooled-MSD check agreed with its previous full-grid output within $4.44\times10^{-10}$, where the previously published CSV values are rounded. Validation output is in `verification.json` and `pilot_verification.json`.

## Reproduction

The original trajectories, cached triangulations, and parent `src/` files must be present. Commands below run from the `PC-1353` directory. The branch output directories cache successful runs and compare source and binary digests before reuse.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
g++ -std=c++17 -O3 -fno-math-errno -ffp-contract=off -fPIC -shared -Wall -Wextra branch_study/branch_sparse.cpp -o branch_study/branch_sparse.so
python -B branch_study/run.py baseline --workers 4
python -B branch_study/run.py pilot --workers 2
python -B branch_study/run.py pilot --workers 2 --remaining
python -B branch_study/run.py series --workers 4
python -B branch_study/run.py series --workers 4 --remaining
python -B branch_study/summarize.py
python -B branch_study/summarize.py --full
python -B branch_study/verify.py
```

The tested environment is Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, and g++ 10.5.0. `log.md` records the exact commands and files used during this analysis.
