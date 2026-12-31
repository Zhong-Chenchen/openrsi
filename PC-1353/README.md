# PC-1353 · Mobility around pinned dipolar colloids

**Partial result from paired dipolar-crystal simulations.** Chen Zhong, Wuhan University. Research with 6.3-astra (6.1-terra as subagent). [Official problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-001353/) · [Prior-work search](prior_work_20261231.json) · [Work log](log.md)

At Γ ≈ 85.47 and lag 16 Brownian times, moving seven pins off the assigned lattice sites increases the near-minus-far mobile MSD by **0.17499** across 15 matched layouts in the 16-restart experiment. This difference remains **0.15721** with the isolated 5–7 count fixed, falls to **0.07124** with total absolute coordination charge fixed, and reaches **0.00718** with the Delaunay graph frozen. Units are squared particle radii. The paired differences show that near-pin motion responds strongly to the allowed changes in connectivity. The offsite near-minus-far interval itself includes zero. The original experiment's absolute positive excess and its microscopic attribution remain open.

The complementary dense-grid analysis links 399,367 sampled topological events across 60 simulated histories to displacement windows. Direct participants in splits sustained for one Brownian time account for 1.59% of the paired cold contrast under the specified centering. Broader definitions cover more motion. [Four restrictions, derivation and limitations](paired_trajectory.md) · [Event accounting](event_series.md) · [Figure](results/paired-trajectory/contrasts.png)

## Fast offline check

Run from this directory with Python 3.10.15, NumPy 2.0.1 and SciPy 1.14.1. This expert-review problem has author verification code. The first command reproduces [check_output.txt](check_output.txt) from the included tables. The second rereads all individual sampled event records and checks the displacement budgets. The optional figure uses Matplotlib 3.8.4.

~~~sh
python3 -B src/review_pairs.py
python3 -B src/check_event_aggregates.py
env MPLCONFIGDIR=.private/mpl python3 -B src/plot_pairs.py
~~~

## Recovered baselines

The [source audit](baseline.md) gives the physical units, protocols, reading sensitivity and limitations. At lag 10 Brownian times, the near/far ratio digitized from the Letter's solid curve is 1.101. A second protocol reported by the same group gives 0.813 at that lag for a colder solid and different distance cuts. The simulation in the supplement shows clear enhancement at much longer lags. Curves from different conditions must be compared separately. See [paired readings](results/msd.csv), [cross-check](results/msd_encoding_check.csv), [simulation defect populations](results/pre_11.csv), [experimental defect fractions](results/epj_defects.csv) and [unit conversions](results/units.json).

## Reproduce the figure readings

Run from this directory with a single-threaded Python environment. Tested with Python 3.10.15, NumPy 2.0.1, Pillow 10.4.0, qpdf 10.6.3, and Poppler pdfimages 22.02.0. The following commands keep source PDFs and derived image caches local. A fresh download is optional if these PDFs have already been saved under the listed names. The [source manifest](sources.tsv) pins the specific versions. The scripts verify input PDF digests. If an archive updates a file, its encoding and object numbers may change.

~~~sh
mkdir -p .private/sources .private/tmp .private/mpl .cache
export TMPDIR="$PWD/.private/tmp" MPLCONFIGDIR="$PWD/.private/mpl" XDG_CACHE_HOME="$PWD/.cache"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python3 src/fetch_papers.py
python3 -B src/read_msd.py
python3 -B src/check_msd.py
python3 -B src/baseline.py
~~~

The numerical outputs can be redirected to a new directory using --out (a CSV filename for read_msd.py, its containing directory for the other scripts). No official checker is listed. The [log](log.md) records the chronology, negative results and changes in scope. Original third-party PDFs and movies are referenced by URL. Their contents are excluded from the repository.

## Spatial check on two published solid snapshots

The colder experimental plots expose a spatial confounder. At Γ=109.6 the mobile isolated-core fraction is 4/257 near the marked pins and 6/2334 far away. After splitting off the lower-left quadrant reported as distorted by the authors, the near fraction is lower in each part. This sign pattern survives independent rendering and bounded marker perturbations at a fixed guard, with sensitivity to the guard and spatial split. [Counts, derivation and limitations](spatial.md)

With SciPy 1.14.1 and the same private source directory, run the following from this directory.

~~~sh
python3 -B src/snapshots.py
python3 -B src/registered.py
python3 -B src/spatial_check.py
python3 -B src/raster_check.py
python3 -B src/location_bounds.py
~~~

## Reduced simulations

The model and implementation choices are in [baseline.md](baseline.md), the [lab log](log.md), and the [estimator derivation](estimators.md). These are newly generated, single-threaded Metropolis trajectories. With the environment above and g++ 10.5.0, build the native stepper and check it against the direct summation path. Both pilot and production runs write checkpointed, unwrapped positions under the private directory. Continue a stopped run by repeating its command with identical parameters. The kernel's source hash and the trajectory hash are recorded. The MT19937-64 integer sampler uses the build's C++ standard library. Use the same software versions for bitwise trajectory comparisons.

~~~sh
g++ -std=c++17 -O3 -fno-math-errno -ffp-contract=off -fPIC -shared -Wall -Wextra src/mc.cpp -o .cache/mc.so
nice -n 15 python3 -B src/validate_mc.py
nice -n 15 python3 -B src/simulate.py --out .private/runs/pilot-off --seed 135310 --start offsite --gamma 109.6 85.47008547008546 70 64 --equil 12000 --sweeps 9216 --stride 4
nice -n 15 python3 -B src/simulate.py --out .private/runs/pilot-lat --seed 135310 --start lattice --gamma 109.6 85.47008547008546 70 64 --equil 12000 --sweeps 9216 --stride 4
python3 -B src/assess.py .private/runs/pilot-off --out results/pilot-off
python3 -B src/assess.py .private/runs/pilot-lat --out results/pilot-lat
nice -n 15 python3 -B src/series.py --start offsite
nice -n 15 python3 -B src/series.py --start lattice
~~~

The independent series uses 15 disorder seeds 135320–135334. Each has seven pins among 1,400 particles. Pair the two placements by seed and keep the pilot 135310 separate. Each series command accepts --first and --count for subsets. Primary lags are $16\tau_B$ at $\Gamma=1/0.0117$ and $64\tau_B$ at $\Gamma=70$. This is a finite-box, short-warm-up study with a crystalline start. The original numerical protocol used a larger system and a freezing–melting cycle.

For the four pilot histories at these two couplings, use the following. The per-frame triangulation cache is tied to the original trajectory digest.

~~~sh
nice -n 15 python3 -B src/history.py .private/runs/pilot-off/T1 .private/runs/pilot-off/T2 .private/runs/pilot-lat/T1 .private/runs/pilot-lat/T2
nice -n 15 python3 -B src/joint.py .private/runs/pilot-off/T1 .private/runs/pilot-off/T2 .private/runs/pilot-lat/T1 .private/runs/pilot-lat/T2 --out results/joint_pilot.csv
~~~

The [transition analysis](events.md) checks separated cores by their Burgers circuits, verifies an independent Voronoi graph, and compares participant footprints with same-identity shifted time windows. The commands below use the saved histories above.

~~~sh
nice -n 15 python3 -B src/check_history.py .private/runs/pilot-off/T1 .private/runs/pilot-off/T2 .private/runs/pilot-lat/T1 .private/runs/pilot-lat/T2 --out results/check_history.json
nice -n 15 python3 -B src/event_motion.py .private/runs/pilot-off/T1 .private/runs/pilot-off/T2 .private/runs/pilot-lat/T1 .private/runs/pilot-lat/T2 --out results/pilot-events
~~~


## Full reconstruction from generated trajectories

After generating the pilot and series above, build the 60 histories and the matched dense-grid summaries. Force and defect tables are secondary audits of the same layouts and primary lags. They include per-origin records, equal-weight per-layout means and selection crossings.

~~~sh
python3 -B src/history.py .private/runs/series/*-1353??/T[01]
python3 -B src/disorder.py --out results/series-summary
python3 -B src/paired_trajectory.py
python3 -B src/unwrapped_audit.py .private/runs/series/*-1353?? --out results/paired-trajectory/unwrapped.json
python3 -B src/force_defects.py .private/runs/series/offsite-1353?? --out results/force-offsite
python3 -B src/force_summary.py results/force-offsite
python3 -B src/force_defects.py .private/runs/series/lattice-1353?? --out results/force-lattice
python3 -B src/force_summary.py results/force-lattice
python3 -B src/event_series.py --out results/event-series-cold --stage 0 --workers 3
python3 -B src/event_series.py --out results/event-series-warm --stage 1 --workers 3
python3 -B src/check_event_aggregates.py
~~~

The branch driver includes mc.cpp directly. The first commands create the dense pilot continuations used for cross-checking. Then build the restart driver and run the grids. The two sets of blocks partition the 16 origins. Run on Linux with the tested toolchain and a clean simulation cache. The original three-mode summaries and the fourth mode have separate verification files.

~~~sh
g++ -std=c++17 -O3 -fno-math-errno -ffp-contract=off -fPIC -shared -Wall -Wextra src/branch.cpp -o .cache/branch.so
python3 -B src/branch.py .private/runs/pilot-off/T1 --modes open --frames 16 --blocks 1 --out results/branch-open-pilot
python3 -B src/branch.py .private/runs/pilot-off/T1 .private/runs/pilot-off/T2 .private/runs/pilot-lat/T1 .private/runs/pilot-lat/T2 --modes frozen charge isolated --dense --out results/branch-pilot-filtered.csv
g++ -std=c++17 -O3 -fno-math-errno -ffp-contract=off -fPIC -shared -Wall -Wextra branch_study/branch_sparse.cpp -o branch_study/branch_sparse.so
python3 -B branch_study/run.py baseline --workers 4
python3 -B branch_study/run.py pilot --workers 2 --modes open isolated frozen charge
python3 -B branch_study/run.py pilot --workers 2 --modes open isolated frozen charge --remaining
python3 -B branch_study/run.py series --workers 4 --modes open isolated frozen charge
python3 -B branch_study/run.py series --workers 4 --modes open isolated frozen charge --remaining
python3 -B branch_study/summarize.py
python3 -B branch_study/summarize.py --full
python3 -B branch_study/verify.py
python3 -B branch_study/verify.py --charge-only
python3 -B src/review_pairs.py --extract
~~~

The open branch must reproduce the selected source frames exactly before filtered branches are interpreted. The frozen, charge and isolated modes apply symmetric endpoint filters to the ordinary Metropolis kernel. Their effects are kinetic sensitivity checks that also alter paths unrelated to a named dislocation.


The 15 offsite PRL rows are complete for both stages. Three generated mobility files, for seeds 135326, 135331 and 135333, omit the EPJ-bin rows because those rows were unavailable when their assessment was written. The primary PRL summary does not use those rows. Treat the per-run mobility files as incomplete for EPJ comparisons and use the logged PRL hashes and summary tables for the main estimate.

The force and defect definitions, units and limitations are in [force.md](force.md). The direct force is computed from the model pins and is zero in the far band by the cutoff.

## Attribution and reproducibility

Original text and derived results are licensed under CC BY 4.0. Original code is licensed under Apache-2.0. Third-party materials retain their source terms. See the [source manifest](sources.tsv) for the experimental publications. The event records and restart tables were generated by the simulations described above. Use `sha256sum -c SHA256SUMS` from this directory to check the public snapshot before running the analyses.
