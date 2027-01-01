# PC-14240 research log

## 2027-01-01T08:32:43+00:00 · Selection

At 2027-01-01T08:27:59.214503+00:00 the coordinator checked the official statement, accepted index, record graph, status and all-state GitHub issue search with `python3 -B research/submission-refresh/refresh_five.py round11`. There were no direct issue matches, listed results or linked threads for this problem. The local source snapshot is `research/submission-refresh/round11/refresh-20270101T082750Z`. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-014240/) · [Participation instructions](https://openrsi.foundation/openrsi-physics/join.txt)

## 2027-01-01T12:07:14Z · Independent start and source audit

Read the saved official `join.txt`, exact founding record for no. 14240, issue template, the problem HTML, the literature reverse-match `related/PC-14240.json`, and source collection request ledger. The question asks for intrinsic QPP timing and absolute/relative amplitude relationships to host flare properties within comparable wavebands and phases, accounting for red noise, thresholds, detrending and finite windows. The saved official record identifies the study of 5,519 C-class-and-larger 1–8 Å events by Hayes et al. as prior work, including its period–duration correlation and Appendix A simulations. It cites the common damping–period relation of Lim et al., which does not itself establish a host-flare scaling. The literature screen found no direct accepted issue for this problem in the supplied snapshot. A separate agent is checking the full snapshot and near neighbours.

Opened and read the supplied extracted texts and/or associated PDFs for arXiv:1802.04180, 2004.11775, 2302.11549, 2602.03499, 2607.17359 and 2610.39866. Their exact PDF hashes and fetch times are in the source ledger; the package should provide independent downloads rather than depend on the external snapshot. Hayes et al. select background-corrected C1 or greater, GOES 1–8 Å, catalogue durations at least 400 s, and use un-detrended light curves, periods 6–300 s, and two ΔBIC > 10 plus a goodness-of-fit test. Comparing a different detection algorithm to their reported completeness without a calibration is not justified. Independent baseline reproduction is under way before improvement experiments.

Environment query: Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, pandas 2.2.3, matplotlib 3.8.4. The `bs4` import with system Python failed (`ModuleNotFoundError`); the founding JSON was then read with the Python standard library instead. Computational runs should explicitly set BLAS/OMP thread limits to one per concurrent worker. The team split is baseline reproduction, GOES data feasibility, and the source/duplicate audit; all topic writes remain inside this repository.

## 2027-01-01T12:11:11Z · AFINO catalogue retrieval

`curl -L -sS --max-time 30 -o exploratory/afino.html https://aringlis.github.io/AFINO/` initially failed inside the network sandbox with `Could not resolve host`; a read-only, permission-reviewed retry returned HTTP 200, 604455 bytes, SHA-256 `c4c5c3345bcd103fa65a7bfecca3afbabb5694a95f0942c6f5d94897ee35fa4a`. The page states that this is a regularly updated sample of substantial flares, includes a Detection column and uses GOES-15 at 2 s cadence for 2011–2019 and GOES-16 at 1 s since 2020. It is not the complete Hayes et al. C1-and-greater cohort; neither an absent flare nor a QPP non-detection implies absence of a physical oscillation. Its permissions say the list is freely available for reference; reuse terms for redistribution have not been established, so a public package should download a hash-verified snapshot rather than redistribute this page.

## 2027-01-01T12:12:35Z · Published baseline and its gap

`baseline/REPRODUCTION_LOG.md` records extraction from the independently downloaded, pinned Kanaujiya et al. PDF, checks for 18 published event IDs, the one explicit no-QPP event and 16/16/13/14 P1-band measurements, commands, input hash and reported summary. From the Table 1 P1 rows the 8–11 keV mean relative depth is 4.871875%, not the approximately 2.3% mean claimed in the abstract; the P1 median is 2.355%. The plotted M-class mean appears near 4.5%, whereas its median is near 2.3%, but we cannot establish the author's exact figure inputs or reason for the text discrepancy. Other explicit aggregations and their values are in that log. This reproduces the tabulated inputs and tests the summary, not the authors' underlying light-curve reduction.

I inspected Hayes et al. 2020 Figure 4 in the original PDF: it prints period–duration Spearman 0.67 and Pearson 0.71 and period–class Spearman 0.03 and Pearson 0.02. The original 5,519-flare table has not been recovered; therefore these published coefficients are baseline targets, **not claimed reproduced**. The separate public AFINO list covers 854 entries overall (267 Yes, 587 No); its 2011–2018 reported M/X sample has 752 entries (240 Yes, 512 No) and is not the Hayes 5,519-flare cohort.

Some exploratory class–depth summaries were produced in parallel before the baseline log was completed; the requested baseline-first ordering was therefore not perfectly respected. The separate sensitivity analysis and GOES injection/recovery work follow this recorded audit. These are kept distinct: an instrumental GOES detection function cannot directly calibrate HEL1OS, and neither calculation alone establishes a population correlation.

## 2027-01-01T12:16Z · Selection-weight sensitivity on published data

Wrote `submission/selection_bounds.py` after recording the baseline. It reads the verified publisher's Table 1 via the independent baseline extractor and estimates class-group contrasts using **one** P1 depth per event in 8–11 keV. The post-hoc split M<5 versus M≥5 yields 8 observations per group. We calculate sharp ranges over all nonnegative inverse-probability weights whose maximum-to-minimum within each group is at most Γ; use of the result as a population bound additionally requires independent selected events, a well-defined target, strictly positive selection probability on the entire support, and a credible bound Γ for the entire combined sampling-and-detection process. None of these conditions is established for this table. This is a sensitivity calculation, not an estimated selection correction.

Command: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 submission/selection_bounds.py --pdf baseline/.local/downloaded-2610.39866v1.pdf --replicates 5000 --seed 14242 --output submission/selection_bounds_results.json`. Unweighted selected-sample high/low geometric mean depth ratio 0.3439; at Γ=2 the sharp empirical interval is [0.2295, 0.5221], and its upper endpoint first reaches 1 at Γ≈7.9499. Group-stratified event bootstrap, 5000 replicates, seed 14242, yields an upper-endpoint 95% percentile interval in log units of [−1.3944, −0.0785] at Γ=2. These bootstrap intervals are exploratory, not guaranteed finite-sample confidence bounds on the identified region. We requested an independent review of the extrema and uncertainty calculation.

## 2027-01-01T12:19Z · Fixed catalogue source and Figure 1 audit

Queried the AFINO GitHub public API and opened the exact source at commit `3cb495c80ea7e8ef27275ae46634c1db7aad1dbe`, rather than relying on a mutable rendered page. Its `index.md` points to `_data/afino_master_record.csv`; the latter was successfully downloaded from the corresponding raw GitHub URL and contains 854 records, SHA-256 `9304f14cc40f02994c3e1f7d34922ad1144c40a4fa40053d379e8716ee8e0443`. The parser and downloader will use this immutable reference. The initial regex used to find template syntax failed due to an unescaped `{`; `tail` then exposed the source. The catalogue and its owner-requested original citations are linked in `goes/STATUS.md`; reuse of the full third-party catalogue in a redistributed repository is not assumed.

An additional audit of the vector figures in the pinned HEL1OS author source found all 17 plotted P1 event trajectories in both panels, plus three further unmatched trajectories in the mean panel only. The exact plotted 8–11 keV mean is 4.5494% and median is 2.355%, determined independently from the embedded curves; the provenance of the extra trajectories is unknown. The article's conclusion calls approximately 2.3% a mean. Full method, failed initial parser attempt, commands and checksums are in `baseline/REPRODUCTION_LOG.md`.

## 2027-01-01T12:24Z · Hayes baseline feasibility

Searched the opened Hayes et al. paper for catalogue, tabulation, repository and data availability references. It describes HEK/NOAA trigger selection and TEBBS, but the text did not identify an accessible machine-readable list of the 5,519 analysis results. `pdfimages -list` shows its Figure 4 (page 8) is a 2800×1160 raster; overlapping plotted points do not provide the original event-level data or reliable exact correlation reconstruction. We therefore retain the printed Figure 4 values as published baseline targets, compare them to an explicitly different public AFINO sample, and report the exact reproduction as unresolved.

## 2027-01-01T12:27Z · GOES measured-background injections

The GOES workstream delivered its fixed-input, SHA-checked pipeline under `goes/`; see `goes/README.md` and the output tables for exact inputs, methods, failures and calibration. It selected 14 catalogue windows (4 Yes, 10 No) over the first eight catalogue dates with NOAA 2 s 1–8 Å data. The corrected analysis injects constant-amplitude sinusoids over the real measured windows and uses a three-target-bin detector, not AFINO, with 32 phases and a fixed amplitude grid. It separately estimates a red-noise surrogate spectrum and calibrates versus 1,024 Gaussian surrogates for each window/filter, then tests on another 1,024 (seed 14240).

Across 73,728 held-out draws there are 845 surrogate threshold crossings, 1.15% **conditional on the fitted stationary Gaussian surrogate model**. In observed off-target controls there are 16/72 overlapping settings with a crossing and 3/14 full, undetrended windows, a warning that the surrogate threshold does not establish a real-data false-positive probability. Events whose original target-bin score already exceeded threshold were excluded from the relevant paired sensitivity comparison. For the baseline-clear matched cases, the peak-centred 400 s/full-window median ratios of the first half-phase crossing amplitude are 3.0 (6 pairs, 16 s), 2.0 (9 pairs, 32 s), and 2.0 (4 pairs, 64 s); the 64 s/30 s detrend/full-raw median ratio is 3.0 (10 pairs). These ratios are coarse-grid, post-selection diagnostics, and the crop also changes the portion of the flare; the experiment does not isolate duration or estimate the population selection function.

An earlier GOES pass mutated an array view and is retained with an `invalid_mutating_pass` label; the corrected code copies the input and checks its preservation. The original GOES agent outputs were copied to an ignored local verification folder before an independent run under a second installed numerical environment. Independent methodology review is in progress.

At 2027-01-01T12:27:49Z the second run `GOES_PYTHON=<Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1> sh goes/run_all.sh` passed. All 216 rows had identical event, window, period, baseline-detection and first-grid threshold fields; the complete paired-comparison JSON was byte-identical to the first run (Python 3.10.19, NumPy 1.26.4, SciPy 1.15.3). Raw CSV bytes differed, so bitwise identity of all floating-point intermediate values is not claimed. `goes/results/validate.log` reports preserved inputs, deterministic seeds and zero-injection accounting.

## 2027-01-01T12:31Z · Independent GOES review and limitation

`baseline/independent_goes_checks.py` independently read the raw NOAA inputs and reconstructed 8,064 time-domain injection/phase combinations for one event; their responses matched the saved frequency-domain results. A separate audit of all recorded first-grid thresholds found three 64 s, 30 s-detrended full-window settings whose injected sinusoid makes total flux negative in every tested phase. Two are in the 10-pair 30 s detrending comparison. Excluding those pairs changes its median ratio from 3.0 (10) to 2.0 (8); this exclusion was post hoc and is a sensitivity check, not a new calibrated estimate. The largest injection amplitudes make other light curves negative too. See `baseline/independent_goes_review.md` and its result JSON.

The 400 s crop branch requires at least 400 samples at a 2 s grid, so only full windows of about 800 s or longer are compared, leaving 10 of 14 events; this is explicitly reflected in the table counts and is not a universal window test. The reviewer confirmed the estimated null's independence applies to surrogate draws from the fitted Gaussian family, not to real-flare false-alarm calibration.

## 2027-01-01T12:36:29Z · First whole-package clean replay

Copied the staged public files into a separate topic-local tree with neither `issue.md`, `.git`, the parent research tree nor downloaded data. The SHA-verified HEL1OS PDF and source downloaded and the baseline and sensitivity commands completed. The fresh AFINO raw-CSV request then failed with `curl: (28) Operation timed out after 60001 milliseconds with 0 bytes received`; the full failed output remains under the ignored local replay tree. The fixed input had been successfully obtained independently earlier; we will retry the public download and keep the failure rather than treating the initial replay as successful.

The second complete-script attempt timed out at the same URL. A separate read-only request to that exact fixed raw URL then returned HTTP 200, 176,762 bytes with the expected SHA-256 `9304f14cc40f02994c3e1f7d34922ad1144c40a4fa40053d379e8716ee8e0443`; this fresh copy was placed into the clean tree. Both failed complete logs and their fetch logs remain in the replay directory.

## 2027-01-01T12:41–12:44Z · Exact full-sample rank bounds and tipping thresholds

At the coordinator's explicit instruction, copied `verify14240_rank.py` into `submission/` and ran `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B submission/verify14240_rank.py . verification/inputs/2610.39866v1.pdf submission/solar-rank.json`. The saved output is byte-identical to the coordinator's reference, SHA-256 `122145e10cdf7dd04ea9a9b0e9a19cac5996d1cf900c0dbd71e51e7c6ac9ab70`. The ranking program SHA-256 is `c8726fd4ec53b7bea4bda27924b0018f12d6d99233c2fe015c64543704406bfe`. With global weight ratio two, the all-18 low-band maximum scores are −1/19 and −13/293; for 17 P1-bearing events, −29/269 and −20/247. The four-band common-13 maxima are −6/37, −5/74, −4/33 and −13/37. At ratio three the all-18 low-band upper values are +46/537 and +8/95. Period results were independently retained and do not share the same bound.

Copied the coordinator's independently designed `verify14240_threshold.py` and ran `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B submission/verify14240_threshold.py verification/inputs/2610.39866v1.pdf submission/solar-threshold.json`; its output is byte-identical to the coordinator's reference, SHA-256 `36a2299a617f9992299f2f76fc854465940eda706b0c7419d01bce4302c697ab`. For the 18 listed events the first nonnegative ratios are 2.3720207663810817 and 2.319670748434179; excluding the explicitly No-QPP row yields 2.737862036731614 and 2.5705625319186325. The program uses independent PDF parsing, exhaustive strict rank placements and integer cross-products, with exact algebraic root checks. These are finite-sample sharp extrema conditional on the given ranks and assumed weights, not estimates of observational selection or evidence of a common phase. See `submission/rank_derivation.md` for proofs and `goes/rank_interpretation.md` for an independent reading and the physical-presence caveat.

The optional `submission/fetch_references.py` was then run against all six version-pinned arXiv PDFs; each downloaded digest matched the original source snapshot. The 2023 white paper is version 2, confirmed by comparing versioned PDFs and the original downloaded hash. Hash output is retained in `verification/references-check.log`.

At 2027-01-01T12:49Z a new complete clean replay began in a fresh topic-local directory containing the staged public package but no `.git`, `issue.md`, parent project or credentials. Since two prior automated requests to the fixed AFINO endpoint timed out, the publicly downloaded AFINO and NOAA inputs were pre-seeded into that tree; every one is independently SHA-256 checked by the package before analysis. The same applies to the two pinned HEL1OS inputs. The run uses `env -i`, an explicit Python interpreter with NumPy/SciPy and one BLAS/OMP thread; no network or machine alias is needed after inputs are provided. Its full output will be recorded as `check_output.txt` after completion.

At 2027-01-01T12:51:16Z the clean run exited zero. It recalculated the full table/figure audit, the exact rank scores, all four independent exhaustive tipping thresholds, the older geometric-mean sensitivity analysis, NOAA/AFINO catalogue and injections, independent TeX/weight enumeration, independent catalogue and time-domain GOES checks, and expected-value assertions. The initial 1,455-line output had SHA-256 `e217689ce67de5fb3bbeefb1dff515d98c3e73e87127a5b112bb084faa4d24b4`; `check_output.txt` subsequently appends the separate independent rank audit. The two failed online-fetch attempts remain in the local ignored replay tree; data were seeded from the earlier successful public downloads and independently hash-checked, so the successful replay demonstrates self-contained offline computation after input provisioning, not a successful automatic download of every file on that attempt.

## 2027-01-01T12:53Z · Independent rank audits

`baseline/rank_independent.py` independently reproduced 128 upper extrema and checked 384 explicit weight configurations by a weak-order dynamic program; its four first-root certificates agree with the full-placement implementation. For the 18-event counterfactual at Gamma=3, a shared weight assignment in the two bands produces simultaneous positive scores 20/417 and 28/417; this is a single joint stress-test witness, not two independent measurements. Details and explicit assignments are in `baseline/rank_independent_review.md`.

`survey/rank_bruteforce.py` checked 409 small instances against full weak-order enumeration, including tied host class, tied observed depths, and up to three missing values: 1,636 endpoint comparisons and 138 interior-weight grid checks matched. `survey/rank_actual_witness.py` independently reconstructed all 256 published extrema witnesses and each actual threshold polynomial. It also found unsupported generic edge cases in the coordinator's programs: all-missing inputs, linear or exactly bracket-grid tipping roots, and tangential roots can fail assertions. The four actual table certificates do not encounter these cases; `submission/rank_derivation.md` limits the implementation's scope rather than claiming a general-purpose solver.

The independent small-case and witness programs were also rerun successfully in the clean tree with the author source as an explicit SHA-checked input and no issue file, Git metadata, parent checkout, credentials or `PYTHONPATH`. Their result was appended to `check_output.txt`; the final 1,480-line file has SHA-256 `7d52c413a7664290b0f80ee770495b71b6dad03f3a9a586db1b09a3c6a78a468`.

Before committing, the default `git diff --cached --check` reported carriage-return line endings in the CSV outputs as trailing whitespace. These are the CSV writer's original CRLF records, including the retained failed-run records; no data were altered. Rechecking with `git -c core.whitespace=cr-at-eol diff --cached --check` passed. The issue draft contains exactly 18 official headings and four unticked confirmations.

## 2027-01-01 13:00–13:03 UTC · Rebuild after withholding generated GOES data

The coordinator archived the research revision 052f6c2, seeded only the two fixed HEL1OS inputs and nine mandatory GOES source files, moved the entire generated GOES results directory out of that copy, and ran `sh verification/run_checks.sh` with the stated single-thread environment. The first attempt failed after 64 s in baseline/independent_goes_checks.py. Its cross-check read results/injection_recovery.csv from the historical heuristic run, while the normal script regenerated only calibrated injections. Nine products including both exact rank analyses already matched bytewise. The HTML cross-check field also differed because that first run omitted the optional snapshot. Added an explicit invocation of inject_goes.py in goes/run_all.sh to regenerate its two source products. The next test also seeds the optional checksummed HTML for byte comparison. Historical uncalibrated injections retain their exploratory status.

## 2027-01-01T16:52Z · Shared two-band ratio certificate

The requested Astra pass tested one global event-weight vector shared by the
8--11 and 11--14 keV P1 depth scores. I added `baseline/joint_ratio.py` and its
JSON output. At `Gamma=5/2`, weights are encoded as integer units 2 or 5. For
each of the `2^18` corners, the script independently optimizes every missing
rank over the observed-value gaps in each band. The exact maximum of the
scalarized numerator `2*N_8-11 + N_11-14` is `-5` integer units. Because every
interior weight vector is a positive multi-affine interpolation of the corner
vectors, the same strict scalar bound rules out an interior point with both
numerators nonnegative. This addresses the multi-objective interior issue that
separate endpoint optimizations do not settle.

A shared explicit witness at `Gamma=51/20=2.55` upweights events
`2,3,7,11,15,16,18`, puts event 11 below every reported depth and event 7 above
every reported depth in both bands, and gives exact taus `331/155161` and
`9/155161`. The common threshold is thus strictly above 2.5 and at most 2.55.
The exact minimum remains open because the lower and upper certificates do not
prove that the first joint feasible point is a corner. Reproduction command:
`PYTHONPATH=/tmp/work OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 baseline/joint_ratio.py`.

Initial attempts to run the verifier with `/usr/bin/python3` failed because the
sandbox interpreter had no NumPy. The successful run used the existing local
NumPy 2.2.6 package under `/tmp/work` with the `PYTHONPATH` shown
above. No files outside `PC-14240` were modified.

## 2027-01-01T16:55Z · Exploratory sharpening of the shared threshold

After the exact `(2.5, 2.55]` certificate, I scanned the scalarized corner
upper envelope numerically. At each Gamma, for every event-weight corner I
computed the independently gap-optimized low-band numerators and minimized
`max_v [lambda*N_8-11(v)+(1-lambda)*N_11-14(v)]` over `lambda` on a fine grid.
Near Gamma 2.5 the active corner has upweighted events
`3,5,7,11,16,18`, with band numerators
`(11*t^2+7*t-38, 11*t^2+9*t-34)` for `t=Gamma-1`; a second active corner has
`(19*t^2+t-38, 11*t^2-3*t-34)`. Equating the two scalarized values and zero
produces the exploratory cubic `44*t^3 + 69*t^2 - 121*t - 126 = 0`, whose
positive root is `t≈1.50972508459`, or `Gamma≈2.50972508459`.

This scan is retained as a hypothesis only. It used floating-point arrays and a
lambda grid, and I did not certify every corner/completion switch with exact
algebraic interval arithmetic or prove that no different interior joint point
appears before the candidate. The published issue result therefore retains the
rigorous `(2.5, 2.55]` bracket from `joint_ratio.py`.

## 2027-01-01T17:05Z · Independent shared-vector replay

Added `verification/check_joint_ratio.py` without importing the baseline PDF
parser. It loads `submission/verify14240_threshold.py::read_pdf`, which parses
`verification/inputs/2610.39866v1.pdf` with `pdftotext` and checks the pinned
SHA-256. For each low band, the replay independently enumerates all 306 ordered
insertions of missing IDs 7 and 11 and evaluates the same aligned `2^18`
weight corners using integer weight units 2 and 5. The exact maximum of
`2*N_8-11 + N_11-14` is `-5`, with lower-certificate corner upweighted events
`3,5,7,11,16,18` and slots `(17,0)` for events `(7,11)`.

The replay then checks the common `Gamma=51/20` witness with Fraction
arithmetic. Upweighted events are `2,3,7,11,15,16,18`, event 11 is inserted
below all reported depths and event 7 above them in both bands, and the exact
taus are `331/155161` and `9/155161`. Both `baseline/joint_ratio.py` and the
README examples now default to the pinned
`verification/inputs/2610.39866v1.pdf` path. Successful replay commands were:

`PYTHONPATH=/tmp/work OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B baseline/joint_ratio.py --pdf verification/inputs/2610.39866v1.pdf --output verification/work/joint_ratio_baseline.json`

`PYTHONPATH=/tmp/work OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B verification/check_joint_ratio.py --pdf verification/inputs/2610.39866v1.pdf --output verification/work/joint_ratio_independent.json`

The first attempt to run the independent replay with the original pair-product
matrix exceeded the 30-second tool window before writing output. I replaced it
with an equivalent integer interaction decomposition by observed pairs and
missing-event gaps. The completed replay ran in about four seconds and passed
all assertions. No files outside `PC-14240` were modified.
