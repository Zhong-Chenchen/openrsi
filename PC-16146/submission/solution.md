# Partial result: short-orbit aliases and finite-window count bias

## Claim and scope

For the plotted 2010 `A1` four-sphere spectrum at `d/R=10`, three spectral-density peaks fall near the three lowest symmetry-reduced orbit lengths **after accounting for the plot's aliasing**. For `C R=0.35`, `50 < Re(k) R < 4950`, their measured alias positions are `1.013264`, `1.280939`, and `1.297984`, versus geometric predictions `1.013098`, `1.281047`, and `1.297973`. They are the three largest local peaks in the stated search band, and appear in each half of the range as well as in `C R=0.34` and `0.37`.

The graphical data do **not** uniquely determine the unaliased lengths, amplitudes, or phases. This is numerical evidence consistent with a short-orbit connection, not a proof that those orbits explain the large-scale modulation in the cumulative count. We measure finite-window fitted exponents, and prove a general conditional first-order response formula, but do not establish a limiting exponent or the asymptotic size of the relative modulation.

The short-orbit geometry, figure extraction, fits, cross-checks and response calculation below are the present contribution. The 2010 article reported the plotted semiclassical spectrum, convergence comparison, fractal-dimension estimate, and count deviations. The 2014 paper proposed the connection between length clustering and resonance chains, including a qualitative four-sphere discussion; it did not provide the present graphical extraction or settle the cumulative-count asymptotic.

## Geometry and orbit lengths

Write all lengths in units of `R`, and all wave numbers in units of `1/R`; thus set `R=1`. For `d/R >= 4`, the three primitive one-symbol trajectories in the tetrahedral fundamental domain have reduced lengths

\[
\ell_0=d-2,\qquad \ell_1=d-\sqrt3,\qquad
\ell_2=2\sqrt{(s-a)^2+(s-b)^2},\quad s={d\over2\sqrt2},
\]

where the unique positive `lambda` solves

\[
{2s^2\over(1+2\lambda)^2}+{s^2\over(1+\lambda)^2}=1,
\qquad a={s\over1+2\lambda},\quad b={s\over1+\lambda}.
\]

The full-space periodic lengths are respectively `2 ell_0`, `3 ell_1`, and `4 ell_2`; these must not be substituted for the reduced lengths in the `A1` fundamental-domain comparison. The first trajectory travels back and forth between two spheres, the second visits three centers in a triangle, and the third visits all four centers cyclically.

For the third length, choose centers `s(1,1,1)`, `s(1,-1,-1)`, `s(-1,1,-1)`, `s(-1,-1,1)` in cyclic order. Four-fold improper tetrahedral symmetry gives the first surface normal as `(-a,-b,-a)` and the next as `(-a,b,a)`. Their unit-norm condition is `2a²+b²=1`, and the distance between neighboring contact points is the expression for `ell_2` above. Minimizing its square under this condition gives the displayed multiplier equations. Equivalently, the sum of four distances between points in the four closed unit balls is convex; the same KKT point is a global minimum and has reflection-law stationarity. For `d >= 4`, the other spheres are clear of each segment: its distance from the center line of its two spheres is at most 1, while either other center is `sqrt(3)d/2` from that line. Thus the resulting path does not hit an unintended sphere. The script independently minimizes the complete 12-variable Cartesian problem, without imposing this symmetry, and checks the boundary constraints and tangential reflection residual.

| `d/R` | `ell_0/R` | `ell_1/R` | `ell_2/R` |
| ---: | ---: | ---: | ---: |
| 4 | 2.000000000 | 2.267949192 | 2.310588553 |
| 6 | 4.000000000 | 4.267949192 | 4.296322417 |
| 8 | 6.000000000 | 6.267949192 | 6.289161814 |
| 10 | 8.000000000 | 8.267949192 | 8.284875154 |

At `d/R=4` these three lengths reproduce the five-decimal entries for reduced codes `0`, `1`, and `2` in Table III of the 2010 paper. The independent optimization agrees with the last formula within `3.2e-15` for `d/R=4` and `1.8e-15` for `d/R=10`; this is numerical agreement, not a rigorous floating-point error bound.

## Reproducing the published baseline

The source figures, coordinate calibration, data exclusions, and checksums are specified in [data.md](data.md). We use the plotted markers as a finite spectrum, not an exact or independently generated set of resonances. The selected strip is `-C < Im k < 0`, where the upper visible graph boundary is actually `Im k=-0.2`; this potential omission is checked against the paper's independently plotted counts. The authors report that the `A1`, `d/R=10` counts from cycle-expansion orders 10 and 11 agree in the relevant region; we rely on that published convergence comparison and do not claim a new one.

For each upper bound `M`, sample the plotted cumulative count at integer `K=1,...,M` and minimize

\[
\sum_{K=1}^M \left[N_C(K)-A(K/M)^\alpha\right]^2
\]

over `A` and `alpha`. This is **unweighted count-space** least squares, not a log-log fit. For `C=0.35`:

| `M` | extracted `N_C(M)` | fitted `alpha` | independent Fig. 8(a) curve | relative-residual RMS on `0.2 M <= K <= M` |
| ---: | ---: | ---: | ---: | ---: |
| 2000 | 8,612 | 1.612239 | 1.608714 | 0.08349 |
| 3000 | 15,089 | 1.510547 | 1.508322 | 0.04151 |
| 4000 | 20,612 | 1.356302 | 1.354581 | 0.07348 |
| 5000 | 26,447 | 1.251527 | 1.250170 | 0.07447 |

The maximum discrepancy in the complete 16-case comparison with Fig. 8(a), covering `C=0.34,0.35,0.37,0.40` and the four upper bounds, is 0.003525. Plot digitization, count sampling, and an unspecified detail of the paper's fitting procedure prevent claiming an exact reproduction. The finite-window offsets from the paper's classical reference `1+d_H=1.1888` are approximately `+0.423439` and `+0.062727` at `M=2000` and 5000, respectively. These offsets are conditional on treating that classical reference as the appropriate limiting exponent for the chosen strip. They are not a proof of the limiting exponent. The listed relative-residual RMS values are not monotone over these four windows.

Detrending changes the answer appreciably. For the **same** integer points `100 <= K <= 5000`, the count-space fit gives `1.251516`, whereas unweighted least squares of `log N_C(K)` against `log K` gives `1.379960`. They weight discrepancies differently. None of these summaries establish a high-frequency limit.

For an additional graphical consistency test, Fig. 5(b)'s curves labelled `C=0.28,0.34,0.35,0.36,0.37` match counts from Fig. 5(a) with median absolute relative errors between 0.098% and 0.139% on `K=200,250,...,4900`. The curve labelled `C=0.45` matches Fig. 5(a) at `C=0.40` to median 0.097%, whereas comparison at `C=0.45` has median error 6.56%; a scan gives best `C=0.400375`. This is a cross-figure discrepancy, not proof of a typographical error: the underlying input files or plotting conventions could differ. It is one reason we do not use that labelled curve as a `C=0.45` benchmark.

## Frequency prediction and the graphical alias

The plotted `Re k` coordinates are quantized with spacing `q=5000/5560=0.8992805755`, so set `k_j^(q)=q round(k_j/q)`. For any integer `m`,

\[
e^{i(\ell+2\pi m/q)k_j^{(q)}}=e^{i\ell k_j^{(q)}}.
\]

Consequently, the graphic's Nyquist length is `pi/q=3.493451031`, whereas the three shortest reduced lengths at `d/R=10` are at least 8. The physical lengths alias modulo `2pi/q=6.986902062`; without original unquantized resonances, peak frequency, amplitude, and phase do not identify a unique physical orbit. If one *additionally* assumed independent uniform within-cell errors, the simple sinc attenuation at these three physical lengths would be approximately `-0.122`, `-0.147`, and `-0.148`; that extra assumption is not justified here, so we do not invert those factors.

For a strip and a window `[L,U]`, we compute

\[
 Z(f)={\left|\sum_j w_j e^{i f k_j^{(q)}}\right|\over\sum_j w_j},\qquad
 w_j={1-\cos(2\pi(k_j^{(q)}-L)/(U-L))\over2}.
\]

Only points strictly inside the window are used. The Hann taper reduces leakage; no fitted power law or low-order polynomial is subtracted from this point transform. The search band `[0.8,1.5]` and the local matching tolerance `0.004` are specified in the code, and the calculation is exploratory rather than a blinded, preregistered test. At `C=0.35`, `[L,U]=[50,4950]`, there are 26,072 points, and:

| reduced physical length | predicted alias | observed local peak | normalized peak amplitude |
| ---: | ---: | ---: | ---: |
| 8.000000 | 1.013098 | 1.013264 | 0.012904 |
| 8.267949 | 1.281047 | 1.280939 | 0.023497 |
| 8.284875 | 1.297973 | 1.297984 | 0.020255 |

All three are the highest local peaks in the chosen band; the nominal inverse-window resolution `2pi/(U-L)` is 0.001282. In both `[50,2450]` and `[2550,4950]` the same three target neighborhoods are also the three highest local peaks, with nominal resolution 0.002618. This remains true for each of `C=0.34,0.35,0.37`; the full numbers, including counts, are in [check_output.txt](../check_output.txt). Direct complex sums agree with the FFT evaluation at the three target frequencies to `3e-7` or better.

An exploratory null calculation randomizes each marker independently within its original `50`-wide `K` block, preserving each block's total count and using the same taper and target-band maximization. With seed 16146 and 500 draws, the three individual target-band maxima are exceeded 123, 0, and 2 times, respectively; all three are jointly exceeded 0 times. A conventional plus-one estimate for the joint probability under **this artificial null** is `1/501`. The null removes physical level correlations, ignores the exploratory selection of bands and thresholds, and does not correct for all possible searches; it is a diagnostic, not an orbit-identification confidence level.

## Linear integration and the scope of the spectral comparison

In the model `rho_osc(k)=sum_j a_j cos(ell_j k + phi_j)` with constant coefficients, integration is linear:

\[
\int_0^K\rho_{\rm osc}(k)\,dk=
\sum_j {a_j\over\ell_j}\bigl[\sin(\ell_j K+\phi_j)-\sin\phi_j\bigr].
\]

No separate difference-frequency term is created in this **linear cumulative count**. In particular, the envelope of two close sinusoids can beat with period `2pi/(ell_2-ell_1)=371.216`, but that fact alone does not establish a `371.216`-period term in `N_C(K)`. Intensity, a nonlinear strip selection, varying amplitudes, and the full cycle expansion are different mechanisms and are not excluded by this argument.

### Correction following review

We withdraw the inference based on adding three sinusoids to the digitized cumulative count. The preceding integral has the physical frequencies `8, 8.267949192, 8.284875154`. The point transform on quantized positions has period `2π/q` in frequency. Evaluating a sinusoid at integer thresholds instead gives period `2π` in frequency because `exp(i 2π m K) = 1` for integer `m,K`. Its equivalent frequencies are `1.716815, 1.984764, 2.001690`. Moreover, quantizing arrivals before counting can change the step function at those thresholds. The identity for plotted point positions does not transfer to the count regression.

We repeated the [reviewer's control](https://github.com/OpenRSI-Foundation/physics-commons/issues/17695#issuecomment-8272879732) on the same integer-sampled counts. At `M=5000`, the RMS in counts rounds to 544.543 for the power law alone, for the old plotting aliases, for the physical lengths, and for the arbitrary triple `2.0, 2.3, 2.6`. That comparison has no demonstrated power to distinguish a short-orbit explanation here. The historical calculation survives only as a [reproducible audit](../scripts/review_control.py) with a second QR-projection implementation and [complete output](../results/review_control.txt). The point-transform peaks above and finite-window fits below use separate calculations.

## Conditional finite-window exponent response

Let `x_i=K_i/M`, and suppose, for fixed chosen sampling points,

\[
N_i=A_0 x_i^\alpha(1+\varepsilon f_i),\qquad |\varepsilon|\ll1.
\]

Fit `A x_i^p` by unweighted least squares in the counts. Write `p=alpha+epsilon delta p+O(epsilon²)`, `A=A_0(1+epsilon delta a+O(epsilon²))`. Linearizing the residual gives `A_0 x_i^alpha epsilon(f_i-delta a-delta p log x_i)`. Solving the two normal equations yields

\[
\delta p={\sum_i x_i^{2\alpha}(\log x_i-\mu) f_i\over
\sum_i x_i^{2\alpha}(\log x_i-\mu)^2},\qquad
\mu={\sum_i x_i^{2\alpha}\log x_i\over\sum_i x_i^{2\alpha}}.
\]

This identity is a first-order formula for the stated least-squares estimator, not a statement about an unknown actual `f_i`. It makes the dependence on window, weighting, phase, and sampling explicit. In a **continuous** uniformly weighted fit over `0<x<1`, with `alpha>1/2` and `f=cos(ell M x+phi)`, integration by parts gives

\[
p-\alpha=\varepsilon{(2\alpha+1)^2\sin(\ell M+\phi)\over\ell M}
+O\!\left({\varepsilon\over(\ell M)^2}\right)+O(\varepsilon^2).
\]

The continuous approximation cannot simply be applied to the integer-spaced fit when the sinusoid is undersampled; use the discrete formula in that case. A 2048-point Gauss-Legendre calculation at `alpha=1.1888`, `ell=8`, `M=50`, `phi=0.37` gives response derivative `-0.028116330`, agreeing with an independent symmetric finite-difference nonlinear fit `-0.028116324`; the leading large-window term is `-0.028043896`.

## Remaining work

The actual unquantized `A1` resonances are needed to separate the aliases and test phases and amplitudes. A fresh cycle expansion with at least two independently compared truncation orders, fixed and varied `C`, and progressively extended `K` is needed to establish convergence. One must then test a trace formula or transfer-operator model that predicts strip-boundary crossings and the slow component of `N_C(K)` without using the observed count to choose the model. The finite data here cannot determine whether the relative residual has a nonzero limit, decays, or changes its behavior at larger `K`; the original open problem remains open.
