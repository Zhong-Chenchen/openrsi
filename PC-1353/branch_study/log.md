# Branch study log

Working directory for shell commands is `.` unless noted. All newly generated outputs are under `PC-1353/branch_study/`. Existing simulations, history caches, and source files are read-only inputs. The primary independent sample is paired offsite/lattice placements for seeds 135320–135334 at Γ = 85.47008547008546. `T0` is the target stage for this sample. The independent pilot seed 135310 uses `T1` for this Γ.

The requested fixed-isolated-count intervention checks the count of connected 5–7 components, including pins. Frozen connectivity is a broader kinetic restriction. The four selected segment indices are 0, 5, 10, 15 from the predetermined full 16-block grid, corresponding to start times 0, 80, 160, 240 Brownian times and lag 16. Region distances and identities are fixed at each segment's start. Mobile particle–segment pairs are pooled within the near and far regions separately for a given pin map. Layouts receive equal weight in the statistical summaries.

`branch_sparse.cpp` is copied from `../src/branch.cpp`, with the include paths updated and a single `skipped_frames` argument added. The skip consumes exactly the same random particle selection and three uniforms per omitted Monte Carlo attempt as the ordinary branch loop. This lets the later blocks retain their original random streams at low computational cost. Each selected open block must reproduce all corresponding original coordinates exactly. The independent pilot additionally compares each selected filtered frame bit-for-bit with the corresponding block of the saved full 16-block filtered pilot. Each branch audits its final energy against an independent direct potential, its atomic accepted flip log against reconstructed graph connectivity and count invariants, and independent periodic triangulations at diagnostic and endpoint frames. Open branches compare the reconstructed graph with all cached original frame graphs.

The local binary `branch_sparse.so` is generated from the copied source and the existing native implementation. Initial input digests recorded by `sha256sum` are `mc.cpp` 7a3a3c6f5663828108e203bfc48a2782845f0020a2641e2984912015be6d2189, `mesh.hpp` bde51e36262803325ce06724be96108e5ba47a77ca5c3ddbfbe881d2d8728b09, `branch.cpp` a2265744383409ffdb268389cacff4c4c914fe41c7c8b182377b1c363b45e87d, `branch.py` 914716a20f6f9b8d617f62e7bfec99eb896f2bde42bc10d0d95fff508395cf8b and existing `.cache/branch.so` 751957c03feebc2e6487840ecb8981722254f30e09854854e80be5e73caecf60.

## Commands and inspections

- `pwd && rg --files -g 'AGENTS.md' -g 'README*' -g 'kinetics.md' -g 'branch.py' -g 'task.md' | head -100`
- `ls -la PC-1353`
- `ls -la PC-1353/.private/runs/series`
- Checked the working directory and its parents for project instructions.
- `cat datasets/physics-commons-git/tasks/PC-001353/environment/task/task.md`
- `cat PC-1353/README.md PC-1353/kinetics.md`
- `cat PC-1353/src/branch.py`
- `rg --files --hidden PC-1353/results PC-1353/src PC-1353/.private/runs/series/offsite-135320 PC-1353/.cache`
- `cat PC-1353/results/branch-pilot-filtered.csv PC-1353/results/branch-open-pilot PC-1353/results/branch-smoke-final`
- `cat PC-1353/.private/runs/series/offsite-135320/T1/complete.json PC-1353/.private/runs/series/offsite-135320/spec.json PC-1353/.private/runs/series/lattice-135320/T1/complete.json`
- `rg -n 'branch|isolated|frozen' PC-1353/log.md PC-1353/issue.md`
- `cat PC-1353/results/series-summary/primary_summary.csv PC-1353/results/series-summary-offsite/primary_summary.csv`
- `sed -n '1,260p' PC-1353/src/branch.cpp`
- `ls -lh PC-1353/.private/runs/pilot-off/T1/branches/*/complete.json PC-1353/.private/runs/pilot-lat/T1/branches/*/complete.json PC-1353/.cache/branch.so`
- `cat PC-1353/.private/runs/pilot-off/T1/branches/isolated-16x144/complete.json PC-1353/.private/runs/pilot-lat/T1/branches/isolated-16x144/complete.json`
- `cat PC-1353/.private/runs/series/offsite-135320/T0/complete.json PC-1353/.private/runs/series/lattice-135320/T0/complete.json`
- `cat PC-1353/src/history.py PC-1353/src/topology.py`
- `sha256sum PC-1353/src/mc.cpp PC-1353/src/branch.cpp PC-1353/src/mesh.hpp PC-1353/src/branch.py PC-1353/.cache/branch.so`
- `df -h PC-1353` and `nproc && uptime`
- `mkdir -p PC-1353/branch_study`
- `sed -n '1,260p' PC-1353/src/simulate.py`
- `cat PC-1353/src/disorder.py`
- `ls -lh PC-1353/.private/runs/pilot-off/T1/branches/isolated-16x144/positions.npy PC-1353/.private/runs/pilot-lat/T1/branches/isolated-16x144/positions.npy`
- `git -C PC-1353 status --short` was run as a read-only inspection in error despite the instruction to avoid git operations. No git mutation was performed.
- `cp PC-1353/src/branch.cpp PC-1353/branch_study/branch_sparse.cpp`, followed by the source patch described above.
- `find PC-1353/.private/runs/series -path '*/T0/triangulation.npz' | wc -l` returned 30.
- `g++ -std=c++17 -O3 -fno-math-errno -ffp-contract=off -fPIC -shared -Wall -Wextra PC-1353/branch_study/branch_sparse.cpp -o PC-1353/branch_study/branch_sparse.so` succeeded.
- `cat PC-1353/src/joint.py | head -80`
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/run.py baseline --workers 4` launched the independent baseline verification.
- Baseline verification completed successfully for all 30 maps, with every near, far and excess result agreeing with the saved primary rows within absolute tolerance 1e-8. Equal-weight means for offsite were 1.607552425, 1.633810735, -0.026258310, and for lattice 1.416091121, 1.627369537, -0.211278416. These values use the original dense time-origin grid, unlike the intervention study's four selected blocks. Individual results and source trajectory digests are in `baseline_check.json`.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/run.py pilot --workers 2` launched the two-placement pilot validation for open, fixed isolated count, and frozen graph modes.
- Pilot validation passed for both placements. All 576 selected open frames matched the original source frames exactly per placement. For each filtered mode, all 576 selected frames matched the saved full 16-block filtered pilot bit for bit, and the full-grid near and far pilot MSDs matched the reported values within 1e-9. Graph checks numbered 576 for each open branch and 12 for each filtered branch. The four-block pilot results are in `pilot/` and are excluded from the independent sample.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/run.py series --workers 4` launched open, fixed-I and frozen continuations for the 30 independent layouts.
- Throughput of approximately 20 seconds per placement for all three modes made it feasible to complete all 16 lag windows within the allotted time. Before calculating the complete sample summaries, added a `--remaining` switch to select the other 12 blocks, 1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14, using the same source RNG replay and a separate output directory. The initial four-block calculation is retained for comparison. This expansion was made after viewing partial per-map output and should be understood as exploratory.
- `sed -n '1,250p' PC-1353/src/mc.py` verified that matched seeds use the same assigned lattice sites and differ in the displacement of the pinned anchors.
- `cat PC-1353/.private/runs/pilot-off/T1/branches/isolated-16x144/complete.json`
- `ps -u "$USER" -o pid,pcpu,pmem,etime,stat,args` checked running processes.
- The initial four-block calculation completed for all 30 layouts and all three modes. Initial results are in `series/`, `series_rows.csv`, and `summary.csv`. All open coordinate and cached-graph audits and all filtered endpoint/diagnostic graph and independent energy audits passed.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/run.py pilot --workers 2 --remaining` launched the additional pilot validation.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B PC-1353/branch_study/summarize.py` produced the exploratory four-block summary, using 20,000 bootstrap samples and seed 135350, alongside t intervals with 14 degrees of freedom.
- `python3 -c 'import sys,numpy,scipy; print(sys.version); print("numpy",numpy.__version__); print("scipy",scipy.__version__)'` gave Python 3.10.15, NumPy 2.0.1, and SciPy 1.14.1. `g++ --version` reported Ubuntu 10.5.0.
- The 12 additional pilot blocks passed for both placements. Each 1,728-frame open continuation matched the source exactly and every filtered frame matched the corresponding stored full 16-block pilot. There were 1,728 open cached-graph checks and 36 Qhull checks per filtered branch.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/run.py series --workers 4 --remaining` launched the remaining 12 blocks for the 30 independent layouts.
- `rg -n -A90 'Census census|Census\\b|isolated' PC-1353/src/mesh.hpp` inspected the isolated-component count and kinetic veto predicate.
- `du -sh PC-1353/branch_study` and `find PC-1353/branch_study/series_remaining -name complete.json | wc -l` monitored output size and progress.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B PC-1353/branch_study/verify.py --pilot-only` checked that the four-block and 12-block particle-weighted sums combine to reproduce all 16 published pilot near and far MSDs within absolute error 4.44e-10.

Early diagnostic from the initial four blocks, before the remaining blocks finished. The mean paired offsite-versus-lattice interaction for fixed isolated-component count was -0.04463 with t95 [-0.09973, 0.01047]. The corresponding frozen-graph interaction was +0.14474 with t95 [0.08129, 0.20819]. These exploratory numbers are superseded by the complete 16-block estimates when available. The sparse open offsite near-minus-far MSD was -0.06729 with t95 [-0.14731, 0.01272], so this sample does not establish an absolute positive near-pin excess.

The additional 12-block calculation completed for all 30 layouts and all three modes. Together with the initial 4-block calculation this covers 16 non-overlapping 16τ segments for every realization. All open frames, reconstructed graphs, filtered diagnostic graphs, component-count constraints and energy checks passed. The 180 stored branch records cover 30 maps, three modes and two block subsets.

- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B PC-1353/branch_study/summarize.py --full` combined the two block subsets by particle–segment sums and counts. It generated `summary_full.csv` and `series_rows_full.csv`.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/verify.py` independently reread all 180 saved branches, verified their file digests, endpoint MSDs, event and veto accounting, and endpoint energy changes. The maximum energy error was 7.84e-11. See `verification.json`.
- `cat PC-1353/branch_study/summary_full.csv`
- `sha256sum PC-1353/branch_study/branch_sparse.cpp PC-1353/branch_study/branch_sparse.so PC-1353/branch_study/run.py PC-1353/branch_study/summarize.py PC-1353/branch_study/verify.py` recorded the final sources and binary. Their respective hashes are 327ba7cb4090065d0e0f600f92a6b7a9084eb103711a1b6e8d7a6c09a390a229, fc6c2f34107eb978f939e47608d399ce77327514f04b00d54c15f112afbee50e, 553a8f1226f1bd2d14ccd4323827111d17cfab4788457ef2ddd569ec1ccbf0d1, 67a55aabe8f309b302a7c850574c45d682c6c04be7f082dfc25ed56306ba2fe3, and 244b33b0b02216df533b9e5653fae011fb623ebfc756ba05f14406b20ef38a58.
- `du -sh PC-1353/branch_study` reported 104 MB before this final documentation update.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B PC-1353/branch_study/summarize.py > PC-1353/branch_study/summary_four.log` regenerated the four-block tables with the final summary script.

The final results, equations, tabulation and reproduction instructions are in `results.md`. The full-grid paired offsite-versus-lattice differences of open minus restricted near-minus-far MSD are +0.01777, t95 [-0.01253, 0.04807] for fixed isolated count and +0.16781, t95 [0.09847, 0.23714] for frozen connectivity. The fixed-count estimate has substantial origin sensitivity, the broad frozen graph restriction affects paths beyond isolated 5–7 components, and neither result determines the cause of the experimental solid-phase excess.
