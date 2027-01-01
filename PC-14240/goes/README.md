# GOES-15 catalog and real-lightcurve injection diagnostic

This is a limited, reproducible selection diagnostic for PC-14240. It does **not** estimate the intrinsic QPP population, solve the period–duration relation, reproduce Hayes et al.'s sample, or transfer a selection function to HEL1OS. All lightcurves are real GOES-15 1–8 Å measurements; synthetic sinusoids are added to them only for the response diagnostic.

## Data and provenance

* AFINO catalog source is the commit-pinned [`_data/afino_master_record.csv`](https://raw.githubusercontent.com/aringlis/AFINO/3cb495c80ea7e8ef27275ae46634c1db7aad1dbe/_data/afino_master_record.csv), SHA-256 `9304f14cc40f02994c3e1f7d34922ad1144c40a4fa40053d379e8716ee8e0443`. The actual author-maintained [catalog page](https://aringlis.github.io/AFINO/) identifies these rows as GOES flare searches, describes its Yes/No criteria, and asks users of the list to cite Inglis et al. (2015), DOI 10.1088/0004-637X/798/2/108, and Inglis et al. (2016), DOI 10.3847/1538-4357/833/2/284. It states that results are freely available for reference; no explicit general redistribution license was found, so do not silently assume one.
* `data/afino_20220601.html` is a saved rendered page. It was checked against all 854 rows of the fixed source on date, class, instrument, start and end, band, label, flags and period rounded to 0.1 s. It is optional for running: the source CSV is authoritative. Its optional checksum is `SHA256SUMS.optional`.
* Historical NOAA GOES-15 2-second (nominal) XRS operational CSV files are under `https://www.ncei.noaa.gov/data/goes-space-environment-monitor/access/full/2011/02/goes15/csv/`. Each fixed name and checksum is in `fetch_curves.sh` and `SHA256SUMS`. `B_FLUX` is 0.1–0.8 nm, `B_QUAL_FLAG` is zero for good data, and values are in W m⁻². We use the first eight distinct 2011 dates in the AFINO list: 2011-02-09, 13, 14, 15, 16, 18, 24, 28. NOAA describes its data as generally public domain and requests proper acknowledgement: [NOAA copyright notice](https://data.ngdc.noaa.gov/ngdcinfo/privacy.html), [GOES-1–15 instrument/data page](https://www.ncei.noaa.gov/products/goes-1-15/space-weather-instruments). The legacy operational irradiances are not presented as the newer science-quality calibration; relative modulation fractions here are invariant under a common multiplicative factor.

## Run

Requires Python, NumPy and SciPy; the recorded run used Python 3.10.19, NumPy 1.26.4, SciPy 1.15.3. Use a single CPU thread:

```sh
GOES_PYTHON=/path/to/python sh run_all.sh
```

`fetch_curves.sh` downloads the pinned catalog and eight explicitly named files and checks every SHA-256. A changed upstream NOAA file causes a checksum failure instead of silently changing results. It only accesses public endpoints. Results and command logs are under `results/`; `validate.py` checks reproducibility, zero-injection accounting, and that every processing path preserves the input series. `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, and `MKL_NUM_THREADS` are fixed to 1 by `run_all.sh`.

## Catalog findings

The fixed catalog contains 854 rows, 267 Yes and 587 No, spanning 2011-02-09 through 2022-05-25. Of these, 752 rows are reported M/X flares during 2011–2018; 723 have stated window duration ≥400 s (235 Yes, 488 No). This catalog uses an incompletely specified substantial-flare trigger; it is **not** an all-flares denominator, and the quoted GOES class has not been background-subtracted in our analysis. On those 723 rows, descriptive logistic regression of the Yes label on log₂(duration/600 s) and log₁₀(reported flux/10⁻⁵ W m⁻²) gives an odds ratio per tenfold flux of 2.20, with a 95% UTC-day-clustered sandwich interval 1.41–3.43; duration has odds ratio 1.09 per doubling (0.94–1.27). Models, covariates and selected-row flags are explicitly recorded in `results/catalogue_analysis.json`. These are label associations in this selected catalog; unmeasured confounding, trigger selection, and class errors prohibit a causal interpretation.

The catalog marks 23/235 Yes entries with its `B1` poor S1-fit flag. Excluding `S` or `B1` uniformly from both labels yields 645 rows, flux odds ratio 2.49 (1.49–4.18), duration odds ratio 1.19 (1.00–1.42). This is a post-fit filter, not a bias correction. Detected-only Spearman period vs. duration is 0.735 and period vs. reported flux 0.092; after the flag filter, 0.694 and −0.029. They are a consistency check, not an independent reproduction or a new period-scaling claim.

For comparison, Hayes et al. (2020), arXiv:2004.11775, started from 7,866 NOAA/HEK C1-and-higher events in 2011-02-01–2018-12-31, discarded background-subtracted B flares and windows shorter than 400 s, and analyzed 5,519 events in GOES 1–8 Å using a Fourier model-comparison test for 6–300 s. They found a detected period–duration Spearman coefficient 0.67, fitted exponent 0.67±0.03, and no detected period–class correlation. Their Appendix A tested 4,096 simulated flare combinations with a fixed 1% QPP signal and white noise; their conclusion was that the measured association was not fully explained by that simulation's selection effects. Their event cohort, criterion including goodness of fit, and background-corrected classes differ from this catalog. AFINO's S1-versus-both-alternatives ΔBIC criterion and flags are given on its page; we preserve the author's own Yes/No label rather than silently rewriting it.

## Measured-background response experiment

Fourteen catalog entries on the eight dates satisfy duration ≥400 s (4 Yes/10 No); all have sufficient unflagged GOES samples and no gaps larger than 4.2 s. The source cadence is approximately 2.048 s; linear interpolation puts them on a 2 s grid. The full catalog start–end window is used; for the ten events ≥800 s, a 400 s subset containing the peak is paired with the full window. A 32-phase, constant-amplitude sinusoid is added across each window at 16, 32, or 64 s. Its semi-amplitude is measured as a fraction of the **full-window peak minus the median of measurements 120–20 s before start**. The amplitudes are the explicit finite grid in `calibrated_injections.py`. This is not a damped train and it does not sample the full astrophysical QPP parameter distribution.

The detector subtracts a mean, optionally subtracts a reflected-boundary centered 30 s or 122 s boxcar, applies a Hann window and compares the largest neighboring Fourier-bin power with the median nearby sideband power. The threshold for the maximum over the three tested periods is calibrated separately for each observed window/filter using 1,024 stationary Gaussian colored-noise surrogates whose Fourier power is smoothed from that actual window; 1,024 independently generated surrogate draws per setting test the calibration. Seed 14240 and all numeric details are in `calibrated_injections.py`. The null preserves only a smoothed power spectrum, **not** the flare's nonstationary phase or deterministic morphology. It is not AFINO, and a fixed-period experiment is not an all-frequency blind QPP search.

Independent draws yielded 845/73,728 threshold exceedances (1.15%) *conditional on this fitted Gaussian surrogate family*. That is not a real-flare false-alarm measurement. Frequency-shifted, non-target controls in the actual data exceed threshold in 16/72 overlapping settings; restricting to the 14 full, raw event windows gives 3/14 on three dates. They can contain true signals as well as leakage, nonstationarity, and model error; the controls do not establish a quantitative false-positive probability, and the model cannot safely provide a population-selection correction.

An event whose baseline already exceeds threshold at the injected period is excluded from that period's threshold summary; it is **not** counted as recovered at zero injection. `first_grid_m50` means only the first tested amplitude for which at least 16 of the 32 injected phases exceed the conditional threshold. It is coarse and may be nonmonotone. In matched baseline-clear pairs, 400 s versus full raw windows change that first crossing by a median factor 3.0 for 16 s (6 pairs), 2.0 for 32 s (9 pairs), and 2.0 for 64 s (4 pairs). For 64 s the 30 s detrend/full raw ratio is median 3.0 in 10 pairs; the 122 s detrend ratio is median 1.0 in 9 pairs. Each comparison also changes observed background/phase, so it does not isolate duration or filter alone. Pairs share source days, no population significance is claimed, and the numbers are not universal completeness limits. Every pair, amplitude and baseline flag is recorded in `results/pair_comparisons.json` and `results/calibrated_injections.csv`.

An independent time-domain review subsequently found that three full-window,
64 s/30 s-detrend first-crossing amplitudes produce negative total flux for
all 32 injection phases; two occur in the ten-pair 30 s comparison. Omitting
any pair with a negative-flux phase at its first crossing gives median 2.0
for eight pairs, a post-hoc sensitivity check. Large grid amplitudes can also
produce negative flux in other settings. Such runs are numerical stress tests,
not physically valid observations. The review independently reran 8,064
time-domain amplitude–phase injections for one event and confirmed the saved
responses; see `../baseline/independent_goes_review.md`.

## Failure audit

An earlier pass accidentally mutated an input array view while mean-centering; `results/invalid_mutating_pass*` explicitly preserves those invalid results and they must not be used. The corrected code copies the array, asserts preservation, and has a regression test. `inject_goes.py` and its `injection_*` outputs are the earlier uncalibrated exploratory calculation, retained only as a record, not as evidence. The original `www.ngdc.noaa.gov` endpoint timed out, while the documented `www.ncei.noaa.gov` download succeeded. These limited diagnostics do not constrain damping, decay-phase-only QPPs, or released energy and loop scale.
