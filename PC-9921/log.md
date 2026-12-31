# PC-9921 · Research log

The initial research session was interrupted after storing raw data, source material, simulation code and two time-step runs. These were preserved; see the archived initial tool events and the reconstruction of the earlier commands below. Coordinator reviewed the stored paper baseline, source code, figures and experiments before designing this additional test.

## 2026-12-31T19:11:26.984312+00:00 · Fixed forcing analysis plan

Consulted the published CESM paper (https://esd.copernicus.org/articles/16/2063/2025/esd-16-2063-2025.html, Fig. 2 and §3.1), the authors' plotting code in sources/cesm-branches-plot.py, sources/github-saddle.json, the main simulation outputs, and the discussion of reversible diffusions in §6.6 of https://pages.stern.nyu.edu/~dbackus/BCZ/HS/AHS_operatormethods_handbook_10.pdf. The web client failed to render the climate ODE article at its DOI and the publisher page. Read its previously retrieved PDF text locally. Search terms included stationary diffusion autocorrelation completely monotone reversible process and AMOC branches CESM bifurcation van Westen 600 1550 1600 1650 saddle. Inspected the time coordinates before computing branch statistics. Following the published forcing protocol, use the three non-collapsing fixed forcings initiated in 600, 1500 and 1550. Freeze lag pair 2 and 5 from the previous ramp analysis. Primary contrast is the mean squared two-year increment minus the mean squared five-year increment, divided by two, on each final 300-year tail, pooled with equal weights. Sensitivities use 200, 400 and 500 years. Use a circular block bootstrap of paired increments, lengths 10, 20, 50 and 100, 9,999 replicates, seed 9921007. Equal branch weights are descriptive. Sampling intervals are conditional on the available runs, not independent-climate replicates. Stationarity is an assumption that the finite equilibrating records cannot prove.

- 19:12 UTC. Implemented src/reversibility.py, then ran `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B src/reversibility.py > logs/reversibility.txt 2>&1` with the Swift environment. Exit 0. Checked each raw blob against the authors' published tree and scalar expressions against vectorized differences. Primary pooled contrast 0.083456745 Sv² with 20-year block interval [0.037194395, 0.134643528]. Each of the 16 equal-weight pooled sensitivity intervals has a positive lower limit. See results/reversibility.json and submission/lag-order.md. The third individual branch is uncertain.

### Earlier commands reconstructed from the preserved UTC tool events

- 18:45:17 and 18:45:39. Ran `OPENBLAS_NUM_THREADS=1 python src/analyze.py --replicates 200 --seed 9921 --dt 0.2 > logs/smoke-output.json` twice with an intervening survival-handling correction. These exploratory runs preceded the revised ensemble code.
- 18:46:41. Ran `OPENBLAS_NUM_THREADS=1 python src/analyze.py --replicates 10000 --seed 9921 --dt 0.1 --name results > logs/run-main.txt 2>&1`.
- 18:48:13. Ran `OPENBLAS_NUM_THREADS=1 python src/analyze.py --replicates 3000 --seed 9922 --dt 0.025 --name step0025 > logs/run-step0025.txt 2>&1`.
- 18:50–18:51. Acquired the six QE branch blobs via the GitHub API and decoded the base64 bodies into NetCDF. Metadata and blob IDs are preserved in the source inventory and in the branch verification code.
- 19:14. Recovered the command records and separately ran `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B src/check.py --name NAME > logs/check-original-NAME.txt 2>&1` for NAME=results and step0025. Both exited 0. All commands above used the Swift environment's Python. These are independent checks of stored analysis outputs.

## 2026-12-31 19:25–19:29 UTC · Out-of-calibration trajectories and fixed evaluation plan

- Consulted van Westen et al. (2025), [§§3.1 and 5, Figs. 3 and 10](https://esd.copernicus.org/articles/16/2063/2025/esd-16-2063-2025.html), and enumerated the paths and blob IDs in sources/github-saddle.json. Ran `python -B src/half_rate_source.py`. Initial sandbox DNS failure followed by a successful network retry, Git blob and SHA-256 matches for data/qe_half.nc and sources/plot_half.py. The two complete fetch records are in the project's private verification archive. Read lines 28–76 of the author's script and used h5py to check time coverage 1999…3050, 1052 finite observations. The published break estimate of 0.534 Sv corresponds to model year 2559 with the authors' mapping. The comparison has a distinct forcing history and shares the equilibrated 1500 branch.
- **Plan fixed before downloading the four Hist/RCP trajectories.** The article already gives their eventual outcomes (3 collapses, 1 recovery). They are out of calibration, not blinded. Use the full-rate cubic fit in results/results.json. Compare the annual Gaussian tangent-model likelihood at fixed 0.500 versus 0.200 Sv, with the same inertia and fitted diffusion, to residual variance and lag-one Pearson correlation. Detrend the trailing 50 years with an intercept and slope, matching the paper, and project the likelihood onto the 48-dimensional residual subspace. Use the empirical 95th percentile of each score over 50-year windows *wholly* in years 451–900 of the full-rate simulation. Require five consecutive exceedances, dating an alarm at the fifth year. Report one- and ten-year persistence, 90th and 99th percentile cutoffs, and 25/100-year window alternatives without tuning. Also include the negative trailing mean as a level-only control.
- For each Hist/RCP transport run use the post-2005 monitoring period including the historical data for the lookback. Classify collapse if the last 50-year mean is below 5 Sv and date its low-state entry at the first trailing 20-year mean below 5 Sv (also test 4 and 6 Sv). Show alarms strictly preceding low-state entry and report the first, all flagged years, a hit within 100 years before the entry, misses and flags earlier than that horizon. On the noncollapse trajectory all flags are false for this endpoint. Also apply the same indicators to the half-rate run before its published break and the three noncollapsing branches; do not pool their different endpoints. Alarm time is based solely on trailing data. An AMOC level crossing is a later outcome than loss of stability. These few runs have shared histories. Forecast tests are descriptive and transport-based; any success on warming scenarios cannot calibrate a temperature-to-freshwater conversion.

- 19:28 UTC. Extended `src/half_rate_source.py` to the four public RCP runs and their drawing code, reran with network access. All seven Git digests matched. Read the plot script and checked each pair of histories agrees on all 156 years 1850…2005. Input final 50-year means were 15.76736, 3.34656, 1.14474, 1.12760 Sv in 0600/45, 0600/85, 1500/45, 1500/85 order. This reproduces the published 3:1 low-state versus recovery split.
- 19:29:22–19:29:26 UTC. `env OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 OMP_NUM_THREADS=2 python -B src/alarms.py`, exit 0. Results in results/alarms.json and logs/alarms.txt. Nine settings as above. Tangent and variance hit 1/3 at 61 and 63 years' lead before the operational low-state entry, 5 and 4 false years on the recovering scenario. Both miss the half-rate break horizon. This does not demonstrate added skill.
- 19:30 UTC. Independent `env OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 OMP_NUM_THREADS=2 python -B src/verify_alarms.py`, exit 0. Recomputed using whitened GLS, scalar-year persistence and bracketing the cubic rather than roots. All 288 records and flag years matched. See logs/verify-alarms.txt and submission/alarms.md for derivation and retest. Execution metadata and both initial download attempts in the coordinator's private verification archive.

## 2026-12-31T20:11–20:35Z · Independent continuation and complete clean reproduction

- Began with `git status --short --branch`, `git log --oneline -12` and this log. HEAD was `7f5fdc6`, following `959062a`; data, source PDFs and scripts, original simulations and baseline code were untracked. They were retained without replacement. Read the locally captured complete `join.txt`, the PC-9921 page, available entry, `solution.yml`, `selection.json`, all-state issue response, accepted results, record index, graph and short results. Read the Huntingford 2026 original PDF text around Eqs. 1–7 and Fig. 2; reread van Westen et al. 2025 §§2.1, 3.1 and 5, including source plots `sources/cesm-branches-plot.py`, `sources/plot_half.py` and `sources/plot_rcp.py`. Independently read van Westen and Dijkstra 2023 §3 (local PDF, arXiv:2308.14098) for the year-4090 recovery timing. No publication, contact, upload, push, or acceptance of terms occurred.
- `python -B src/analyze.py --replicates 10000 --seed 9921 --dt 0.1 --name audit-replay` with all BLAS/OpenMP limits set to 1 completed successfully. A first exact JSON equality assertion failed: only eight AR(10) coefficient roundoff differences below $9\times10^{-17}$ and a root difference $1.2\times10^{-15}$, apart from the output name. It was not a scientific discrepancy. `src/check.py --name audit-replay` independently passed all source, paper-parameter and window-moment checks. Recreated full and time-step summaries later and compared every recursive field with relative tolerance $10^{-10}$ and absolute tolerance $10^{-12}$; see `logs/compare-replay.txt`. For the 10,000-run reference, high-state survivors by the three test-window ends are 4191, 234 and 0; for the 3,000-run $dt=.025$ reference they are 1293, 90 and 0. These summaries retain all escaped trajectories.
- Inventoried all 14 original data files and three author drawing scripts by reading the existing source trees and comparing their byte counts and Git blob identities to local bytes. Created `src/data-manifest.json` with independent SHA-256 values and `src/fetch_data.py` (never overwrites existing files). `python -B src/fetch_data.py --verify-only` verified all 17 inputs. The first empty-target download encountered sandbox DNS failure; the raw error is retained locally as `logs/fetch-clean-attempt.txt` and excluded from publication because it contains local environment paths. After a permitted read-only network retry, all 17 fixed objects were freshly downloaded into a scratch target and passed both digest checks; the complete successful manifest is `logs/fetch-clean-success.txt`. The original files remain local under `data/` and `sources/`; public reproduction retrieves them by fixed object rather than redistributing them.
- Added `src/audit_tail.py`: independent scalar paired increments, direct indexed circular bootstrap rather than cumulative sums, seed 99212027, 9,999 draws; 100-year tails and blocks 5, 10, 20, 25 and 50; 300-year tail and block 20 as an independent control. The last-100 branch contrasts are 0.01129994, −0.02123474 and 0.13475594 Sv²; equal mean 0.04160705, block-20 interval [−0.00265591, 0.08742473]. The independent 300-year block-20 interval is [0.03647792, 0.13404333], with matching point estimates. Independently checked all 100-year flag dates while retaining earlier lookback: tangent 0/0/0 years, variance 0/0/0, lag one 11/0/0, level 0/100/100. Numerical covariance quadrature verifies averaging on unit windows for spectral rates 0.03, 0.3 and 2. Outputs: `results/tail-audit.json`, `logs/audit-tail.txt`.
- Added `src/parameter_sensitivity.py`. Fixed endpoint states; refit inertia and noise using years 451–900. One-factor values: fold 0.495/0.505/0.515/0.525 Sv, recovery 0.075/0.093/0.110 Sv, and near-fold offsets 0.010/0.025/0.050 Sv, eight total settings. Each independently reproduced all eight tangent flag histories by full separate whitening/GLS; all settings hit only 1500/RCP8.5 at 61 years and give five recovery false years. `results/parameter-sensitivity.json` and `logs/parameter-sensitivity.txt` retain all results; this is a retrospective sensitivity, not a refit of static CESM folds.
- Added `src/observation_sensitivity.py` after noting the input data are annual means while the primary tangent covariance uses point samples. Verified exact annual-average OU covariance by kernel quadrature at lags 0, 1, 2 and 5, projected likelihood against full-covariance GLS, thresholds and all eight flag histories. With unchanged latent point-fit parameters and a recalibrated score cutoff, the 1500/RCP8.5 lead is 64 years and recovery has three false years; 2/3 other collapses remain missed and the half-rate break remains missed. This is an observation-operator sensitivity, not a full annual-average parameter refit. Output: `results/observation-sensitivity.json` and `logs/observation-sensitivity.txt`.
- Read-only public recheck at 2026-12-31T20:17:47Z: `python -B src/check_public_status.py` retrieved the current official accepted results, record index, graph and short results plus GitHub all-state issue searches for `PC-9921`, `PC-009921` and the title. No exact matches. Full raw responses remain locally in `sources/status-refresh/`; source SHA-256s and compact results are in `results/public-status.json` and `logs/public-status-refresh.txt`. Repeat before any eventual submission.
- At 20:29–20:32 UTC, ran the official `find.py` with the natural-language query `freshwater AMOC cubic stochastic early warning annual autocorrelation` (`--kind result -n 10`) and `--cites 10.5194/npg-33-385-2026`; the citation search returned PC-3872 and PC-9921 but no accepted result citing that paper. The natural-language search identified related accepted PCR-10013/PC-1633 and PCR-11613/PC-821. Read their full issue texts and the individual result records: #10013 already analyzes the same fixed branches and a finite-window OU variance theorem; #11613 reports low-order AMOC early-warning failure modes. Their detailed claims were not independently verified here. See `logs/find-related.txt` and `logs/find-cites.txt`; raw public issue responses and result records remain locally preserved but are not included in the public bundle. This study's increment is the stated lag-order application and separate CESM scenario alarm comparison, not the generic OU or CESM analyses as such.
- Clean-room verification: copied only freshly fetched pinned inputs and source code into a local scratch directory. Ran `python -B src/reproduce.py` there with one numerical-library thread: manifest verification; 10,000-run seed 9921 and 3,000-run seed 9922/$dt=.025$ simulations; both `src/check.py` checks; `src/alarms.py`, `src/verify_alarms.py`, `src/reversibility.py`, `src/audit_tail.py`, and `src/parameter_sensitivity.py`. Afterwards ran `src/observation_sensitivity.py` and `src/export_summaries.py` in the same clean directory, and compared nine complete generated JSON files recursively using `src/compare_replay.py --other repro-clean`: all PASS. The reproducibility script now includes the two additional commands. Complete stdout and status codes are in `check_output.txt`; progress in `logs/clean-reproduce-run.txt`, `logs/clean-observation.txt`, `logs/clean-export.txt` and `logs/compare-replay.txt`.
- Environment: Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, h5py 3.12.1, Matplotlib 3.8.4; single-threaded OpenBLAS, MKL and OpenMP for clean runs. Source code and generated summaries are committed; raw NetCDF inputs, third-party files, copied simulation series, scratch reproductions and private-path error traceback remain locally preserved and are ignored by Git. Original full outputs and intermediate plots remain on disk. The 18 issue headings follow the provided `solution.yml`, with four consent boxes unselected. There is no official machine checker.
- At 20:33 UTC, independently parsed every local Markdown link, compared the 18 headings in `issue.md` to the exact ordered labels in `solution.yml`, verified exactly four unchecked confirmations, compiled all 14 Python source files in memory, and checked the manifest has 17 distinct inputs. All passed. A scan of the intended public text found no local home-directory paths, email addresses or obvious credential patterns. The research conclusion remains conditional, with no official checker.
- The new local commit uses a non-deliverable placeholder for author and committer email. The two pre-existing commits contain their own author/committer metadata; the coordinator should review repository history before any publication. The old commits and all original local files were retained.

## Coordinator verification and final source check, 2026-12-31 UTC

The first preliminary half-rate download failed with a DNS error. The read-only retry succeeded, then the preliminary downloader was expanded to include RCP files. Use src/fetch_data.py for the final 17 pinned inputs. The clean replay changed floating-point formatting or last digits in two summaries and the transcript. A recursive comparison passed for every field of nine JSON outputs at rtol=1e−10 and atol=1e−12.

**19:26:03–19:26:03 UTC** · exit 1 · OMP, MKL and OpenBLAS thread limits set to 2 at launch.

```sh
python -B src/half_rate_source.py
```

Recorded stdout SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

**19:26:12–19:26:15 UTC** · exit 0 · OMP, MKL and OpenBLAS thread limits set to 2 at launch.

```sh
python -B src/half_rate_source.py
```

Recorded stdout SHA-256 `af038abf6c36afe9528c01f177085081814e9699ec227a6d135e312802b0ecc2`.

**19:28:17–19:28:26 UTC** · exit 0 · OMP, MKL and OpenBLAS thread limits set to 2 at launch.

```sh
python -B src/half_rate_source.py
```

Recorded stdout SHA-256 `9667ae8ff5fdcb2e9f9f38bad763b99282216bd31aed54240d0d4b15eb0af008`.

**19:29:22–19:29:26 UTC** · exit 0 · OMP, MKL and OpenBLAS thread limits set to 2 at launch.

```sh
python -B src/alarms.py
```

Recorded stdout SHA-256 `90b96e2bd8edd5fd5a067fe64d15b0d7a221512ae8f572955cec68efbabf2da5`.

**19:30:08–19:30:25 UTC** · exit 0 · OMP, MKL and OpenBLAS thread limits set to 2 at launch.

```sh
python -B src/verify_alarms.py
```

Recorded stdout SHA-256 `477c364ebce741869adf1fff6c6e337baa380eca90f01bfd362fe4066be1f37c`.

**20:35:21–20:36:34 UTC** · exit 0 · OMP, MKL and OpenBLAS thread limits set to 2 at launch.

```sh
python -B src/reproduce.py
```

Recorded stdout SHA-256 `db180168e7d28f4ced20e6e0c8e6645f937816744ea57e6453f788060d514519`.

**20:36:53–20:36:54 UTC** · exit 0 · OMP, MKL and OpenBLAS thread limits set to 2 at launch.

```sh
python -B src/compare_replay.py --other ../9921-replay
```

Recorded stdout SHA-256 `2ceaada09c51dfcb3a04d8acde2323196eb06cf7442692eb7cbf3be1b1352236`.

The archived local run records include stdout and stderr. For grouped commands the stdout hash includes the wrapper’s UTC timestamps and exit statuses. Interpreter and temporary paths are normalized above. The README gives the current reproduction entry points.

The coordinator ran `python3 -B research/submission-refresh/refresh_five.py` from the project root at 21:12–21:13 UTC. The read-only snapshot includes the problem page, accepted results, records index, thread graph, status, issue template and GitHub search with discussions. No matching solution appeared in the accepted catalogue or all-state GitHub search. No linked research thread was listed for this problem.

The original session histories are retained locally. A time-stamped selection of research tool events was converted using pc_trace.py and checked with `pc_trace.py check trace`. The trace manifest describes the omissions.
