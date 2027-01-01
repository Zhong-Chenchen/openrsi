# Independent pixel audit of the OQMD scaling curves

**Fig. 5e gives a 5.6045-fold rise in the plotted H-test MAE**, from 0.29360 near 8,000 H-free training structures to 1.64549 eV/atom near 800,000. Rasterizing Supplementary Fig. 19 gives 5.6105. The corresponding dashed ID readouts fall from 0.09299 to 0.02014 eV/atom in Fig. 5e. These are digitizations of two presentations of the same study. The agreement tests readout accuracy. It supplies one published experiment and zero new training replicates.

## Source and scope

Inspected locally on 2026-12-29 16:53–17:03 UTC (2026-12-30 00:53–01:03 China Standard Time). The archived PDF has 31 physical pages and SHA-256 `62414499c28181d487d921f5f6c4d43de67e417f5a76ec122fd9ef78421c6b8a`. The audit uses the paper's rendered pixels, captions and text. It uses no OQMD records, per-structure labels, training code, or decoded PDF drawing commands. The source link identifies the local document. [arXiv:2406.06489, physical pp. 7–9 and 29–30](https://arxiv.org/pdf/2406.06489)

Physical p. 7 describes sampling from the 80% training portion in the leave-F-out example and showing one representative ID learning curve because the ID curves nearly coincide. The p. 8 caption identifies the OQMD panel, the orange H series and the ID comparison. The paper describes the increase as fivefold over approximate powers of ten. Supplementary Fig. 19 on physical p. 29 (printed p. 18) shows the same OQMD curves with additional elements. The next page labels the H error distributions at 1%, 33% and 100%. The full horizontal extent of the H curve is the largest **plotted training subset**, which should not be interpreted as a census of all H-free OQMD entries. The split identity and exact raw abscissae of the single ID line are unspecified here. The ID columns below estimate its height at each H marker's horizontal coordinate.

## Measurements

Both MAE columns for each figure use eV/atom. Extra digits facilitate arithmetic checks. A fractional sample count represents a location on a log axis. Row 1 of the Fig. 5e ID fit is extrapolated from the visible part of the first segment. S19 has too little visible black ink there for the same estimator.

| Row | Fig. 5e n | H | ID fit | S19 n | H | ID fit |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 79.2 | 0.47693 | 0.46362 | 79.9 | 0.47567 | occluded |
| 2 | 238.2 | 0.41710 | 0.35084 | 240.7 | 0.41522 | 0.34894 |
| 3 | 798.8 | 0.37660 | 0.23437 | 802.9 | 0.37603 | 0.23358 |
| 4 | 2,402.2 | 0.32105 | 0.15282 | 2,406.3 | 0.31998 | 0.15263 |
| 5 | 7,958.0 | 0.29360 | 0.09299 | 8,026.7 | 0.29309 | 0.09251 |
| 6 | 23,931.1 | 0.30898 | 0.05794 | 24,055.7 | 0.30841 | 0.05771 |
| 7 | 80,244.3 | 0.41710 | 0.03770 | 80,242.1 | 0.41757 | 0.03761 |
| 8 | 262,637.1 | 0.83110 | 0.02646 | 264,811.3 | 0.82630 | 0.02633 |
| 9 | 401,110.4 | 1.07287 | 0.02408 | 402,075.1 | 1.07223 | 0.02399 |
| 10 | 635,236.2 | 1.18068 | 0.02132 | 644,066.2 | 1.17726 | 0.02118 |
| 11 | 799,412.5 | 1.64549 | 0.02014 | 802,169.9 | 1.64437 | 0.02007 |

The maximum absolute relative differences, calculated as `abs(S19 / Fig5e - 1)`, are 1.3901% in n, 0.5776% in H MAE and 0.6700% in fitted ID MAE over the ten shared ID readouts. Both H sequences strictly decrease through row 5 and strictly increase thereafter. The rows are ordered by horizontal position with no monotonicity constraint in the extraction.

## Pixel method and sensitivity

1. Page 8 contains several RGB and opacity pairs. A page-render preview confirms that composing the first pair over white recovers Fig. 5e at its native 1080 by 1020 resolution. The separate ID arrow on the rendered page is absent from this embedded pair. For S19, Poppler rasterizes a 1970 by 1990 pixel crop at 864 dpi from the lower part of page 29. All pixel positions use integer pixel centers from the top left.
2. Fit `pixel = slope * log10(value) + intercept` separately to 40 x ticks and 19 y ticks including minor ticks. The Fig. 5e x and y pairs are (190.31276, −127.87262) and (−360.70421, 138.51822). The largest absolute tick residuals are 0.494 and 0.482 px. S19 gives (430.05846, −696.67967) and (−813.08135, 308.12541), with residuals below 0.303 and 0.265 px. Recalibrating only on labeled decade ticks changes Fig. 5e n by at most 0.059% and H MAE by at most 0.230%.
3. Score orange square outlines with a summed-area table. Fig. 5e uses a 36 px square and a 4 px edge, S19 an 80 px square and a 10 px edge. Score is the fraction of outline pixels exactly matching RGB (255, 127, 14). Detect peaks above 65% and suppress adjacent duplicates. In S19 the leftmost square is largely covered by other symbols, so search that one isolated region separately. Its visible fraction is 38.8%. The higher-coverage Fig. 5e readout for that marker is 72.5%.
4. Select dark pixels in a broad diagonal band spanning the dashed curve. Fit the per-column centers of sufficiently thick dashes by a continuous piecewise-linear curve in the plotted coordinates. Use the observed H x positions as interpolation knots, a five-native-pixel minimum width, and eight Huber reweighting passes with a 0.35-native-pixel cutoff. Fig. 5e contributes 468 columns with median, 95th percentile and maximum absolute residuals of 0.165, 0.910 and 1.780 px. Its first retained column is x = 252 against the first H marker at x = 233.5. S19 contributes 829 columns starting at x = 360, to the right of the second H marker at 327.5. Width thresholds of four and six native pixels change Fig. 5e ID heights by at most 0.105%. Omitting the two interior knots at rows 9 and 10 changes those heights by at most 0.702% across the grid. For S19 the analogous maxima are 0.032% and 0.706%.

### Reading envelope

For a displacement allowance `d` on a log axis, multiply and divide the readout by `10**(d / abs(slope))`. The following sensitivity choices describe pixel localization and axis calibration. They have no statistical confidence level. The native Fig. 5e tick residual and a one-pixel center perturbation motivate a 1.5 px allowance per axis. This yields factors of 1.01831 for n and 1.00962 for H MAE. For ID use 4 px, covering the fitted centerline residuals, abscissa alignment and scale rounding, or 9 px for row 1 because of the hidden endpoint. The associated factors are 1.02586 and 1.05913. The cross-panel discrepancies above lie within these choices.

- Row 5 spans about 7,815–8,104 structures, H MAE 0.2908–0.2964 and ID 0.09065–0.09540. Row 6 H MAE spans 0.3060–0.3120. The minimum among plotted markers survives this readout perturbation.
- Row 11 spans about 785,035–814,053 structures, H MAE 1.6298–1.6613 and ID 0.01964–0.02066.
- Combining opposite H endpoint shifts gives a 3 px allowance for the logarithmic ratio, or **5.498–5.713**. Doubling both endpoint allowances gives **5.394–5.823**. These ranges address graphical readout only. The figures cannot establish variation across independently retrained models.

### Visible uncertainty marks in the source

The orange marker itself hides short vertical strokes. Across four central pixel columns, the contiguous orange ink protrudes below the row 1 square by 11 px (endpoint about 0.398), below row 2 by 2 px (about 0.368), and above and below row 8 by 2 and 6 px (about 0.941 and 0.715). Rendering S19 independently places the row 8 extent near 0.940 and 0.712. The short protrusions are sensitive to rounding. No other H stem extends beyond the native square under this rule. The overlays obstruct a complete reconstruction of the original error bars. Neither the visible thickness nor the marker size provides a training-seed uncertainty estimate.

## Reproduction and audit log

Commands run from the PC-6824 directory with one CPU thread per numerical library. Python 3.10.15, NumPy 2.0.1, Pillow 10.4.0, Poppler `pdfimages` and `pdftoppm` 22.02.0. All inputs are local. No random sampling or seeds enter this procedure. The script checks the source digest and writes only into the selected run directory below `local/raster_check`. The two output JSON files matched byte for byte, SHA-256 `1dc0f50e56dbaed4372b121e8f186cf883dd74de24d800b98bea66d55cd32352`. Script SHA-256 `5be9c1466e9084e0ca1be0fd63cfe95686ce9e03bb20f3732a5c6f44c30da368`.

```sh
mkdir -p local/raster_check
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/local/raster_check" XDG_CACHE_HOME="$PWD/local/raster_check" PYTHONDONTWRITEBYTECODE=1
python3 scripts/verify_raster.py --run readout
python3 scripts/verify_raster.py --run replay
cmp local/raster_check/readout/result.json local/raster_check/replay/result.json
sha256sum scripts/verify_raster.py local/raster_check/readout/result.json
```

- 16:53–16:56 UTC. Inspected `pdfimages -f 8 -l 8 -list local/web/2406.06489.pdf` and the relevant pages via `pdftotext -layout`. Composed the embedded image and compared it to a 144 dpi preview. Inspected S19 at 216 dpi before increasing to 864 dpi. Two shell-helper drafts suffered quoting errors before execution and were corrected. The first trace-location command also required a quoting correction.
- 16:57–17:00 UTC. Local prototypes `local/raster_check/preview.py` and `local/raster_check/id_preview.py` tested tick scans, square matching and ID fits. Blindly taking the top eleven S19 template matches selected an overlapping false peak near row 8 and missed the obscured leftmost square. A coverage cutoff plus an explicit leftmost search fixed this. The first S19 ID fit had an unsupported first basis column and generated a divide-by-zero diagnostic. The final S19 fit omits that unsupported knot and reports a null first value.
- 17:01–17:03 UTC. The initial `--run audit` scaled the native 5 px width threshold by a nearly unit factor. Rounding made it effectively six pixels. Exactly fixing the native scale to one changed the count from 438 to 468 columns, with the six-pixel setting retained as a sensitivity check. Fresh `readout` and `replay` directories gave identical final JSON. The extracted RGB and opacity files also matched the pre-existing `local/plots/fig5-000.png` and `fig5-001.png` by `cmp`. All previews, prototypes and run products remain local.
- 17:04–17:06 UTC. A final report cross-check initially failed to launch due to a literal NUL and then a newline in its inline helper. Replacing the escape sequences with character-code expressions let the check run. All eleven printed rows and the script and both output digests agreed with the recorded files.
