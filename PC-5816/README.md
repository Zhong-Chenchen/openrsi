# PC-5816 · How Balmer lag slopes change with the mass estimator

For 28 of 41 nuclei we can now compare the paper's plotted reverberation Eddington ratios and an independently constructed stellar-dispersion proxy at fixed luminosity. In the Hβ / 5100 Å relation the controlled slope changes from −0.25802 to −0.14104. Dropping the three SDSS dispersion error warnings changes the same comparison to −0.19177 versus −0.25489. The direction of the difference depends on the measurement subset.

[Paired comparison, selection proof and completion bounds](submission/paired_masses.md) · [Inputs](data/README.md) · [Full numerical results](results/paired_masses.json) · [Checks](check_output.txt) · [Log](log.md)

## Baseline

The baseline uses the 41 objects in Table I of Cao et al. (arXiv:2412.19665). Replaying the paper's D'Agostini likelihood with fluxes, peculiar-velocity-corrected redshifts, asymmetric lag errors, and a flat H0=70, Omega_m=0.30 distance gives:

| relation | beta | gamma | intrinsic scatter | published flat-Lambda-CDM value |
|---|---:|---:|---:|---|
| H-alpha lag vs broad H-alpha | 2.357 | 0.584 | 0.242 | 2.336, 0.571, 0.263 |
| H-alpha lag vs L5100 | 1.561 | 0.515 | 0.269 | 1.601, 0.543, 0.285 |
| H-beta lag vs broad H-alpha | 2.160 | 0.605 | 0.226 | 2.184, 0.616, 0.248 |
| H-beta lag vs L5100 | 1.394 | 0.573 | 0.249 | 1.408, 0.584, 0.271 |

The small differences from the published posterior means are expected because the paper varied cosmological parameters in the MCMC, while this replay fixes the stated flat baseline. Baseline-fit bootstrap results are in `results/analysis.json` and `results/baseline_fits.csv`.

## New measurements and checks

The [cross-match](source_audit.md) uses 14 IFU values (Winkel et al.), 7 additional literature rows (Grier et al.) and 7 SDSS-RM fibre measurements (Shen et al.). The central estimates are stellar mass proxies with the quiescent calibration in Winkel et al., Table 5(i). We measured no new spectra. Both Hβ regressions fail a full first-order variance subtraction, documented alongside the admissible shared-flux calculation. Paired resampling intervals for changes include zero.

For the 28 matched objects, the first global weight ratios permitting nonnegative stellar slopes are 2.38047, 2.65873, 1.89751 and 2.11040 in the table order above. An independent enumeration checks all 268,435,456 assignments per fit. With the 28 measured proxies fixed and the 13 remaining log ratios centered on their plotted values, a common completion needs at least 0.6423594 dex of maximum displacement to make all four slopes nonnegative. The model places no observed upper bound on those displacements.

## Reproduction

Use Python 3.10+, the packages below, qpdf and a C++17 compiler named g++. The preparation script restores the two specific Cao source members. The SDSS audit reads the author-hosted Table 1 FITS file. Both verify SHA-256. For an offline replay add `--archive PATH` and `--fits PATH` to the respective commands. Run from this directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -m pip install -r requirements.txt
python3 -B src/prepare_figure.py
python3 -B src/extract_inputs.py
python3 -B src/check_sdss.py
python3 -B src/run_analysis.py
python3 -B src/validate.py
python3 -B src/paired_masses.py > results/paired_masses.json
python3 -B src/check_paired.py
```

The 14-object pilot in historical revision 97a122a used incomplete matching. Its historical 14 objects differ from the current 14-IFU subset. The local research archive preserves failures and earlier estimates. The current regression, SDSS and bounds checks are above. Physics Commons uses expert review for this problem.

Public sources actually opened are arXiv:2412.19665, arXiv:2411.02488, arXiv:1502.01034, arXiv:1305.2447, arXiv:1305.2946, arXiv:2602.06116, arXiv:2508.14304, arXiv:astro-ph/0610719, arXiv:2306.16683, arXiv:2603.07047, and arXiv:2610.41594. The last two are aggregate BLR velocity/fundamental-plane and viewing-angle systematics papers; neither is used as an independent stellar-dispersion measurement.

## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
