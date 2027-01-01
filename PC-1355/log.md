# Work log

All times UTC. The records describe actions and observations, not private reasoning.

## 2026-12-31 18:16–18:23

Read `research/submission-refresh/round5/join.txt`, `pc-1355.html`, `issues-1355.json`, `screen.json`, `available.json`, and `solution.yml`. The corresponding task package under `datasets/physics-commons-git/tasks/PC-001355` says expert verification and no checker. The problem and requested parameters are transcribed in README.md. The cached prior search found no literal issue match. The search hit numbered 1355 is a review of a different problem. Preserved a local session, told the human to keep it and provided the optional Discord invite.

Opened the original arXiv:2307.09327v2 PDF with `curl -q -fL --max-time 60 https://arxiv.org/pdf/2307.09327 -o /tmp/pc1355-paper.pdf` then `pdftotext -layout`. The first sandboxed `curl` failed with DNS resolution error 6, then the read-only download succeeded with an approved escalation. Opened the 2024 follow-up arXiv:2411.15654v1 as the local text copied by the prior research session. Read the paper rather than inferring its methods from the abstract. It studies cooperative string-like particle motions, reports the same density and long simulation scale, and does not settle larger-box grain-boundary fractions. Reference [1] uses N=4356, 3.5% pins, 8–10 pin maps, MD step 0.005 and 2e7 MD steps, Gamma^-1=0.0145 for RP and 0.0187 for CP from order susceptibilities. The paper highlights extended defect bunches and proposes larger-system grain-boundary analysis as future work.

Created this independent repository. A Gaussian-core Metropolis code was written from scratch after reading the distinct-model local PC-1353 sampler. It uses a shifted finite cutoff r=4, rectangular periodic linked cells, random-scan symmetric proposals, and conserved pin positions. Further run parameters and records follow.

## 2026-12-31 18:22 UTC · Probe and baseline launch

Probed 4356-particle boxes using seeds 135500 and 135501 with 400 sweeps per stage. At low and near temperature the acceptance was 0.335–0.340. The maximum energy-change reconciliation error was below 4e-12, using an independent `scipy.spatial.cKDTree` sum at both endpoints. A 400-sweep stage took about 4.4–4.7 s with two concurrent workers. These short pilots are diagnostics, not evidence of equilibration.

At 18:23 UTC launched four baseline jobs, the first two pin seeds 135510–135511 at the published N=4356. Commands use `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 $HOME/.conda/envs/swift/bin/python -B src/simulate.py`. CP uses `--out data/base-cp-SEED --seed SEED --side 66 --protocol commensurate --near 0.0182 --equil 4000 --production 4000 --frames 8 --blocks 4`. RP uses `--out data/base-rp-SEED --seed SEED --side 66 --protocol random --near 0.0140 --fluid-sweeps 4000 --cool-sweeps 2000 --equil 4000 --production 4000 --frames 8 --blocks 4`. The recorded relative temperature 0.0056 is the low-T condition. Output logs are in results/ and all saved coordinates are in data/.

## 2026-12-31 18:25 UTC · Independent checks and alternative start

`env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 $HOME/.conda/envs/swift/bin/python -B src/check.py > results/check-first.log 2>&1` completed successfully. Against an independently assembled 3x3 full-tile SciPy Delaunay triangulation, all directed bonds matched for four 4356-site probe snapshots and after translating all positions through periodic boundaries. Every graph had 6N directed bonds. Direct all-pairs and independent tree energies agreed to 3.6e-15 in a 256-particle check. Synthetic same-sign triplets with orientation jumps were detected, alternating-sign and small-jump controls rejected. These tests validate implementation and boundary conventions, not physical equilibration or classification error.

Short 400-sweep probe values. CP low mean psi6 0.940, psiT 0.936 and zero non-sixfold sites. RP low mean psi6 0.128, psiT 0.028 and 15.9% non-sixfold sites. The latter is much more disordered than the paper's low-temperature example and short-time fluid quench has not reproduced the low-T ordered baseline. It cannot be presented as equilibrium evidence. Added an optional initial state that holds exactly the same high-temperature pin positions fixed, assigns distinct ideal sites to them by minimum squared periodic distance, and initializes remaining mobile particles on the unused triangular lattice. The original simulation file was preserved as `src/simulate_liquid.py`; completed and running baseline jobs retain its content hash. This tests preparation dependence and is not a replacement for the published cooling dynamics.

## 2026-12-31 18:28 UTC · Baseline and size study

The main N=4356, 4000+4000-sweep measurements completed. CP low-T psi6 averages 0.9408 and 0.9419, with no non-sixfold sites. The two fluid-cooled RP maps average 0.2397 and 0.2521 for psi6 and have 6.9% non-sixfold sites. Figure 2 of Jami et al. shows approximately 0.75 for RP psi6 at Gamma^-1=0.0056. Thus the fluid-cooled baseline has not reached the reported state, and its measurements must not be called an equilibrium reproduction. The 2000+2000 sweep implanted probe instead gives psi6=0.7650 and psiT=0.4709 with 4.24% non-sixfold sites. This qualitative agreement in one observable selected the implanted preparation for exploration, not a confirmation of equilibration. The alternative start is explicitly reported as a protocol choice and checked against the unimplanted sample with the same pins.

Started size 96^2=9216 runs for CP and the implanted RP protocol, seed 135530. CP command uses `src/simulate.py --out data/large-cp-135530 --seed 135530 --side 96 --protocol commensurate --near 0.0182 --equil 4000 --production 4000 --frames 8 --blocks 4`. RP uses `--out data/large-rp-135530 --seed 135530 --side 96 --protocol random --initial implanted --fluid-sweeps 4000 --cool 0.01 --cool-sweeps 2000 --near 0.0140 --equil 4000 --production 4000 --frames 8 --blocks 4`.

Started two implanted N=4356 repetitions for the same map seeds 135510–135511, so their frozen coordinates can be exactly compared with the original fluid-cooled maps. Commands use `--out data/matched-rp-SEED --seed SEED --side 66 --protocol random --initial implanted --fluid-sweeps 4000 --cool 0.01 --cool-sweeps 2000 --near 0.0140 --equil 4000 --production 4000 --frames 8 --blocks 4`. Started `sh src/small_suite.sh`, which runs seeds 135530–135532, N=1024, the same CP and implanted-RP conditions, and saves output to results/. This is a finite-sweep numerical exploration at matched temperatures, not a thermodynamic-limit or causal result.

## 2026-12-31 18:30–18:31 UTC · Known-angle bicrystal control

Built a periodic two-grain triangular configuration with each grain rotated by ±atan[1/(5 sqrt(3))] = ±6.5867756 degrees and a y period of 4 sqrt(19) a. The two straight interfaces are at x=0 (periodic) and x=15a. Points closer than 0.7a across the joins were thinned and reproducible jitter of standard deviation 1e-5 a removed Delaunay degeneracies. This is a geometric control, not a relaxed Gaussian-core equilibrium configuration. Ran `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 $HOME/.conda/envs/swift/bin/python -B src/bicrystal.py > results/bicrystal.log 2>&1`.

At offsets 0–0.6a the two domains' measured misorientation is 13.17355 degrees; all 16 non-sixfold sites form eight adjacent 5–7 pairs, and the largest direct defect graph component contains only two sites. Thus a connected-defect-component threshold of six identifies no grain-boundary defects even in this explicit bicrystal. For offset 0.8a, all 22 non-sixfold sites form 11 pairs and the same connected-component result holds. The 2.15a same-sign array-link cutoff also detects none in all five constructions. It was originally obtained in Jami et al. for the different task of separating bound and unbound opposite-sign dislocation pairs and is not a universal grain-boundary spacing.

The previously used criterion with 30-degree pair-normal agreement and 2.15a gap was therefore inadequately sensitive. Changed the exploratory default to 60 degrees and 5.6a after this control. It captures 37.5%, 50%, 87.5%, 100%, and 36.36% of the bicrystal defects across offsets 0, 0.2, 0.4, 0.6, and 0.8 respectively. The change is calibration on five related controls, not an independently validated false-negative rate. Retain the full gap sensitivity and explicitly label the output a proxy, since true boundary fractions remain unknown. Undefined fractions for a snapshot with no defects are now represented by NaN rather than zero.

## 2026-12-31 18:33 UTC · Matched disorders and upper temperature

The two N=4356 random-pin preparations have identical pin coordinates across the fluid-cooled and implanted starts, verified by `numpy.array_equal` for all 152 pinned positions in each of seeds 135510 and 135511. The implanted path uses the same 4000-sweep high-temperature fluid to generate the pin map and 2000 sweeps at Gamma^-1=0.01, followed by low and near stages. The fluid path instead cools for 2000 sweeps each at 0.05, 0.02 and 0.01. This is a preparation-and-cooling comparison at fixed pins, not an isolated intervention on one parameter.

Started `sh src/medium_high_suite.sh`, which evolves the already completed N=4356 CP and implanted RP histories for 4000 warm-up plus 4000 measurement sweeps with eight frames. Gamma^-1 is 0.0210 for CP and 0.0162 for RP, values beyond their respective N=4356 transition estimates in the source paper. The stages are conditional on the preceding thermal histories and use independent seeds 235510 and 235511. Started `sh src/large_suite.sh 135531` and `sh src/large_suite.sh 135532` in two workers. Each runs both protocols at N=9216 with the same schedule as seed 135530. The 2024 follow-up arXiv:2411.15654 was opened and its N=4096 trajectories, long equilibration and slow cooperative motion noted. The 2024 arXiv:2409.08679 was opened and concerns a three-dimensional nucleation problem, so is not evidence for the present two-dimensional scaling question.

## 2026-12-31 18:34–18:35 UTC · Matched-history result and expanded tests

`src/analyze.py` and `src/summarize.py` produced `results/medium.csv` and `results/medium-{maps,summary}.csv` using gap 5.6a, orientation threshold 3 degrees and 60-degree normal agreement. For the two matched RP pin maps at N=4356, the average low-T psi6 is 0.2459 ± 0.0062 across the two fluid-cooled maps and 0.7645 ± 0.0050 across the implanted maps, where the errors are standard errors over maps. Their non-sixfold fractions are 0.0695 and 0.0400, while the corresponding proxy fractions of defective sites are 0.2642 ± 0.0096 and 0.0417 ± 0.0018. The standard errors do not capture preparation bias or autocorrelation. This contrast, at exactly the same fixed pin sites, is evidence of strong finite-history dependence, not a difference in the equilibrium phases. The implanted preparation was selected after seeing the short probe and has not been independently validated against the full paper protocol.

Expanded the independent check to compare the eight matched 5–7 pairs in the bicrystal to a full nine-tile triangulation and to compare the dislocation matching cardinality with SciPy's separate maximum-bipartite-matching algorithm for probe frames. The first expanded run failed its synthetic alternating-chain assertion because the longer gap legitimately links the first and third same-signed members; fixed the test to require that no component reaches the three-dislocation threshold. The subsequent `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 $HOME/.conda/envs/swift/bin/python -B src/check.py > results/check-expanded.log 2>&1` passed. A larger gap can connect geometrically unrelated defects, so proxy error must be assessed on more physically relaxed controls.

## 2026-12-31 18:36 UTC · Newer literature

Opened Crossref metadata and abstract at `https://api.crossref.org/works/10.1002/ctpp.70128` with an approved read-only curl. Saikat Dutta, Prashanti Jami, Pinaki Chaudhuri, Chandan Dasgupta, and Amit Ghosal, “Enigma of Two-Dimensional Melting in Disordered Environment,” *Contributions to Plasma Physics*, first published 14 April 2026, DOI 10.1002/ctpp.70128, reports the same two pinning protocols and slow cooperative dynamics. The abstract does not establish a grain-boundary size-scaling solution. A direct request for its Wiley PDF returned HTTP 403, so only its actual metadata and abstract were inspected, not its full text. The article's publisher metadata says underlying data are available by request. The 2024 follow-up full arXiv HTML was also opened and its 4356-particle pinned studies do not supply the requested larger-system comparison.

## 2026-12-31 18:36–18:37 UTC · Above-transition extension

The six N=1024 runs and both N=9216 runs with seed 135530 completed. Started `sh src/small_high_suite.sh` to extend all six small histories to Gamma^-1=0.0210 (CP) or 0.0162 (RP), using 4000 warm-up and 4000 production sweeps with eight snapshots. Also started two independent extension processes on `data/large-cp-135530` and `data/large-rp-135530` using `src/extend.py`, the same temperatures and lengths, and seed 235530. This extends earlier recorded near-temperature states, and therefore preserves thermal history and pin positions.

## 2026-12-31 18:40 UTC · Longer thermal histories

The initial three-temperature summaries are in `results/study-pre-summary.csv`, grouped by map with the two gap criteria. At N=4356 the implanted CP samples have mean ψ6=0.7631 at Γ⁻¹=0.0210 even though that temperature is above the 0.0187 susceptibility peak reported in Jami et al. The implanted RP ψ6=0.6176 at Γ⁻¹=0.0162 is also much higher than the paper's liquid-like example. These are finite-history measurements and do not establish the phase. Started a 40000-sweep continuation at each of these two above-transition conditions, 20 saved frames spaced 2000 sweeps, for CP and RP seed 135510. Commands are `src/age.py data/base-cp-135510 --seed 335510 --sweeps 40000 --frames 20` and `src/age.py data/matched-rp-135510 --seed 335510 --sweeps 40000 --frames 20`, with the standard single-thread environment. Independent disorder replication of these long continuations has not been done.

## 2026-12-31 18:42 UTC · Independent Monte Carlo kernel

`src/check_sampler.py` compiled a separate direct all-pairs C++ Metropolis implementation and replayed the same proposals from a perturbed 256-particle triangular state with nine pinned particles at Γ⁻¹=0.0056, 0.014 and 0.2. All three runs generated 9880 proposals, with 3782, 3459 and 5107 accepted respectively. Every saved position agreed exactly between the independently implemented direct and linked-cell kernels, and the largest cumulative energy increment discrepancy was 1.1e-14. Output is `results/sampler-audit.log`. This tests accepted and rejected moves as well as linked-cell crossings on those trajectories. Independent data auditing covered 17 completed runs and 118 original and high stages, with maximum recomputed energy residual 1.13e-10 and both matched pin maps exactly equal.

## 2026-12-31 18:43 UTC · Replay and paired differences

Reran the original 400-sweep random-pin pilot using the current `src/simulate.py` into a temporary directory. Initial coordinates and all saved snapshots agreed exactly in each of fluid, three cooling stages, low warm-up, low acquisition, near warm-up and near acquisition. The 152-element pin map also matched exactly. The old source is retained as `src/simulate_liquid.py`. This outcome shows that adding the optional implanted initial condition did not change the default fluid history for this seed and environment.

At Γ⁻¹=0.0056, the implanted-minus-fluid ψ6 differences for the two matched disorder maps are 0.5197622 and 0.5173847, giving 0.5185734 ± 0.0011888 as a paired-map mean ± SEM. The analogous proxy differences are −0.2147254 and −0.2303704, giving −0.2225479 ± 0.0078225. At Γ⁻¹=0.014, implanted RP results give 0.00000 of defects under the 2.15a linking distance and 0.04572 ± 0.00276 under 5.6a. Both gaps use the same matching and local orientation rules. This is threshold sensitivity, not a calibrated confidence interval.

## 2026-12-31 18:45 UTC · High-temperature pin-map check

`src/fluid_check.py` measured the end-of-stage ψ6 of the high-temperature fluids used for pin maps. The three N=1024 values range from 0.0212 to 0.0312, both N=4356 maps range from 0.00255 to 0.00960 and the three N=9216 maps from 0.00239 to 0.00515. Non-sixfold fractions range from 0.514 to 0.544. The two matched starts produce identical high-temperature records for the same map seed. Low global ψ6 is consistent with a disordered initial state, but is not a standalone equilibration proof. Output is `results/fluid-check.csv`.

Prepared `src/analyze_all.sh` to run the main 5.6a/3-degree classifier and repeat the identical snapshots at 2.15a/3 degrees and 5.6a/5 degrees. The sensitivity studies share trajectories and therefore do not provide new independent disorder samples.

## 2026-12-31 18:46 UTC · Comparison scope

The CP near and above-transition samples also retain substantial orientational order relative to the pronounced drop in the source phase diagram. The present calculation reproduces the cold anchored-CP and one calibrated RP order parameter but does not reproduce the published transition curves or establish the low-temperature RP phase. The continuing histories test part of that gap. All size-dependent observations are therefore finite-history diagnostics.

## Commands, environment, and earlier inspection failures

All commands below run from the repository root and use `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1` unless otherwise stated. At launch Python was 3.10.15, NumPy 2.0.1, SciPy 1.14.1, and g++ 10.5.0. The native sampler SHA-256 is `4b38287cea3caccfefc186f2b667774da7efff1923e5537b367a52121d9d3abe`. The current simulator, archived original simulator, extension and aging-script hashes are respectively `6cbd074e7709bc8257297baeacbae0618706c839919ff1bb16dd8b5ae3103561`, `dbb3c6a8fbbb53ee9338147f95513ccb231712853f7d2e274f07f3ac75a66bd8`, `eafa33d85ed8f00c1a92b832224a9bbf7bbb4963ddc02b69f39135b9077e5c1f`, and `a04f48fc03d5d8ccc88e3af680e27e4473bc8d14fc5cc4cd6c5669fe09630a1f`.

The two exploratory 4356-particle pilot commands were `python -B src/simulate.py --out data/probe-cp --seed 135500 --side 66 --protocol commensurate --near 0.0182 --equil 400 --production 400 --frames 4 --blocks 4` and `python -B src/simulate.py --out data/probe-rp --seed 135501 --side 66 --protocol random --near 0.0140 --fluid-sweeps 400 --cool-sweeps 200 --equil 400 --production 400 --frames 4 --blocks 4`. The implanted pilot was `python -B src/simulate.py --out data/implant-probe --seed 135520 --side 66 --protocol random --initial implanted --fluid-sweeps 1000 --cool 0.01 --cool-sweeps 1000 --near 0.0140 --equil 2000 --production 2000 --frames 4 --blocks 4`. Here `python` denotes `$HOME/.conda/envs/swift/bin/python`.

The initial `git status` at the parent `<workspace-parent>` failed because that directory is not a Git repository. `git init PC-1355` created the requested independent repository. An initial `python3` attempt to parse the locally cached problem page with BeautifulSoup failed with `ModuleNotFoundError: No module named 'bs4'`; the metadata and statement were read using `rg` and the available JSON instead. The initial sandboxed paper download failed with `curl: (6) Could not resolve host: arxiv.org`; the approved read-only retry succeeded. The Wiley 2026 PDF request failed with HTTP 403, and only Crossref metadata/abstract were read. The first extended synthetic check failure is preserved in `results/check-initial-failure.log`.

The bicrystal method was initially explored using offsets 0, 0.2, 0.4, 0.6 and 0.8a with an intermediate gap of 5a and then 5.6a, as well as the original 2.15a gap. The final script additionally evaluates 4a and 8a. The exactly replayed original RP pilot used `--seed 135501 --side 66 --fluid-sweeps 400 --cool-sweeps 200 --equil 400 --production 400 --frames 4 --blocks 4`, outputting to a temporary directory. Its full stage output is in `results/replay.log`.

## 2026-12-31 18:49 UTC · Completion and final reanalysis

All primary low- and near-temperature runs completed at N=1024 with three maps, N=4356 with two maps per preparation, and N=9216 with three maps. High-temperature extensions completed for all small maps, both matched N=4356 CP and RP maps, and the first N=9216 CP and RP map. Above-transition 40000-sweep continuations completed for CP and RP seed 135510. Their acceptances were 0.3393 and 0.3396 and independent endpoint energy discrepancies were below 6e-13. The time-dependent order has not yet been analyzed at this entry.

Started the three analysis passes described in `src/analyze_all.sh` concurrently. Independently started full checksum, pin, endpoint-energy and continuation checks over every completed run, exact replay of the RP pilot, and an all-pairs sampler comparison. Individual process logs are saved under results/. The initial documentation/code checkpoint commit is `3d935cf`; final outputs and final commit follow after verification.

## 2026-12-31 20:23–20:31 UTC · Independent takeover, source and baseline verification

The resumed independent research session first ran `git status --short --branch`, `cat log.md`, and `git log -5 --oneline` from the PC-1355 repository. The existing checkpoint was `3d935cf`; substantial untracked trajectories, logs, analyses and two original 40000-sweep age records were already present and were retained. Read the cached official problem page, task statement, form, accepted/records/graph/results and all-state issue search; read the current official `join.txt` and the full Jami PDF and Dutta arXiv HTML including supplements. The web reader returned an internal access error for the direct problem page and JSON indexes, so the previously saved official page was used and the live JSON endpoints were later fetched through a read-only command. The cached page identifies expert review, no checker and the exact posed question. Searches combined `PC-1355`, `PC-001355`, `2307.09327`, `"Gaussian core" "pinning" "grain boundaries" melting larger system`, `"two-dimensional" "Gaussian-core" "grain boundary" random pinning melting 2025 2026`, and the original paper's title and authors. The searches are scoped and cannot prove the nonexistence of all related literature. A broad 2026 review search result was seen but not used as a source.

Initial shell inspection using brace expansion failed because the shell was `sh`; explicit file names worked. `find submission` initially reported no such directory, which was subsequently created. A combined documentation patch was initially rejected because it both deleted and added the same path in one patch; independent patches succeeded. The original `results/independent_check.json` checkpoint used nonstandard JSON `NaN`; the pre-existing checkpoint copy is preserved as `results/independent_check-checkpoint.json` and the rerun emits JSON `null`. The earlier replay JSON was recoverable from the complete pre-existing `results/replay-check.log` and is retained as `results/replay-check-first.json`.

With `PY=$HOME/.conda/envs/swift/bin/python` and `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`, reran `"$PY" -B src/check_replay.py`, `src/check_sampler.py`, `src/check.py`, and the complete 21-run `src/audit_data.py` command shown below. The replay, separate all-pairs sampler, periodic geometry checks and hashes/energies/pins all passed. `src/audit_analysis.py --prefix study --allow-missing-age` independently checked 424 rows in each of the three existing analysis settings, 150 map groups and 66 summary groups, with no missing original aging frames. The observed initial source and sampling differences, including the combined mobile-state/cooling intervention, remain limitations.

Launched two extra independent pin-map continuations with the same temperature and schedule as the original long runs:

```sh
"$PY" -B src/age.py data/base-cp-135511 --seed 335511 --sweeps 40000 --frames 20 > results/age-cp-135511.log 2>&1
"$PY" -B src/age.py data/matched-rp-135511 --seed 335511 --sweeps 40000 --frames 20 > results/age-rp-135511.log 2>&1
```

CP at Γ⁻¹=0.021 and RP at Γ⁻¹=0.0162 each attempted 168160000 moves; accepted counts are 57044240 and 57092139, and endpoint energy residuals are 3.52e-13 and −4.31e-13. They finished at 20:31:28 and 20:30:55 UTC respectively. MC sweeps do not equal MD steps or physical time.

## 2026-12-31 20:26–20:43 UTC · Live duplicate check and related issue

`src/duplicate_scan.py` fetches, read-only, the official accepted contribution index, record index, graph and results list, and GitHub issue search for both exact problem labels and the source arXiv identifier. It stores only source hashes and matched metadata. The first sandboxed run failed with a DNS error; the complete failure is preserved in `results/duplicate-sandbox-failure.log` after replacing private home and workspace paths. The approved read-only retry succeeded at 20:26 UTC, and the same command was repeated at 20:42:55 UTC as `"$PY" -B src/duplicate_scan.py --out results/duplicate-final.json > results/duplicate-final.log 2>&1`. All four official indexes had zero PC-1355/source-paper matches. The exact PC-1355 query's single search hit was issue number 1355, a review about another problem, with no literal match; PC-001355 had zero hits. The source identifier found issue #14844, which was opened read-only: it addresses a 1/r³ dipolar model and a different question, and merely cites the Gaussian-core paper as context. A paraphrased note is retained in `results/related-issue-14844.log`. No related issue is used as a result here. Search results are time-specific.

## 2026-12-31 20:29–20:38 UTC · Added geometric control and independent orientation checks

Added `src/tile_bicrystal.py`: it uniformly rescales the existing offset-0.6a bicrystal to density 0.628 and repeats the cell m=1,2,3,4 in both directions. `"$PY" -B src/tile_bicrystal.py > results/tiled-bicrystal.log 2>&1` used a separate nine-tile Delaunay mesh and union-find. Particle counts are 592, 2368, 5328 and 9472; defects are 16, 64, 144 and 256; all components are isolated 5–7 pairs; maximum distance of a defect from an interface is 0.786804a; and the fraction in components of size ≥6 is zero. The primary orientation proxy happens to find all these defects for this one fitted registration. Earlier unscaled and initial scaled outputs are retained separately. The exact periodic lift gives the same component structure at larger integer tilings conditional on the checked unit graph. The control is not an equilibrated pinned sample.

Added `src/orientation_audit.py`, which implements the full nine-tile triangulation independently of `src/analyze.py`, computes 72 selected frames for four maps, and estimates the unconnected annular ψ6 correlations using weighted tree pair counts. Each invocation also verifies one frame by a separate direct all-pairs calculation. Commands:

```sh
"$PY" -B src/orientation_audit.py data/base-cp-135510 data/matched-rp-135510 --out results/orientation-original.csv > results/orientation-original.log 2>&1
"$PY" -B src/orientation_audit.py data/base-cp-135511 data/matched-rp-135511 --out results/orientation-replicate.csv > results/orientation-replicate.log 2>&1
"$PY" -B src/verify_orientation.py > results/orientation-verified.log 2>&1
```

The separate graph agrees with all 72 final defect counts and global order parameters; the largest difference is 1.11e-16. For the first and last five aging frames, RP map 135510 has fixed-axis ψT 0.23168→0.13915 and pooled proxy 0.11532→0.11568, and map 135511 has 0.15873→0.07034 and 0.05853→0.05951. Independent g6(16a,18a) changes 0.36083→0.37781 and 0.37642→0.36861, respectively. This is a finite-history observation, not proof of a melting mechanism, a stationary state or a classifier false-positive rate.

## 2026-12-31 20:31–20:45 UTC · Full analysis, lineage, documentation and checks

`PYTHON="$PY" sh src/final_analysis.sh > results/final-analysis.log 2>&1` reran three classifier settings for the two added maps and verified exact equality for their existing low/near/high rows before appending the 40 new aging frames to each preserved original `study-*` analysis. New `final-*` tables contain 464 rows per setting. `"$PY" -B src/audit_analysis.py --prefix final --out results/final-coverage-audit.json` independently checks coverage, ratios and map SEMs: 156 map groups and 66 ensemble groups pass, with no missing saved frames. `PYTHON="$PY" sh src/recompute_all.sh > results/recompute-all.log 2>&1` reanalyzed all 464 frames at each threshold using at most two processes, recomputed all summaries, and `src/compare_reanalysis.py` found zero numerical differences in 1392 frame rows, 156 map rows and 66 summary rows. `src/aging_report.py` generated the paired temperature and aging tables; `src/plot_aging.py` produced `results/aging-diagnostics.png` using a temporary Matplotlib configuration directory.

The following command re-audits all 21 trajectories, with `--out results/final-data-audit.json` for hashes, pins, energy and high/age continuations; substituting `src/audit_lineage.py` and `--out results/lineage-audit.json` reconstructs the RNG stages and pin selection and independently re-solves nine minimum-cost implantation assignments:

```sh
"$PY" -B src/audit_data.py data/probe-cp data/probe-rp data/implant-probe data/base-cp-135510 data/base-cp-135511 data/base-rp-135510 data/base-rp-135511 data/matched-rp-135510 data/matched-rp-135511 data/small-cp-135530 data/small-rp-135530 data/large-cp-135530 data/large-rp-135530 data/small-cp-135531 data/small-rp-135531 data/large-cp-135531 data/large-rp-135531 data/small-cp-135532 data/small-rp-135532 data/large-cp-135532 data/large-rp-135532 --out results/final-data-audit.json
```

The result is 21 runs, 114 original stages, 24 high stages and four aging stages; maximum independent endpoint energy residual is 1.1233e-10. The lineage audit checks the initial state of every original stage, 12 fluid maps and nine optimal implant assignments. The primary N=4356 RP map-paired heating difference is Δψ6=−0.0396362±0.0049866 and Δproxy=+0.0303508±0.0006664. The corresponding CP differences are −0.0351022±0.0012114 and zero proxy. All uncertainties are only map-to-map SEM for two maps, not equilibrium confidence intervals. The complete output is in `results/aging-report.log` and `check_output.txt`.

Added `submission/paper.md`, `submission/README.md`, data and results descriptions, portable Python selection in existing suite scripts, `src/verify_form.py`, and the 18-field issue draft. `"$PY" -B src/verify_form.py --template ../research/submission-refresh/round5/solution.yml` checked the actual ordered labels, 1–3 result sentences, exact checker wording, contributor and four unchecked boxes. These drafts make no claim to an equilibrated phase boundary or a causal solution. `src/build_check_output.py` assembles full verification logs. Before preparing shareable files, replaced private absolute home/workspace paths in the earlier plain-text log and failure tracebacks by `$HOME`, `<repository>`, or `<workspace-parent>`; the original sessions should be retained privately. No public post, push, upload, contact or agreement was made.

## 2026-12-31 20:46 UTC · Integrity and release boundary

`"$PY" -B src/manifest.py --write` created `results/artifact-manifest.sha256`, covering 266 source and raw-data files; `"$PY" -B src/manifest.py --check` checked both the file list and every digest. The final check-output builder includes the manifest result and the complete local verification outputs. A read-only text search of the current working tree found no remaining absolute home paths or private-key markers. The earlier checkpoint in local Git history can still contain original private paths; a clean export or complete history and session redaction is required before any authorized public release. The coordinating session is responsible for that step and fixed public links.

After staging, the first `git diff --cached --check` flagged the CRLF line endings written by Python's standard CSV writer as trailing whitespace. The files were preserved byte-for-byte; `.gitattributes` marks CR at end of CSV lines as valid, after which the same check passed. Sixteen local documentation links were checked and none was broken. The final local commit contains the trajectories and intermediate records as well as the paper and checks.

## Coordinator verification and final source check, 2026-12-31 UTC

Verified 266 raw-data and source hashes. The tiling checks recovered only components of size two at all four test sizes. The three analyses of 464 frames, 156 map groups and 66 population groups were reproduced. All eight replay stages and the pin map passed. Only runtime and timestamp fields of results/replay-check.json changed in the isolated run.

**20:53:40–20:55:58 UTC** · exit 0 · OMP, MKL and OpenBLAS thread limits set to 1 at launch.

```sh
sha256sum -c --quiet results/artifact-manifest.sha256
python -B src/manifest.py --check
python -B src/tile_bicrystal.py
python -B src/check.py
python -B src/check_sampler.py
python -B src/check_replay.py
sh src/recompute_all.sh
python -B src/audit_analysis.py --prefix final --out results/final-coverage-audit.json
python -B src/orientation_audit.py data/base-cp-135510 data/matched-rp-135510 --reference results/final-56.csv --out results/orientation-original.csv
python -B src/orientation_audit.py data/base-cp-135511 data/matched-rp-135511 --reference results/final-56.csv --out results/orientation-replicate.csv
python -B src/verify_orientation.py
python -B src/aging_report.py
```

Recorded stdout SHA-256 `91be39cf41a100c822ea9994d740fd459fb0044ad25eeee59a296613f7d41582`.

The archived local run records include stdout and stderr. For grouped commands the stdout hash includes the wrapper’s UTC timestamps and exit statuses. Interpreter and temporary paths are normalized above. The README gives the current reproduction entry points.

The coordinator ran `python3 -B research/submission-refresh/refresh_five.py` from the project root at 21:12–21:13 UTC. The read-only snapshot includes the problem page, accepted results, records index, thread graph, status, issue template and GitHub search with discussions. No matching solution appeared in the accepted catalogue or all-state GitHub search. No linked research thread was listed for this problem.

The original session histories are retained locally. A time-stamped selection of research tool events was converted using pc_trace.py and checked with `pc_trace.py check trace`. The trace manifest describes the omissions.

## 2027-01-01 04:44–04:59 UTC · Known interfaces and chance linking

Read the [review on #17690](https://github.com/OpenRSI-Foundation/physics-commons/issues/17690#issuecomment-8272874204). In a clean archive of `1b22af0baef422ed50a6f2d0f00aab8b3500c914`, ran `src/manifest.py --check`, `src/tile_bicrystal.py`, `src/check.py`, `src/check_sampler.py`, `src/check_replay.py`, `src/verify_orientation.py` with Python 3.10.15 and `-B`. Recomputed `python -B src/analyze.py data/matched-rp-135510 data/matched-rp-135511 --out results/matched-review.csv`. Each of the 88 rows agreed with the archived final-56 row. The isolated workspace contains the stdout, stderr and command log for each step.

Rechecked the instructions, expert-review problem, accepted and record indexes, graph, submission template and all-state issue matches from the 04:51 UTC snapshot. Only #17690 matched this problem directly. Ran the following in the recorded environment with OMP, MKL and OpenBLAS set to one thread.

```sh
python -B src/review_nulls.py
python -B src/review_relax.py
python -B src/review_sizes.py
python -B src/verify_review.py
python -B src/plot_aging.py
python -B src/plot.py
python -B src/manifest.py --write
python -B src/manifest.py --check
python -B src/verify_form.py --template ../research/submission-refresh/round71/refresh-20270101T045136Z/solution.yml
python -B src/build_check_output.py
```

The first 500-draw control kept the missing mask and returned 0.05023/0.05864 at 0.0140, below the reviewer's approximate controls. Added the alternative of shuffling the full vector including unavailable jumps and reran all 500 draws. That gives 0.05971/0.07373 and 0.07538/0.08741 at the two temperatures, close to the reported values. Both versions and their random-centre counterparts are retained. Each run uses NumPy default_rng seeded by [135517690, map seed, stage index, frame], with an appended 1 on the independent full-permutation stream. The outer-size extension appends size before that optional 1. The full- and fixed-mask temperature contrasts are reached in 79 and 37 of 500 fixed-centre draws. Extending to all 64 near-stage RP frames gives 77 and 32 of 500 for the large-minus-small contrast. Fixed-centre chance linking invalidates the original measurement interpretation. It is withdrawn throughout the revised claims.

All five offset starts at 0, 0.2, 0.4, 0.6 and 0.8a were rescaled to density 0.628 and separately relaxed without pins at fixed periodic box. SciPy L-BFGS-B used 4,000 maximum iterations, ftol 1e−15, gtol 1e−8 and 60 maximum line search steps with the shifted cutoff at r=4. All stopped on relative reduction. Independent force checks give maximum absolute components ≤2.20×10⁻⁷. At every endpoint there are eight isolated 5–7 pairs within 1.044a of known interfaces. All are missed by the six-site or 2.15a criteria and selected at 5.6a. Direct topology, linked-component, force, original-frame and randomization checks are in [verify_review.txt](results/verify_review.txt). The independent code first checked the two-map experiment, then added the cross-size replay. All 48,000 table rows were reaggregated, including the reused middle-size comparison. See the [result guide](results/README.md) for the four control columns.

Regenerated the two plots with linking labels. Matplotlib used a temporary cache for the first and an explicit temporary MPLCONFIGDIR for the second. The source/data manifest covers 270 files and the current check_output.txt includes 26 complete sections. The earlier raw trajectories and calibration runs remain available.
