# Paired event and mobility accounting across 15 pin maps

## Result and scope

We analyzed the saved trajectories from the 15 matched pin maps with seeds 135320–135334, for both pin placements and both temperatures. This is a finite reduced-model result. It identifies the measured displacement windows associated with sampled defect events. It does not establish the causal contribution of those events or resolve the experimental mechanism.

At each seed, the offsite and lattice-anchored simulations use the same initial mobile lattice and matched random proposal streams. There are seven pinned particles among 1,400, and both placements use the same temperature and pin fraction. Moving the anchors changes the distance-band membership as well as the dynamics. The warmer stage follows the colder stage, so the two stages are dependent. Each stage has 12,000 equilibration sweeps and 9,216 recorded sweeps, with a configuration every four sweeps. The dilute calibration is 36 sweeps per Brownian time $\tau_B$. The short warm-up, crystalline initial state, finite box, Metropolis dynamics, interaction truncation and phase classification limit comparison with an experimental equilibrium solid. See [series.md](series.md) and [baseline.md](baseline.md) for the model and controls.

The per-map MSD is pooled over origin windows and mobile particles within each distance band. Near and far refer to particles whose distances from the nearest pin are below $8d$ and above $24d$ respectively, evaluated at the origin. The reported displacement is $z=|\Delta r|^2/(d/2)^2$. The colder stage has $\Gamma=1/0.0117\simeq85.47$ and lag $16\tau_B$. The warmer stage has $\Gamma=70$ and lag $64\tau_B$. Origins are $1\tau_B$ apart. All reported means weight the 15 disorder maps equally. Intervals below are two-sided 95% Student-$t$ intervals using the 15 maps, or the 15 within-map offsite-minus-lattice differences for paired values. These are descriptive uncertainty estimates for the sampled maps.

| $\Gamma$, lag | Placement | Near MSD | Far MSD | Near minus far, 95% interval |
|---|---|---:|---:|---:|
| 85.47, $16\tau_B$ | Offsite | 1.60755 | 1.63381 | −0.02626 [−0.07944, 0.02693] |
| 85.47, $16\tau_B$ | Lattice | 1.41609 | 1.62737 | −0.21128 [−0.23530, −0.18726] |
| 85.47, $16\tau_B$ | Paired difference | 0.19146 | 0.00644 | **0.18502 [0.12856, 0.24148]** |
| 70, $64\tau_B$ | Offsite | 2.85789 | 2.66668 | 0.19121 [−0.17446, 0.55688] |
| 70, $64\tau_B$ | Lattice | 2.00891 | 2.54642 | −0.53752 [−0.63563, −0.43940] |
| 70, $64\tau_B$ | Paired difference | 0.84898 | 0.12025 | **0.72873 [0.36876, 1.08870]** |

The offsite near-minus-far intervals contain zero at both settings. The positive paired differences describe how moving the matched anchors changes the near–far contrast. They should be distinguished from evidence for a positive offsite near–far excess in this limited set of layouts. The cold paired difference is positive for all 15 maps, and the warm one is positive for 14. [Per-layout data](results/series-summary/primary.csv) · [Map-level summaries](results/series-summary/primary_summary.csv)

## Events and sampling

The event detector operates on consecutive saved periodic Delaunay graphs, sampled every $\tau_B/9$. It tests isolated diagonal bond exchanges and validates the topology of the defective clusters using Burgers circuits. A birth produces a neutral connected four-site 5–7–5–7 cluster from four regular vertices. A split separates a neutral parent into two isolated opposite-Burgers-vector 5–7 units, and marks all six participants including the stationary partner. A split is sustained when both daughters can be tracked for at least nine sampled intervals, allowing validated glides and requiring orientation continuity. A wide sustained split also reaches a three-lattice-spacing separation during that follow-up. These are operational event definitions at the recorded frame rate. Multiple microscopic changes between frames, failure of a track, and long-range motion outside the footprint remain possible. The full graph, circuit and time-reversal rules are in [events.md](events.md), [events.py](src/events.py) and [event_motion.py](src/event_motion.py).

Counts below include events anywhere in the box and average complete trajectory records over maps. A single record spans $256\tau_B$. A birth followed immediately by its reverse is counted as a birth. At $\Gamma=85.47$, 1,176 of the mean 2,198 offsite births per map reverse at the next saved frame. At $\Gamma=70$, the corresponding numbers are 2,306.47 and 4,652.27. Event counts are distinct from the particle-site incidence rates saved in the footprint tables.

| $\Gamma$ | Event | Offsite mean | Lattice mean | Paired mean, 95% interval |
|---|---|---:|---:|---:|
| 85.47 | Birth | 2,198.00 | 1,577.40 | 620.60 [511.97, 729.23] |
| 85.47 | Split | 87.87 | 27.60 | 60.27 [45.35, 75.19] |
| 85.47 | Sustained split | 1.93 | 0.20 | 1.73 [0.40, 3.06] |
| 85.47 | Wide sustained split | 0.27 | 0.07 | 0.20 [−0.17, 0.57] |
| 70 | Birth | 4,652.27 | 4,136.87 | 515.40 [372.43, 658.37] |
| 70 | Split | 264.40 | 167.07 | 97.33 [71.68, 122.98] |
| 70 | Sustained split | 3.20 | 1.27 | 1.93 [0.48, 3.39] |
| 70 | Wide sustained split | 0.60 | 0.07 | 0.53 [0.12, 0.94] |

The totals of wide sustained splits across 15 trajectories are four offsite and one lattice at $\Gamma=85.47$, and nine offsite and one lattice at $\Gamma=70$. Counts alone do not identify how much motion a defect produces. [Cold counts](results/event-series-cold/counts_summary.csv) · [Warm counts](results/event-series-warm/counts_summary.csv)

## Additive event-window budgets

For an event definition, mark a particle when it participates in an event arriving inside the MSD window $(t,t+h]$. For sustained or wide sustained splits, the full $1\tau_B$ follow-up must finish by the window endpoint. The split halo instead marks each particle within two triangular spacings of any of the six split participants at the event frame. The birth-or-split footprint is the union of the participant marks for either event. Marking is by particle identity, and a particle is counted once per window even if several qualifying events occur.

For one placement and map, let $I$ indicate that a site–window is marked, and let $M_F=\langle z\rangle_F$ be that map's far-band MSD. Define

$$
E=\langle I(z-M_F)\rangle_N-\langle I(z-M_F)\rangle_F,\qquad
C=\langle (1-I)(z-M_F)\rangle_N-\langle (1-I)(z-M_F)\rangle_F.
$$

The angle brackets divide by **all** site–windows in the indicated band, so $E+C=M_N-M_F$ exactly. The pair difference obeys $\Delta E+\Delta C=\Delta(M_N-M_F)$. Centering makes the budget depend on the chosen far-band reference. The raw column instead gives $\Delta[\langle Iz\rangle_N-\langle Iz\rangle_F]$, which includes a contribution from unequal marked fractions. Neither column measures a causal intervention. Definitions overlap, and their rows must not be added.

For the offsite trajectories alone, these are the centered contributions to their measured near-minus-far MSD. Each row sums to the offsite total in the first table.

| $\Gamma$ | Marked footprint | Offsite $E$, 95% interval | Offsite $C$, 95% interval |
|---|---|---:|---:|
| 85.47 | Any split participants | 0.02401 [0.01747, 0.03054] | −0.05026 [−0.09850, −0.00203] |
| 85.47 | Sustained split participants | 0.00284 [0.00120, 0.00447] | −0.02909 [−0.08162, 0.02343] |
| 70 | Any split participants | 0.07367 [−0.06006, 0.20740] | 0.11754 [−0.15339, 0.38847] |
| 70 | Sustained split participants | 0.01188 [−0.00466, 0.02842] | 0.17933 [−0.17769, 0.53636] |

The following table gives the within-map offsite-minus-lattice differences of the same quantities. It also shows a spatially extended footprint and the union of birth and split participants.

| $\Gamma$ | Marked footprint | Paired $\Delta E$, 95% interval | Paired $\Delta C$, 95% interval | Paired raw contribution | Near windows marked, offsite / lattice |
|---|---|---:|---:|---:|---:|
| 85.47 | Any split participants | 0.02656 [0.02028, 0.03285] | 0.15846 [0.10605, 0.21087] | 0.10217 | 5.05% / 0.22% |
| 85.47 | Sustained split participants | 0.00294 [0.00134, 0.00454] | 0.18208 [0.12608, 0.23808] | 0.00788 | 0.30% / 0.00% |
| 85.47 | Any split halo | 0.04601 [0.02731, 0.06471] | 0.13901 [0.09702, 0.18099] | 0.32996 | 20.01% / 1.60% |
| 85.47 | Birth or split participants | 0.05570 [0.03430, 0.07709] | 0.12932 [0.09114, 0.16751] | 0.35486 | 33.37% / 14.13% |
| 70 | Any split participants | 0.12144 [−0.01289, 0.25578] | 0.60729 [0.34484, 0.86973] | 0.47829 | 23.72% / 7.80% |
| 70 | Sustained split participants | 0.01222 [−0.00416, 0.02860] | 0.71651 [0.36445, 1.06856] | 0.02705 | 0.64% / 0.09% |
| 70 | Any split halo | 0.36516 [0.06195, 0.66836] | 0.36357 [0.24951, 0.47763] | 1.06410 | 68.66% / 37.13% |
| 70 | Birth or split participants | 0.46265 [0.18641, 0.73890] | 0.26608 [0.14123, 0.39092] | 0.69522 | 87.99% / 78.79% |

In this specific centered accounting, the mean sustained-split participant contribution is 1.59% of the paired total at $\Gamma=85.47$ and 1.68% at $\Gamma=70$. A 20,000-resample whole-map paired bootstrap with seed 135350 gives [0.89%, 2.44%] and [−0.28%, 3.48%], respectively. These are ratios of mean paired contributions to mean paired totals. The combined birth-or-split footprint covers most warm near windows, so its large budget has limited temporal specificity. A long-range or delayed displacement triggered by an event can also lie outside its marked footprint and window. [Cold budgets](results/event-series-cold/footprints_summary.csv) · [Warm budgets](results/event-series-warm/footprints_summary.csv) · [Bootstrap ratios](results/event-series-check/proportions.csv)

For a temporal control, shift every particle's event marks by half the 2,304-frame record, circularly, without changing trajectories, identities or distance bands. The same follow-up cutoff is applied to each shifted mark. This preserves the identities' overall exposure counts but may compare different parts of a nonstationary record. The table gives paired differences of the centered budget for the real and shifted marks, and their paired difference with a 95% map-level interval.

| $\Gamma$ | Footprint | Real $\Delta E$ | Shifted $\Delta E$ | Real minus shifted, 95% interval |
|---|---|---:|---:|---:|
| 85.47 | Any split participants | 0.02656 | 0.01382 | 0.01274 [0.00339, 0.02210] |
| 85.47 | Any split halo | 0.04601 | 0.03481 | 0.01120 [−0.00653, 0.02892] |
| 85.47 | Birth or split participants | 0.05570 | 0.04164 | 0.01406 [0.00270, 0.02542] |
| 70 | Any split participants | 0.12144 | 0.14210 | −0.02066 [−0.08751, 0.04618] |
| 70 | Any split halo | 0.36516 | 0.43344 | −0.06829 [−0.15305, 0.01647] |
| 70 | Birth or split participants | 0.46265 | 0.52180 | −0.05915 [−0.09795, −0.02034] |

These exploratory comparisons show that larger defect incidence and broad event-associated windows accompany the matched anchor displacement. The direct sustained-split footprint is small in this accounting, while the extended footprint and the shifted control show that the window definition and persistent spatial or temporal heterogeneity matter. They cannot rule out an extended or delayed defect-mediated mechanism, and they do not distinguish it causally from strain relaxation or cooperative motion.

## Independent checks and data guide

The trajectory SHA-256 is recomputed for all 60 inputs. Every analysis signature also records the triangulation file and analysis-source hashes. The event count audit rereads 399,367 individual event rows across 60 trajectories, including reverse-next-frame and persistence classifications. It checks all 720 footprint rows against the independently stored primary MSD results, participation denominators, incidence denominators, centering and closure identities. The largest error after CSV rounding is $9.1\times10^{-10}$.

An independent window implementation explicitly searches the event tables and computes minimum-image distances to every pin. It reproduces all 11 classified-event footprints for both placements, both temperatures and seeds 135320 and 135330, with maximum error $4.92\times10^{-10}$. For seed 135320 at both placements and temperatures, a separate 3×3-tile Voronoi construction agrees at six frames per trajectory. On the first 384 frames of each, time reversal matches all 4,403 event identities and lifetimes and a set-based method matches 1,405 local edge swaps. These checks sample four of the 60 triangulation histories and do not prove completeness of the event definition. [Audit code](src/check_event_series.py) · [Aggregate checks](src/check_event_aggregates.py) · [Voronoi and reversal code](src/check_history.py) · [Audit outputs](results/event-series-check/)

The input root is `.private/runs/series/`. Each `{offsite,lattice}-SEED/` contains `spec.json`, and `T0/` and `T1/` contain `positions.npy`, `complete.json` and `triangulation.npz`. The complete and triangulation records bind the histories to trajectory hashes. These trajectories and histories are required to rerun the analysis. Output directories `results/event-series-{cold,warm}/layouts/START-SEED-TSTAGE/` contain event identities, counts, footprints and signatures for each trajectory. Their parent directories contain the aggregate CSVs and execution logs. Individual output rows may be written in a different order when workers finish in a different order.

From the `PC-1353` directory, using Python 3.10.15, NumPy 2.0.1 and SciPy 1.14.1:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=python3
mkdir -p results/event-series-cold results/event-series-warm results/event-series-check
nice -n 15 "$PY" -B src/event_series.py --out results/event-series-cold --stage 0 --workers 3
nice -n 15 "$PY" -B src/event_series.py --out results/event-series-warm --stage 1 --workers 3
"$PY" -B src/check_event_aggregates.py
"$PY" -B src/check_event_series.py .private/runs/series/offsite-135320/T0 \
  results/event-series-cold/layouts/offsite-135320-T0 --lag 16 \
  --out results/event-series-check/offsite-135320-T0.csv
nice -n 15 "$PY" -B src/check_history.py \
  .private/runs/series/offsite-135320/T0 .private/runs/series/lattice-135320/T0 \
  .private/runs/series/offsite-135320/T1 .private/runs/series/lattice-135320/T1 \
  --frames 384 --out results/event-series-check/history.json
```

The aggregate audit also requires `results/series-summary/primary.csv`, produced by the independent trajectory assessment in [disorder.py](src/disorder.py). Exact commands, the initial baseline replay, versions, timings and failures are in [event_series_log.md](event_series_log.md).
