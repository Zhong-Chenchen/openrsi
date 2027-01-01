# Baseline reproduction for PC-3819

This note records a deterministic first pass over the two primary data papers before any paired-offset decomposition. The literal TeX source archives were extracted under work/source_extract/2112 and work/source_extract/2512; no luminosity values were frozen from a reference cosmology in the fitting code. All quantities used in the fits are reconstructed from the tabulated observed flux, redshift, lag, and measurement errors.

## Sources and provenance

* The fixed 2112.00052.source archive from source_manifest.json was verified and extracted to work/source_extract/2112/main.tex by submission/code/prepare_sources.py. Its appendix longtable is the 118-row H-beta QSO sample. The source states that fluxes were inferred at H0=70, Omega_m=0.3, Omega_Lambda=0.7, that lags are rest-frame, and gives the symmetrized lag uncertainty in parentheses.
* The fixed 2512.13345.source archive from source_manifest.json was verified and extracted to work/source_extract/2512/apssamp.tex. Its Average Scheme Table II is split across two TeX tabular blocks (lines 340--413 and 428--486 in the extracted file), with 113 distinct AGN rows. The source says the tabulated luminosities use H0=72, Omega_m=0.3, while AGN-only fits fix H0=70; the code therefore recomputes luminosity from observed flux at every trial cosmology.
* The plain text versions and PDFs are retained in the optional local source cache for independent visual/text checking. The exact extracted source files, line numbers, parser input, and generated CSV are retained in this directory.

## Reproduction command and environment

From the repository root:

    cd PC-3819
    python3 baseline_repro.py

The recorded run used Python 3.10 with NumPy 2.0.1 and SciPy 1.14.1; any Python 3 environment with compatible NumPy and SciPy can replay it. It writes work/baseline/table_2112_118.csv, work/baseline/table_2512_113.csv, and work/baseline/baseline_summary.json. If the optional TeX extraction is absent, it reads the tracked submission/data/table_2112_118.csv and table_2512_113.csv instead, so a clean release checkout remains runnable. The optimizer is deterministic (Nelder-Mead followed by bounded L-BFGS-B); there is no random seed because no Monte Carlo sampling is used in this audit fit. The command was run on 2027-01-01 (Asia/Shanghai); the original shell output and failed exploratory scripts are preserved under work/.

## Source-table checks

| source | rows | complete luminosity proxies | missing proxy rows | split/check |
|---|---:|---:|---:|---|
| 2112.00052 | 118 | 118 (F5100) | 0 | 59 low-R_Fe (R_Fe <= 0.655), 59 high-R_Fe |
| 2512.13345 | 113 | 113 F5100; 100 H-beta; 100 [O III] | 13 (the latter two proxies) | the 13 rows are retained with NaN and not silently dropped from the 113-row CSV |

The 2112 parser also recomputes the Barlow symmetrization from the printed lower/upper lag errors. The printed parenthesized errors are rounded to 0.1 day; the largest absolute difference between the recomputation and the printed value is 0.0499 day. The fit uses the printed symmetrized error, as specified by that paper.

## Likelihood implemented

For each trial flat Lambda-CDM matter density Omega_m, the code evaluates

    log10 L = log10(4 pi) + 2 log10[D_L(z; Omega_m,H0) in cm] + log10 F.

The radius-luminosity mean is mu = beta + gamma (log10 L - pivot), with pivot 44 for F5100 and pivot 42 for the H-beta and [O III] luminosities in 2512.13345. The log likelihood is

    -2 ln L = sum_i [ (log10(tau_i)-mu_i)^2/s_i^2 + ln(2 pi s_i^2) ].

For 2112, s_i^2 = sigma_logtau^2 + gamma^2 sigma_logF^2 + sigma_ext^2 using its printed symmetrized lag uncertainty. For 2512, the source explicitly requests the upper lag error when mu_i > log10(tau_i) and the lower error otherwise; the baseline implementation follows this directional rule, converts the selected day error to a first-order log10 error, and adds the flux and intrinsic-scatter terms in quadrature. The directional rule is exposed in baseline_repro.py and the symmetric first-order values are retained in the CSV for auditing.

## Numerical baseline

The following are the code's free-Omega flat-LCDM maximum-likelihood values. The 2112 values are close to the published Table 2 unmarginalized values; the 2512 F5100 values reproduce its reported likelihood to rounding. sigma is the intrinsic log scatter and -2lnL includes the Gaussian normalization term.

| dataset | N | Omega_m | beta | gamma | sigma | -2 ln L (code) | source Table value (where printed) |
|---|---:|---:|---:|---:|---:|---:|---|
| 2112 all, 2-param | 118 | 0.999999 | 1.36069 | 0.42048 | 0.23264 | 17.9912 | Table 2: 0.998, 1.361, 0.422, 0.231, 17.52 |
| 2112 all, 3-param R_Fe | 118 | 0.999999 | 1.56278 | 0.44963 | 0.20927 | -2.9744 | Table 2: 0.998, 1.558, 0.448, k=-0.264, sigma=0.210, -1.20 |
| 2112 low-R_Fe, 2-param | 59 | 0.999999 | 1.46019 | 0.47105 | 0.20517 | -4.5853 | Table 2: 0.999, 1.461, 0.471, 0.206, -5.20 |
| 2112 high-R_Fe, 2-param | 59 | 0.999999 | 1.26571 | 0.38323 | 0.22106 | 5.2697 | Table 2: 0.999, 1.266, 0.383, 0.220, 5.32 |
| 2112 low-R_Fe, 3-param | 59 | 0.999999 | 1.59444 | 0.47402 | 0.20007 | -6.8084 | Table 2: beta 1.583, gamma 0.479, k=-0.272, sigma 0.198, -7.00 |
| 2112 high-R_Fe, 3-param | 59 | 0.999999 | 1.46278 | 0.41154 | 0.21436 | 1.9232 | Table 2: beta 1.421, gamma 0.404, k=-0.150, sigma 0.213, 3.10 |
| 2112 all, fixed Omega_m=0.3 | 118 | 0.3 (fixed) | 1.32456 | 0.40201 | 0.23779 | 22.7089 | paper footnote fit: beta 1.349, gamma 0.421, sigma 0.237 (different original-cosmology flux check) |
| 2512 tau-F5100 | 113 | 0.999998 | 1.38971 | 0.45339 | 0.16453 | -28.4969 | Table BFP: beta 1.383, gamma 0.453, sigma 0.166, -28.51 |
| 2512 tau-F_Hbeta | 100 | 0.999999 | 1.26312 | 0.46534 | 0.17863 | -10.1150 | Table BFP prints beta 1.275, gamma 0.475, sigma 0.152, -32.12 |
| 2512 tau-F_[O III] | 100 | 0.42888 | 1.44124 | 0.45424 | 0.26459 | 43.6495 | Table BFP prints beta 1.462, gamma 0.519, sigma 0.245, 28.14 |

The first, second, and third 2512 fits use the same 113-row table with rows missing the relevant line flux removed only for that proxy (100 rows for each of the two line-luminosity relations). The 13 missing rows are explicitly listed in the CSV via NaN values: MCG+04-22-042, Mrk1392, Mrk50, Mrk6, Mrk704, NPM1G+27.0587, PG1402+261, PG2209+184, RBS1303, RBS1917, RXJ2044.0+2833, Zw229-015, and Zw535-012.

## Reconciliation and limits

The 2112 baseline is reproducible to the printed precision for the radius-luminosity parameters; the small -2lnL difference is consistent with rounded source errors and optimizer/objective details. The 2512 F5100 fit reproduces the printed likelihood (-28.50 versus -28.51) and scatter to 0.002. The 2512 H-beta and [O III] line-proxy fits do not reproduce the printed Table BFP likelihood/parameters under the TeX-stated likelihood and the literal Table II rows: changing between directional and symmetric first-order log-lag errors, using tabulated H0=72 luminosities, or fixing Omega_m=0.3 does not remove the discrepancy. These are preserved as explicit failed reconciliation records (work/debug_*.py) rather than being hidden. The discrepancy must be resolved before using the line-proxy numbers as a claimed increment; the source table and code currently support only the identifiable row counts and the F5100 baseline.

The fit is a maximum-likelihood audit, not a posterior or a claim of a new cosmological constraint. In particular, the Omega_m maximum at the upper prior edge is a boundary maximum, so it is not evidence for a significant high-density cosmology. H0 is fixed in AGN-only fits because beta-H0 is degenerate, and no luminosity inferred under a reference cosmology is frozen during optimization.

### Original 2112 offset diagnostic

To keep the original paper's definition separate from the simultaneous fit, work/offset_canonical.py evaluates Delta log tau = log10(tau_obs/tau_R-L) against the canonical Bentz-style relation beta=1.527, gamma=0.533 (the usual relation used for the paper's plotted offset), with flux-derived luminosities at Omega_m=0.998. The full sample gives slope -0.3029 +/- 0.0538 and Spearman rho=-0.4201 (p=2.18e-6); low-R_Fe gives -0.2678 +/- 0.1884 (rho=-0.1344, p=0.31), and high-R_Fe gives -0.2876 +/- 0.0958 (rho=-0.3551, p=0.0058). The source text prints a full-sample slope -0.295 +/- 0.057 and quotes rho=+0.423; the sign difference is consistent with its plotting convention/absolute-rho reporting, while the slope and significance agree at the stated precision. This diagnostic is retained as an offset baseline, not treated as a cosmological acceleration measurement.

## Source archive entry point

Before this baseline command, an optional source build can be made with:

    python3 -B submission/code/prepare_sources.py --offline \
      --source-dir CACHE --output-dir submission/data/source_build

The builder verifies both source tar hashes, extracts main.tex and apssamp.tex safely, verifies the Grier PDF and pdftotext output, and writes a relative build manifest. The baseline and standalone replay consume tracked derived tables, so they do not depend on CACHE, a user directory or a missing outer checkout.
