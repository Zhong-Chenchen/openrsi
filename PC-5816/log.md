# PC-5816 research log

## 2027-01-01T13:21:58+00:00 · Selection

At 2027-01-01T13:07:23.761350+00:00 the coordinator checked the official statement, accepted index, record graph, status and all-state GitHub issue search with `python3 -B research/submission-refresh/refresh_five.py round13`. There were no direct issue matches, listed results or linked threads for this problem. The local source snapshot is `research/submission-refresh/round13/refresh-20270101T130716Z`. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-005816/) · [Participation instructions](https://openrsi.foundation/openrsi-physics/join.txt)

## 2027-01-01T21:57:08+08:00 · Source/identity and sigma audit

Opened the round-13 `2412.19665.source` archive (`cosmo.tex`, 41-source table) and the
cached public arXiv copies of 2411.02488, 1305.2447, 1305.2946, 2602.06116,
astro-ph/0610719 and 2508.14304. SHA256 values and public URLs are recorded in
`source_audit.md`; all values were checked against the actual table text after hashing.
Cross-matching names, aliases, J2000 coordinates and redshifts yields 14 useful
intersections (13 in the 2411 IFU sample plus 3C 390.3 in the older tables) and 27
RM objects with no direct stellar-dispersion value in the opened sources. The audit
records aperture-integrated versus spatially resolved definitions, direct stellar
absorption measurements, NIR/optical differences and duplicate imported values; no
missing sigma was imputed. Read-only commands and failed DNS attempts remain in the
round-13 requests log.

At 2027-01-01T22:12:40+08:00, a machine check found that the TeX footnote markers
were literal `\tnote{b/c}` strings rather than tab characters. `src/extract_inputs.py`
was corrected to strip the literal marker, then rerun with
`python3 -B src/extract_inputs.py`; the regenerated
`data/agn_table.csv` has 41 normalized names and maps Zw 229-015 correctly.
`python3 -B src/run_analysis.py` was rerun successfully
(exit 0, seed 5816); `results/analysis.json` now reports 14 sigma intersections and
`results/match_audit.csv` marks Zw229-015 as available.
The first attempt with system `python3 -B src/run_analysis.py` failed immediately
with `ModuleNotFoundError: No module named 'numpy'`; the complete failure record is
retained in `results/run_analysis_system_python_failed.txt` before the successful
swift-environment replay.

## 2027-01-01T22:03:00+08:00 · Baseline extraction and first replay

Command: tar -xOzf ../research/submission-refresh/round13/sources/2412.19665.source cosmo.tex > data/raw/cosmo.tex; SHA256 800095f550151388479d6544fd20433fbfe5522a67b935f7abbf23e072330cff. The parser src/extract_inputs.py extracted 41 rows from printed Table I and retained source line numbers, flux errors, and both asymmetric lag errors. A first system-Python attempt failed with ModuleNotFoundError: numpy; stderr is retained in results/run_analysis_system_python_failed.txt. All numerical runs thereafter used python3.

The D'Agostini replay used seed 5816, flat H0=70 and Omega_m=0.30, with first-order log-lag error propagation. The four point fits were (Ha,Ha) (2.35693,0.58393,0.24225), (Ha,5100) (1.56147,0.51485,0.26924), (Hb,Ha) (2.15970,0.60489,0.22607), and (Hb,5100) (1.39445,0.57271,0.24926), where each tuple is beta, gamma, sigma_int. These are within the fixed-cosmology replay tolerance of the published flat-Lambda-CDM posterior means.

## 2027-01-01T22:09:00+08:00 · Footnote normalization and independent proxy

The source table contains literal TeX \\tnote{b/c} markers. The parser was corrected to strip those markers rather than a tab character; Zw229-015 then matched the sigma table. The clean input has 41 rows, 14 sigma intersections and 27 explicit missing rows. The sigma proxy uses the 2411.02488 bulge-aperture values for 13 rows and the single 1305.2447 optical value for 3C 390.3, with no duplicate literature counting.

The independent mass calibration is alpha=8.53, beta=4.53 and 0.34 dex scatter from 2411.02488 Table 5 row (i). Paired bootstrap seed 5816 draws source rows, lag/flux errors, sigma errors and calibration scatter. Point/median/[16,84] slopes are Ha-Ha -0.263/-0.240/[-0.300,-0.182], Ha-5100 -0.299/-0.273/[-0.346,-0.204], Hb-Ha -0.236/-0.215/[-0.284,-0.155], and Hb-5100 -0.298/-0.267/[-0.342,-0.201]. Sigma-proxy Spearman rho values are -0.160, -0.187, -0.209 and -0.213; all p-values exceed 0.46.

## 2027-01-01T22:17:00+08:00 · Covariance limits and validation

Copied round-12 2610.41594 text into data/raw/2610.41594.txt (public PDF SHA fea6f86b6f4eb3977ad5dc1de0630b23e8d3ff0e036c04f3b829af1e02390b4a) because it is a viewing-angle/lag-systematics source rather than an independent sigma table. src/validate.py independently optimized the four likelihoods with differential evolution; maximum point difference from the primary solver was 0.00173. Leave-one-source-out gamma ranges and the exact Cov(y-gamma x, log L5100-y_Hbeta-2 log DeltaV) decomposition are in results/validation.json. Per-object H-beta line widths and covariance matrices are absent from the opened archive, so the reverberation correction is recorded as a partial-identification bound, not estimated.

## 2027-01-01T22:20:00+08:00 · Clean replay

The complete replay is in check_output.txt: extraction, baseline analysis, independent validation, sha256sum -c data/raw/SHA256SUMS, assertions (n_all=41, n_sigma=14, Zw229=True) and git diff --check all exit 0. No network, private cache, outer-project path or unpublished data is required by the replay scripts.

## 2027-01-01T14:27:20Z · Final packaging audit

Checked all tracked work for absolute filesystem paths, placeholder timestamps, and whitespace errors. No absolute paths or placeholder tokens occur in the public README, submission, data, results, scripts, or check output; source_audit retains only relative evidence paths as an internal provenance record. Updated the issue result to state the four controlled sigma-proxy slopes, their non-significant negative signs, calibration-scatter attenuation, and the missing line-width covariance partial-identification limit.

Replayed extraction, analysis, validation, raw SHA256 checks and assertions once more in check_output.txt. The replay reports n_all=41, n_sigma=14, Zw229=True, and exits zero; git diff --check also exits zero. No files were published or pushed.

## 2027-01-01T15:36:25Z · Round-14 review corrections

The round-14 independent replay of revision 0a665ca is preserved under the external review snapshot and identified two invalid current interpretations: the old slope bootstrap perturbed a fixed 14-source set with independent 5100/proxy noise, and validation used the sum of two H-beta lag errors plus an H-beta scale for H-alpha. The old files are preserved locally as results/history_analysis_0a665ca.json, results/history_validation_0a665ca.json, history_run_analysis_0a665ca.py and history_validate_0a665ca.py; their slope intervals are historical and superseded.

Current src/run_analysis.py now writes LF CSVs explicitly, computes exact FWL controlled slopes, lists numerator/denominator terms and leave-one-object-out slopes, and separates 2000-repetition source-only identity bootstrap, paired source+shared-measurement bootstrap, and fixed-source measurement pressure. A paired repetition draws one L-Halpha, L5100, Halpha-lag, Hbeta-lag, sigma and calibration vector per original identity, then reuses that vector for every repeated identity in the resample. The same L5100 draw is used by the control and lambda proxy.

Current src/validate.py uses per-object variables (log F_Halpha, log F5100, log tau_Halpha, log tau_Hbeta, log DeltaV_Hbeta). It uses the mean of upper/lower propagated lag errors, computes a^T Sigma b, the diagonal sum and the absolute unknown-cross-covariance bound, reports per-object and 14/41 summaries for sigma_v assumptions 0, 0.05 and 0.10 dex, and checks random PSD covariance matrices. The absence of released per-object line-width covariance remains an explicit limitation.

## 2027-01-01T15:36:25Z · Current replay state

The corrected scripts have run successfully with seed 5816: n_all=41, n_sigma_intersection=14, all 2000 slope repetitions have zero failures, lag sign branches are positive and audited, and the PSD bound checks report zero violation. README.md, derivation.md, submission/solution.md, issue.md, results/analysis.json, results/validation.json and check_output.txt are being synchronized to this revision before the new local commit. No download, publication or push is part of this correction.

## 2027-01-01T15:40:49Z · Corrected clean replay complete

The corrected clean replay in check_output.txt completed extraction, run_analysis.py, validate.py, raw SHA256 verification and assertions. It reports LF=True for both generated CSV tables, n_all=41, n_sigma=14, 2000/2000 successful repetitions for each of the three slope experiments, zero PSD-bound violations, and git diff --check success. The committed history files preserve the pre-review independent-noise results and the original failure records; those old interval numbers are explicitly marked historical and superseded.

## 2027-01-01 15:46 UTC · Coordinator closeout

From commit 072665e, the isolated coordinator ran src/extract_inputs.py, src/run_analysis.py and src/validate.py after moving the six reference files aside. All six regenerated products including results/summary_table.csv matched byte for byte. See research/submission-refresh/round14/replay-5816-20270101T154301Z/report.json. The README now documents what the optional download helper records and the separate manual hash comparison. The issue distinguishes the 14-source controlled slopes from the unadjusted rank tests. The local draft leaves contributor confirmation boxes open.

## 2027-01-01 16:12–16:38 UTC · Figure recovery, expanded cross-match and sign tests

Replayed the dc6314e baseline before changing it. Regenerated all six baseline outputs from the pinned archive. Every byte matched. The round-16 page, accepted-result index, record list, thread graph and all-state issue search checked at 16:05:03 UTC contained no competing entry. The official verification mode is expert.

From this project run `python3 -B results/figure_pilots/pilot1.py` and `python3 -B results/figure_pilots/pilot2.py` at revision 97a122a for the two historical runs. The first tested the marker order using printed and reconstructed luminosities. The second reused the bottom x coordinates for both rows and the original 14-source match. Its figure-based completion numbers are superseded. At 97a122a the four panels were decoded separately, the printed Spearman values were recovered and a 14-source weighted exhaustive calculation gave a joint completion radius 0.581912 dex. This historical pilot is superseded by expanded matching.

Reopened Winkel et al. (correcting the prior Woo attribution) Tables 3–5 with pdftotext -layout. Row (i) uses a galaxy-aperture reference. Switched to column 2 with its corresponding error. Matched PG1226+023 under its listed alias 3C 273, recovered six overlooked measurements by reading complete multi-line Grier Table 6 entries, and cross-checked repeated literature values against 1305.2946 Table 4 and astro-ph/0610719 Table 3. The old count of 14 did not cover those names. The intermediate 21-source set is now a named sensitivity subset.

The VizieR J/ApJ/805/96 request failed DNS and then HTTP 404, CDS FTP paths returned 404 and IOP 403. Retrieved arXiv:1502.01034 and read Table 1 and Fig. 1. The e-print tar had only figures and TeX. The SDSS-RM paper_data index linked the 38 MB FITS. Acquired it with curl --fail --location --max-time 90 and verified SHA-256 in data/source_manifest.csv. The initial Astropy import failed. Inspected the fixed FITS header then used struct to decode the pinned BINTABLE. All 11 SDSS names matched exactly. Seven positive dispersions produce 28 adopted sources. Three have an uncertainty flag. A separate sensitivity excludes all three. URL and metadata requests are retained in the external round-16 acquisition archive.

Run with Python 3.10.15 in the same science environment using the following commands.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B src/prepare_figure.py --archive ../research/submission-refresh/round13/sources/2412.19665.source
python3 -B src/extract_inputs.py
python3 -B src/check_sdss.py --fits ../research/submission-refresh/round16/table1_apj.fits
python3 -B src/run_analysis.py
python3 -B src/validate.py
python3 -B src/paired_masses.py > results/paired_masses.json
python3 -B src/check_paired.py
```

The baseline uses seed 5816 and 400 likelihood resamples. Three 2,000-draw tests and a separate 10,000-draw stratified pairs experiment (581601) are documented in submission/paired_masses.md. Full first-order error subtraction failed the positive-definite test in both Hβ relations. Those fits are null in the output. A subsequent run also recorded the identifiable shared-flux-only sensitivity. All eight ratio checks passed direct C++17 exhaustive validation below the predicted boundary and a direct three-column weighted witness above. For the 13 remaining proxies the simultaneous radius is 0.6423594005 dex, independently reconstructed to 2e−8. Hβ/5100 on the 28 objects changes by +0.116984 under the mass switch, and changes by −0.0631 on the 25 without a warning. Full outputs are recorded in check_output.txt, results/ and the isolated replay logs. Native event files and previous experiments remain in the local research archive.
