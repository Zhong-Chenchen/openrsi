# PC-4017 — NGC 6752 sodium offset

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

## Restoring the input figure

From the PC-4017 directory obtain the pinned source and verify the EPS before running either analysis. An existing local archive named 1811.10626.source also works.

~~~sh
curl -fL --retry 3 https://arxiv.org/e-print/1811.10626v1 -o 1811.10626.source
tar -xOf 1811.10626.source f5.eps > submission/f5.eps
sh submission/verify_source.sh 1811.10626.source
~~~

This is a partial result based on the plotted measurements in Mucciarelli et al. (2019), Figure 5. For the plotted detections with [O/H] > −1.4 dex, the unadjusted AGB minus RGB mean [Na/H] is −0.1080 dex (18 AGB and 11 RGB points). A common-slope ordinary least squares regression on [O/H] gives −0.1387 dex, with a model-based 95% t interval of [−0.2065, −0.0709]. Leave-one-star-out estimates range from −0.1523 to −0.1258 dex. A stratified bootstrap gives [−0.1985, −0.0702]. These are sampling diagnostics on published point positions, conditional on the specified models, rather than complete observational uncertainty estimates.

The cancellation required by this regression is a differential sodium correction of +0.1387 dex (AGB minus RGB) if oxygen is unchanged. A differential oxygen correction also changes the inferred sodium intercept: with baseline group membership fixed, the required differential sodium correction is +0.1387 − 0.8750 dO dex, where dO is the AGB-minus-RGB oxygen correction in dex. Examples for dO = −0.05, 0, and +0.05 dex are +0.1824, +0.1387, and +0.0949 dex. These are algebraic requirements, not computed 3D NLTE corrections. A joint atmosphere/temperature correction could erase the regression difference, but neither its actual size nor an intrinsic abundance difference is identified by these plots. Actual corrected oxygen-based reselection, heterogeneous star-dependent corrections, and additional measurement covariance require individual measurements and atmospheric calculations. A parameterized reselection sensitivity analysis is given below.

## Method and scope

The original author's arXiv source archive contains `f5.eps`, restored in `submission/` by the commands above. The script extracts each filled square and circle as the bounding-box center of its polygon, separates colors, and maps the plot axes linearly. The separate open RGB square denotes an oxygen upper limit and is excluded. Although the original UVES samples comprise 19 AGB and 14 RGB stars, the figure has 18 filled AGB markers and 13 filled RGB markers. One plotted RGB point is an upper limit. Overlap or missing values in a figure cannot be ruled out from plotted counts alone, and no stellar IDs are assigned.

The recovered values are figure coordinates, not an independent electronic abundance table. Axis coordinates are −1.95 to −0.75 in [O/H] and −2.25 to −1.05 in [Na/H], with EPS plot corners (328,306) and (2261,2261). Rounding, digitization and overplotting are not in the confidence intervals. Both samples use the paper's (V−K) temperature scale and 1D NLTE sodium analysis. The cited 100 K shift relates to the average difference in *temperature scales* for AGB stars and is not a measured sodium correction. Fe I sensitivity cannot be substituted for sodium sensitivity. Lapenna et al. study the same original targets but use a different temperature scale and sodium correction prescription, and individual point correspondence is not established.

The primary regression is Na = intercept + slope × ([O/H]+1.2) + coefficient × I(AGB), on detected points whose plotted [O/H] > −1.4. It has residual standard error for the AGB coefficient 0.0330 dex with 26 degrees of freedom. The selected O ranges are AGB [−1.3798, −0.9300] and RGB [−1.3298, −0.9400]. An interaction model gives the AGB−RGB difference −0.1718 dex at [O/H]=−1.2, with slopes −0.7320 and −1.1689 dex/dex respectively. Its slope difference is +0.4369 ± 0.2382 standard error. These are descriptive fits with different assumptions, not independent physical measurements.

Threshold scans are printed by the program. At thresholds −1.50 and −1.30, one figure point is within 0.0001 dex of the cutoff. Its membership is sensitive to rounding and axis calibration, so those two rows are illustrative rather than stable exact-cut results. At the requested −1.4 cutoff the nearest marker is 0.0202 dex away. The common-slope model assumes the plotted oxygen values are fixed covariates and uses independent, homoscedastic residuals for its t interval. The bootstrap resamples stars within groups, but cannot quantify common temperature, abundance, selection, or line-formation systematics. Figure 5 does not give individual errors or 3D calculations.

For the correction relation, write baseline response y and x as Na and O, group indicator g=1 for AGB, and fitted model y=a+b x+δg. If corrected coordinates are x'=x+cO,R+dO·g and y'=y+cNa,R+dNa·g, then the exact transformed regression is y'=a'+b x'+(δ+dNa−b dO)g on the same observations. Thus zero adjusted group coefficient requires dNa=−δ+b dO. This identity does not estimate either correction. It holds for group-constant shifts under the common-slope model, and need not hold for different individual corrections or changes in the sample.

## Reproduce

With Python 3, NumPy and SciPy installed, from the study directory run

```sh
python submission/analyze.py
```

`check_output.txt` records the complete program output. The seed is 4017 and the bootstrap uses 20,000 stratified resamples. There is no official machine checker for this expert-reviewed problem.

## Sources

- Mucciarelli et al., “Confirming the presence of second population stars and the iron discrepancy along the AGB of the globular cluster NGC 6752”, 2019, sections 2–4 and Fig. 5. https://arxiv.org/abs/1811.10626 (original arXiv source archive, `f5.eps`).
- Lapenna et al., “Lost and found: evidence of second generation stars along the asymptotic giant branch of the globular cluster NGC 6752”, 2016, sections 2–3 and Table 1. https://arxiv.org/abs/1606.09256
- Physics Commons PC-4017, statement and expert-review status. https://openrsi.foundation/openrsi-physics/commons/p/PC-004017/

## Reselection and temperature-response sensitivity

An independently written polygon scanner finds the same 31 filled points, matching the original printed coordinates within 0.000006 dex. The plot rectangle and calibration use the EPS frame and the Figure 5 axis labels, checked against the paper PDF. Both parsers share that calibration, so their agreement does not independently establish its accuracy. The red open square at (554,1829) is the oxygen upper limit and remains excluded.

The new script reselects every corrected detection using corrected [O/H] > −1.4, and refits the common-slope regression. For group-constant oxygen corrections (AGB, RGB) of (−0.05, 0) dex, 17 AGB and 11 RGB markers remain and the zero-coefficient sodium correction is +0.181524 dex. With (+0.05, 0), 18 and 11 remain and the boundary is +0.094938 dex. At a fixed +0.10 dex differential sodium correction, the respective adjusted coefficients are −0.081524 and +0.005062 dex. The sign therefore changes across these explicitly defined hypothetical corrections.

For an AGB oxygen shift d, zero RGB shift and strict reselection, the full piecewise-linear cancellation boundary over −0.12 < d < +0.12 is printed in `reselection_output.txt`. The nearest membership breakpoint is d = −0.0202018 dex. Over −0.0202018 < d < +0.12, the boundary is dNa = 0.1386860 − 0.8749632 d. On −0.0698655 < d < −0.0202018, it becomes dNa = 0.1367289 − 0.8958917 d. At each breakpoint the marker on the threshold is excluded. These are precise statements for the extracted coordinates and hypothetical group-constant shifts, conditional on the regression model.

For independent Gaussian oxygen perturbations of every plotted detection, a seeded 10,000-realization sensitivity experiment applies the perturbation before selection and refits. At sigma 0.04 dex, membership changes in 3,940/10,000 realizations and the coefficient's 2.5%, 50%, 97.5% quantiles are −0.161492, −0.134980, −0.109596 dex. These are simulation outcomes, not confidence intervals for the observations. Lapenna et al. Table 1 lists per-star [O/Fe II] errors of 0.01–0.07 dex for their AGB sample, motivating the scenario scale. That work used a different analysis and the plotted markers are not identified, so these errors cannot be assigned to the Figure 5 points or to the RGB sample. Independent Gaussian perturbations and zero Na–O error covariance are hypothetical.

The 2019 paper reports mean spectroscopic minus photometric temperature differences of −105 K for AGB and +1 K for RGB, a differential −106 K. To show the physical requirement without inventing a measured abundance response, the script treats the RGB oxygen shift as zero and parameterizes the differential AGB oxygen shift as −1.06 times a hypothetical oxygen response in dex per +100 K. It refits after reselection and reports the corresponding differential Na response required for cancellation. The table does not infer actual 3D NLTE corrections, measured temperature sensitivities, or stellar identities.

## Figure provenance and independent replay

`submission/f5.eps` is the original author-supplied Figure 5 from the arXiv source of Mucciarelli et al., arXiv:1811.10626v1. Its SHA-256 is `a74a75ae122dd6b436c13d707aa4c74d4f5be49b4df5f7e2d320eab836468ea9`. The previously downloaded source archive has SHA-256 `d9b17dae601c3c4d5d495f1d047db32f2827b942265c2d8de13212da1858e6d7`. Archive hashes can depend on transport packaging, so the figure hash and byte comparison are the authoritative checks. The third-party figure is retained solely as research source material, with no new license asserted.

From this study directory, `sh submission/verify_source.sh` downloads `https://arxiv.org/e-print/1811.10626v1`, extracts `f5.eps` to a temporary directory, verifies its SHA-256, and compares it byte for byte with the restored figure. For offline operation, pass a local copy of the source archive as the sole argument. After restoration the analysis runs offline. Run `python3 submission/reselection.py` to reproduce the full sensitivity output. Python 3, NumPy and SciPy are required for the original analysis, and Python 3 and NumPy for the reselection audit.

## Comparison at publication

Zhang [#19410](https://github.com/OpenRSI-Foundation/physics-commons/issues/19410) considers a reconstructed stellar sample with line-formation prescriptions and resampling. Here we use the published Figure 5 marker positions to derive the full piecewise cancellation boundary under differential oxygen shifts and reselection, conditional on the common-slope model. These estimates condition on different data and error models.
