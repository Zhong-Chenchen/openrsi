# Event-series analysis log

## 2026-12-31, local time UTC+08

Objective. Reproduce a saved near–far MSD baseline and link the existing trajectory histories to circuit-validated defect-event footprints, with equal-weight paired comparisons across all 15 series maps at both recorded temperatures. This run analyzes existing data and generates no new trajectories. It leaves the trajectory and triangulation inputs unchanged.

Environment. Working directory `PC-1353`. Interpreter `python3`, Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1. All Python commands used `-B` and

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=python3
```

The two batch analyses each used three `nice -n 15` worker processes. Other checks ran with one process. Inputs are the 60 cached records under `.private/runs/series`, totaling approximately 3.0 GiB. The layout seeds are 135320–135334. Stage T0 has $\Gamma=85.47008547008546$ and lag 16 calibrated Brownian times, and T1 has $\Gamma=70$ and lag 64. Stage T1 follows T0. Each has 2,304 saved frames at stride four Monte Carlo sweeps, and $\tau_B=36$ sweeps by dilute calibration.

### Baseline replay

First, before the event batches, independently recomputed the near and far origin-window MSD from offsite seed 135320, using explicit minimum-image distances to each of the seven pins and checking the trajectory data SHA-256. Compared each value against the pre-existing `results/series/offsite-135320/mobility.csv` PRL origin row with absolute tolerance $10^{-8}$.

```sh
"$PY" -B -c 'import sys,json; from pathlib import Path; sys.path.insert(0,"src"); from disorder import check_segment,read_rows; root=Path(".private/runs/series/offsite-135320"); spec=json.loads((root/"spec.json").read_text()); rows=read_rows(Path("results/series/offsite-135320/mobility.csv"));
for stage,lag in [(0,16),(1,64)]:
 f=root/f"T{stage}"; rec=json.loads((f/"complete.json").read_text()); m=check_segment(f,lag,rec,spec["pins"]); reference=next(r for r in rows if int(r["stage"])==stage and r["bins"]=="PRL" and int(r["tau"])==lag and r["label"]=="origin"); print(stage,lag,"recomputed",m["near"],m["far"],m["excess"],"reference",reference["near"],reference["far"],reference["excess"]); assert all(abs(m[k]-float(reference[k]))<1e-8 for k in ("near","far","excess"))'
```

Observed output.

```text
0 16 recomputed 1.560578853189422 1.6588321897940712 -0.09825333660464919 reference 1.560578853 1.65883219 -0.0982533366
1 64 recomputed 2.51969590632779 2.503692613941514 0.01600329238627607 reference 2.519695906 2.503692614 0.01600329239
```

### Event batches

Added `src/event_series.py` as a checkpointed driver around the existing `event_motion.analyze`. It redirects the detailed event tables to the results directory. Each completed record has a signature with the recomputed position-data digest, cached triangulation-file digest and input-code digests. A resumed run verifies the signature before using the saved per-layout results. The definitions in `events.py`, `event_motion.py` and `events.md` were unchanged.

```sh
mkdir -p results/event-series-cold results/event-series-warm results/event-series-check
nice -n 15 "$PY" -B src/event_series.py --out results/event-series-cold --stage 0 --workers 3 > results/event-series-cold/run.log 2>&1
nice -n 15 "$PY" -B src/event_series.py --out results/event-series-warm --stage 1 --workers 3 > results/event-series-warm/run.log 2>&1
```

The cold log ran from about 22:03:51 to 22:05:10, the warm log from 22:06:24 to 22:08:06. Both processes exited 0. Each output directory contains 30 completed per-layout signatures, 30 count records, 360 footprint records and map-level summaries. The event rows record the event frame, type, participant IDs, daughter identities, tracking span, maximum separation and censoring flag.

The paired cold near–far difference is 0.1850201062, with map-level 95% $t$ interval [0.1285605683, 0.2414796440]. The sustained-split participant centered contribution is 0.002941037862 [0.001342200771, 0.004539874952] and its complement is 0.1820790683 [0.1260753177, 0.2380828189]. The corresponding warm total is 0.7287279682 [0.3687565093, 1.088699427], with sustained-split participant contribution 0.01222160718 [−0.004157428968, 0.02860064332] and complement 0.716506361 [0.3644526115, 1.06856011]. Units are squared particle radii. Both contributions are explicitly defined and discussed in [event_series.md](event_series.md).

### Topological checks

Independently constructed 3×3 periodic Voronoi graphs at six frames for the first paired layout at both stages. The same check compares graph categories, 83 local least-squares fits per frame, circuit rotations, Python-set edge swaps in the first 79 intervals and time reversal on the first 384 frames.

```sh
nice -n 15 "$PY" -B src/check_history.py \
  .private/runs/series/offsite-135320/T0 .private/runs/series/lattice-135320/T0 \
  .private/runs/series/offsite-135320/T1 .private/runs/series/lattice-135320/T1 \
  --frames 384 --out results/event-series-check/history.json > results/event-series-check/history.log 2>&1
```

Exit 0. All 4,403 reversed events and 1,405 independently checked swaps agree. Maximum circuit-rotation and local-fit discrepancies are $1.40\times10^{-15}$ and $3.56\times10^{-15}$. The log and JSON preserve the per-trajectory counts.

### Independent event-window and full-output checks

Added `src/check_event_series.py` to reconstruct event masks by searching individual event records for qualifying origin windows and using direct minimum-image distances to each pin. It does not call the production cumulative-mask or periodic-tree methods. Ran it separately on both placements, both stages and two layout seeds, using lag 16 for T0 and lag 64 for T1. The following loop lists the same eight parameter combinations as the individual invocations.

```sh
for seed in 135320 135330; do
  for start in offsite lattice; do
    nice -n 15 "$PY" -B src/check_event_series.py \
      ".private/runs/series/$start-$seed/T0" \
      "results/event-series-cold/layouts/$start-$seed-T0" --lag 16 \
      --out "results/event-series-check/$start-$seed-T0.csv"
    nice -n 15 "$PY" -B src/check_event_series.py \
      ".private/runs/series/$start-$seed/T1" \
      "results/event-series-warm/layouts/$start-$seed-T1" --lag 64 \
      --out "results/event-series-check/$start-$seed-T1.csv"
  done
done
```

All eight processes exited 0. Each compares 11 event definitions. The largest error is $4.912\times10^{-10}$, consistent with the written CSV precision.

Added `src/check_event_aggregates.py` to reread every event record and compare each budget with the prior independent primary MSD assessment, the exact category identities, participant counts and incidence denominators. It uses 20,000 complete-map bootstrap resamples at seed 135350 for ratios of paired means.

```sh
"$PY" -B src/check_event_aggregates.py > results/event-series-check/aggregate.log 2>&1
```

Exit 0. The audit covered 60 event censuses, 399,367 classified-event rows and 720 footprint budgets. The greatest closure discrepancy from rounded CSV fields was $9.01\times10^{-10}$. No trajectory-to-baseline excess discrepancy appeared at the stored precision. The ratio and bootstrap files, audit JSON and full output are in `results/event-series-check/`.

### Final consistency check

Compared the analysis-source hashes in all 60 signature files with the current sources and verified that every checkpoint has its event, count and footprint tables. Also checked every relative Markdown link in `event_series.md` and this log. All signatures and links matched. The main driver SHA-256 is `fffd0618d1d19f9d3ccc3409e2e8293d60805c43230db088ec0bd18184cbc9e8`.

### Failures and limits

An initial broad `find .. -name AGENTS.md` search was interrupted after ten seconds because it traversed a much larger directory tree than needed. It did not modify any inputs. All scientific analysis and verification commands listed above exited successfully. The event census and time-shift comparisons are observational and depend on finite-frame operational definitions. Wide and sustained events are rare, the placement control changes distance-band membership, and the sampled finite-box trajectories do not establish the original experimental mechanism.
