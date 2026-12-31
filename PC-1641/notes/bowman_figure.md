# Bowman (2013) transfer plots as a quantitative baseline

This is a reproducible reading of the *published paths* on pp. 370, 371, 373 and 374. The author PDF was accessed locally on 2026-12-30 (Asia/Shanghai). The article gives a pseudospectral method and plots. The data search in this check covered the article text, references, embedded files and graphics. I found no time histories, random seeds, forcing realizations, averaging windows or link to DNS data there. The FFTW++ reference concerns convolution algorithms. Both §6 and the revised problem distinguish cumulative transfer from establishing a self-similar cascade. [Author PDF, J. C. Bowman, JFM 729, 364–376, DOI 10.1017/jfm.2013.308](https://www.math.ualberta.ca/~bowman/publications/t4.pdf) · [PC-1641](https://openrsi.foundation/openrsi-physics/commons/p/PC-001641/)

## Reproduction

Supply the author PDF with SHA-256 `ff64b64edba8144f26ff1d22a70a7957e9b5450718e9d67ed85a74380b4fc9ab`. The object numbers and raster crop origins target those exact bytes. From this task's root, using Python 3.10+, qpdf and Poppler, run the two commands below. The committed results contain numeric summaries and sparse measurements. The scripts read the PDF and rasterize in memory.

```sh
python3 -B src/bowman_figure.py .private/refs/t4.pdf > results/bowman_figure.json
python3 -B src/bowman_figure_render.py .private/refs/t4.pdf > results/bowman_figure_render.json
```

## What is being measured

Blue solid is the nonlinear cumulative transfer $\Pi$ (Figs. 4 and 9) or $\Pi_4$ (Figs. 5 and 10). Red dashed is the corresponding $\eta(k)$ or $\eta_4(k)$, the paper's *combined* balance diagnostic. The printed blue and red legend symbols are outlines. Color, stroke style and rendered glyphs agree. The dotted black line marks zero. The fourth-order allocation in Eqs. (3.10)–(3.13) corresponds to differentiating a shell-indexed $\omega_k(\omega^3)_{-k}$ on all four factors, i.e. the allocation $S$ in PC-1641. The paper uses a high-side cumulative sum. Its identification with minus the low-side nonlinear tendency requires zero global nonlinear drift and a consistent boundary convention. At finite resolution or at a shell boundary those conditions need checking separately.

All readings use the printed ordinate, with no rescaling by the input rate, domain area or powers of the vorticity variance. The article specifies $Z=\frac12\int\omega^2 dx$ in §2 and uses the conventions of Eqs. (3.1)–(3.9) for the enstrophy curves. $\eta=1$ is specified for the first run in §5. The red curve $\eta(k)$ in the plots has a separate, wavenumber-dependent definition in Eq. (3.3). For quartic transfer, the sentence after Eq. (3.12) describes replacing $S_k$ by $-\nu_k\omega_k$ to obtain $D_4$, while Eq. (3.14) prints the high-side combination $\int D_4-\int G_4$. An outward loss convention for $D_4$ would require reversing the sign of a signed damping tendency. I record the red line as printed and compare its geometry with the blue line. Neither the individual pumping and damping curves nor a numerical stochastic balance can be recovered from their combination alone. The runs also have these source ambiguities.

- The first run uses $1023^2$ physical Fourier modes, forcing $[1.5,2.5]$ and thresholds 3.0001 and 260. Page 368 prints $\nu_k=\nu_H H(k_L-k)+\nu_L k^2 H(k-k_H)$, then lists $\nu_L=0.2$ and $\nu_H=4\times10^{-5}$. The formula and the subscripts are transcribed literally.
- The second run uses $2047^2$ physical Fourier modes, thresholds 21.0001 and 500, and parameters $\nu_L=0.02$, $\nu_H=0.0002$. The text on p. 371 and caption to Fig. 6 give $[19.5,20.5]$. Captions to Figs. 9 and 10 give $[19.5,21.5]$. The largest rise in each transfer plot occurs between path vertices near $19.5$ and $20.5$. A graph of cumulative transfer alone cannot identify every forced mode.

## Calibration and numerical reading

The PDF form coordinate $x$ increases rightward and $y$ upward in points. Using the first and last major decade ticks for $x$, and the zero and highest labelled tick for $y$, the maps are

$$x=x_1+s_x\log_{10} k,\qquad y=y_0+s_y T.$$

The frame edges need not be labelled ticks. Each tick segment was matched to its opposite. Major tick lengths fall in (5,6) points, minor lengths in (2,3). Each intermediate major and every minor mark was checked against the resulting maps. The only labelled $y$ values in Fig. 10 are $0$ and $10^2$. An affine ordinate places the other three ticks at about $-50$, $50$ and $150$ with a maximum geometric discrepancy of 0.0005 point. The values reported for Fig. 10 assume this affine interpretation.

| Fig. | PDF page / form | $x_1$ | $s_x$ | $y_0$ | $s_y$ | Max. tick residual $x,y$ (pt) | Blue / red vertices |
|---|---|---:|---:|---:|---:|---:|---:|
| 4 | 7 / 62 | 29.255 | 67.3605 | 74.397 | 548.980 | 0.00213, 0.00100 | 563 / 724 |
| 5 | 8 / 63 | 27.872 | 67.9085 | 70.551 | 8.6465 | 0.00101, 0.00100 | 604 / 724 |
| 9 | 10 / 73 | 34.823 | 61.39667 | 49.493 | 143.605 | 0.00177, 0.00125 | 495 / 1448 |
| 10 | 11 / 74 | 29.493 | 61.079 | 74.357 | 0.70961 | 0.00184, 0.00050 | 754 / 1448 |

The blue abscissae are a subset of the red ones. Each red path starts at $k=1$. Its subsequent vertices agree with the trial grid $1.5,2.5,\ldots$ to within 0.00235 point in $x$. This checks the graph calibration independently of the major tick fit. The actual discretization, shell labelling and any path simplification remain unspecified. In particular, the last blue vertex of Fig. 5 lies 0.263 point below the zero line, corresponding to $-0.0304$, less than half its stroke width. This small offset at the finite right endpoint supplies no quantitative estimate of global truncation drift. The other three blue right endpoints coincide with the plotted zero. The plots begin at $k=1$, so none resolves $k=0$ directly.

For sparse probes I interpolate in the native $x$ coordinate. Near the sharp forcing jump I also retain direct vertex measurements. The comparison intervals use the spectral-fit ranges of Figs. 3 and 8 because they give reproducible endpoints. Applying them to the transfer plots is a choice for this audit. The plotted quantity has already been time averaged by the source. Here a mean over a plot window means

$$\overline{T}_{[a,b]}=\frac{1}{\log(b/a)}\int_a^b T(k)\,d\log k.$$

Trapezoidal integration is exact on each line segment in $x$. I merge the paths' breakpoints and include both window boundaries, so extrema of the centerline gap occur at inspected points. The table keeps extra digits to allow geometric checks. The last column gives $100(\max\Pi-\min\Pi)/\overline\Pi$ within the listed window, with $\Pi_4$ used for the quartic rows.

| Fig. | $k$ | Blue mean | Red mean | Blue range | Max. absolute blue–red gap | Blue variation |
|---|---|---:|---:|---:|---:|---:|
| 4 | 10–65 | 0.15335 | 0.15239 | 0.15310–0.15347 | 0.001075 | 0.243% |
| 5 | 10–65 | 7.556 | 7.510 | 7.211–7.850 | 0.0661 | 8.47% |
| 9 | 51–200 | 1.06240 | 1.06237 | 1.06220–1.06251 | 0.000164 | 0.029% |
| 10 | 51–200 | 165.68 | 166.77 | 162.52–167.02 | 1.312 | 2.72% |

On these windows all four blue curves are positive. Fig. 5 rises by about 8.87% between its endpoints, from 7.21 to 7.85. Fig. 10 rises from about 162.5 at 51 to 166.7 at 100, then declines to 164.8 at 200 and about 154 at 450. The choice of window matters. An apparent flat segment in the plotted means alone cannot establish stationarity errors, scale locality, convergence with increasing separation, or an asymptotic plateau.

## Geometric uncertainty and independent check

The vertical half-width is the PDF stroke width divided by $2s_y$, a visual scale for these nearly horizontal traces. For a separate sensitivity test, let $m$ be the largest absolute slope $|dy/dx|$ on segments meeting the reference window extended by 0.01 point on both sides. A net perturbation bounded by 0.01 point in each graph coordinate changes the line reading by at most $0.01(1+m)/s_y$. This is a specified perturbation model. The JSON also gives the maximum endpoint change when evaluating at $k\pm0.5$ instead of $k$.

The overlap calculation integrates the fraction of log-window length for which the absolute centerline gap is at most half a stroke width, using linear interpolation through the crossings. Every window lies entirely within one full width. The red path exists in the PDF across its dash gaps, so the result describes centerline proximity over the full path. A red dash painted over the blue line can obscure part of the blue stroke.

| Fig. | Half-width in $T$ | 0.01 pt sensitivity, max of both lines | Within half-width | Raster columns blue / red | Largest raster error in $T$ |
|---|---:|---:|---:|---:|---:|
| 4 | 0.00085 | 0.000019 | 18.02% | 185 / 245 | 0.000116 |
| 5 | 0.0542 | 0.00138 | 58.09% | 191 / 244 | 0.02364 |
| 9 | 0.00340 | 0.000071 | 100% | 130 / 153 | 0.000448 |
| 10 | 0.664 | 0.0186 | 0.92% | 149 / 136 | 0.206 |

For a second readout, Poppler renders each plot at 576 dpi. The checker locates the major ticks from near-black pixels at strips beyond the minor ticks and calibrates both axes anew in pixel coordinates. It examines the plot above the legend, detects red and blue by a channel lead above 70 out of 255, and takes a vertical centroid where a color covers at least six pixels. Red takes precedence. Blue is measured only in columns without red. This gives 1,433 usable columns out of 1,462 across the windows. The largest discrepancy with the vector reading at the same reconstructed $k$ is 1.64 pixels rounded upward. The script reports actual deviations and counts, which can vary with the renderer version. Both readouts probe the same document. These comparisons quantify reading sensitivity and visibility. Statistical uncertainty would require data about the source time series and its sampling.
