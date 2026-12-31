# Methods and limits

## Extraction

The IERS C01 file contains pole coordinates in arcseconds. Let `p = 1000 (x − i y)` be the complex pole displacement in milliarcseconds, with sample spacing Δt = 0.05 Besselian years. Around each center t use 161 equally spaced samples in an 8-year window with a Hann weight. Weighted complex least squares fits the columns

\[
1,\ u,\ u^2,\ e^{i2\pi f_c u},\ e^{-i2\pi f_c u},\ e^{i2\pi u},\ e^{-i2\pi u},\qquad u=s-t,\quad f_c=0.848.
\]

All coefficients are complex, so the oscillations in both directions are allowed. If `c+(t)` is the coefficient of the positive-frequency Chandler basis, define `z(t) = c+(t) exp(−i2πf_c t)`. Report `|z|` and the wrapped angle of `z(t+4) conjugate(z(t−4))`. The two event centers minimize `|z|` within 1915–1945 and 2011–2022, restricted to centers for which both endpoints have a full fit window. The usable extrema therefore span 1908.00–2018.90 for the reference method. Local fits are smoothed, and the small amplitudes should not be interpreted as estimates of an instantaneous state at exactly one date.

This procedure removes a constant local annual coefficient. It cannot separate a Chandler-frequency term from a lower sideband of time-varying annual motion. This is shown by the exact identity

\[
[100+20\cos(2\pi(1-f_c)t)]e^{i2\pi t}
=100 e^{i2\pi t}+10e^{i2\pi f_c t}+10e^{i2\pi(2-f_c)t}.
\]

An extra fit adds positive and negative frequency terms at `2 − f_c`. Their effects on the actual C01 minima are reported in `observed_upper_sideband_sensitivity`. This does not guarantee isolation of all modulated annual components. A 6-, 8-, and 10-year window crossed with carrier frequencies 0.840, 0.848, and 0.856 cycles/year measures extraction sensitivity; Monte Carlo event rates are computed for the reference settings only.

For C04, dates are converted using the conventional Besselian-year relation `1900 + (JD − 2415020.31352)/365.242198781`. Daily coordinates are linearly interpolated at the C01 epochs before applying the identical fit. C01 and C04 are both combined IERS series and share data.

## Baseline

For each six-year interval, fit complex pole motion to quadratic drift and prograde and retrograde annual sinusoids, then optionally add prograde and retrograde sinusoids at 0.848 cycles/year. The RMS is `sqrt(mean(|residual|²))`, combining both equatorial components. The published 2024 paper uses an annual-plus-drift model for 2015–2021. The present fit checks that basic observation with different released input data and is not a complete reproduction of the paper's source-attribution study.

## Colored stochastic model

For each Q use \(\lambda=2\pi f_c/(2Q)\), \(\rho=e^{-\lambda\Delta t}\), and \(a=e^{-\Delta t/T_f}\). Define a proper complex stationary process with unit-variance independent complex Gaussian innovations \(\eta_n\):

\[
F_{n+1}=aF_n+\sqrt{1-a^2}\eta_n,\qquad
Z_{n+1}=\rho Z_n+(1-\rho)F_n.
\]

The synthetic raw wobble is \(p_n=S Z_n e^{i2\pi f_c t_n}\). The forcing spectrum is Lorentzian in the rotating frame and the damped mode adds its resonance response. `Tf` values 0.25, 1 and 3 years are sensitivity choices and are not fitted geophysical spectra. The recurrence is a discrete approximation using the contemporaneous forcing throughout each sample interval. We do not add synthetic annual variability, drift, or measurement noise to the stochastic trajectories. The extraction is nevertheless applied to simulated raw motion with exactly the same linear fit as used on C01.

For \(E|F|^2=1\), the exact stationary moments of the discrete model are

\[
V=E|Z|^2=\frac{1-\rho}{1+\rho}\frac{1+\rho a}{1-\rho a},\qquad
C=E[Z\overline F]=\frac{a(1-\rho)}{1-a\rho}.
\]

Draw `F0 ~ CN(0,1)` and `Z0 = C F0 + sqrt(V−C²) ξ0` with independent `ξ0 ~ CN(0,1)`, where each real component of `CN(0,1)` has variance 1/2. This starts exactly in stationarity. The weighted extraction is a linear functional of Z, so its variance follows from the state-transition matrix and these stationary moments. Choose scale S so the model's expected extracted squared amplitude equals the observed mean squared amplitude in 1904 ≤ t < 2010, which is `(162.8695 mas)²`. The post-2010 values do not enter this scale. This single moment is a weak calibration, and the 1920s event is inside the calibration interval. The simulation is unconditional, not a forecast conditional on the observed 2010 state. The five-year sample autocorrelation on the training interval is 0.9144 for the data and the median is 0.9283 for Q = 127 and Tf = 1 year. This one-lag comparison does not validate the full excitation spectrum.

## Events, look-elsewhere adjustment, and recurrence

Apply the same local fit to every simulation. At every sampled local minimum inside the usable interval compute its amplitude and the absolute wrapped phase difference between four years before and after. An early-like minimum satisfies amplitude ≤ 37.1245 mas and phase difference ≥ 127.1225°. A recent-like minimum satisfies amplitude ≤ 13.8075 mas and phase difference ≥ 23.6429°. A global pair exists if one of each type occurs at centers at least 20 years apart and the intervening amplitude rises above 37.1245 mas, separating the excursions. A minimum can occur on either side of the other. This searches across the 110.9-year eligible time span for both members of the pair.

The secondary fixed-window count requires the early-like center in 1915–1945 and the recent-like center in 2011–2022. Those windows were chosen after seeing the history and should not be interpreted as a prespecified statistical test. The thresholds, carrier, window, phase span, and models were chosen in the course of analysis. The global scan accounts for the placement and ordering of the pair, not the full range of analytical choices. The Monte Carlo confidence intervals are exact binomial intervals for the simulated fraction, conditional on all choices.

For the recent-like event rate, each continuous excursion below 37.1245 mas that contains at least one recent-like sampled local minimum is counted once. The mean count over the simulations is divided by 110.9 years and multiplied by 100. The reported interval uses ±1.96 times the Monte Carlo standard error of the per-record counts. It is not a confidence interval for the Earth-system event rate. An inverse rate should not be presented as a mean waiting time without additional assumptions about stationarity and the renewal structure.

## Observational errors

The C01 file gives separate formal standard errors for x and y at each epoch, but not a complete covariance matrix. A reproducible perturbation exercise draws errors either independently at each epoch or with an illustrative one-year AR(1) correlation separately in x and y, multiplies by each formal standard error, repeats the full extraction and reselects the event center. The resulting quantiles omit systematic model biases, reference-frame offsets, correlated x/y errors, and true historical covariance. They are sensitivity checks rather than posterior confidence intervals.

## Interpretation

The source data include only pole motion, not historical independent atmospheric, oceanic, hydrological or cryospheric angular momentum forcing. Multiple source processes can produce the same complex pole trajectory. The stationary examples establish compatibility within a selected family of models and do not establish historical stationarity, reject climate influences, estimate a climate trend, or isolate human attribution. Phase is unstable at very small amplitudes, and phase comparisons depend on the selected carrier and endpoints. The null distributions depend strongly on Q, forcing correlation, extraction, and how separate events are defined. C04 shares observations with C01. These caveats limit the result to a partial, falsifiable baseline for future source-based work.

## Retrospective split-sample and stronger conditioning (independent research session)

This extension addresses sensitivity of the earlier retrospective two-event statistic; it is not a new estimate of the physical forcing. For each extraction width \(W\in\{6,8,10\}\) years and carrier \(f\in\{0.840,0.848,0.856\}\) cycles/year, use training centers from 1905 through \(2010-W/2\), inclusive. Every training fit uses samples dated no later than 2010. The target centers are 2015.00 through 2021.50, inclusive, with all target fits using samples dated no earlier than 2010. At the shared boundary any Hann endpoint weight is zero. These are sample-date boundaries in the **2026-vintage reprocessed C01 series**: IERS regularly recomputes C01, and the available file is not an archival 2010 data vintage. Consequently even the pre-2010 samples may reflect subsequent processing and cannot establish a genuine out-of-sample, real-time prediction.

The training scale \(R=\sqrt{\operatorname{mean}_{\rm train}|z|^2}\) and thresholds \(0.1R,0.2R,0.3R\) are computed without target-dated samples. For an 8-year window the final training coefficient is at 2006; its full local fit ends in 2010. The 1920s episode is included in the scale. For each simulation the event is simply \(\min_{2015\le t\le2021.5}|z(t)|\le hR\), with no phase criterion and \(h\in\{0.1,0.2,0.3\}\). These thresholds were fixed as fractions before these particular simulations were run, but the event, target years, carriers, and other design choices were already known from the same record. This is therefore a **pseudo-prospective retrospective sensitivity**, not a registered forecast or a valid standalone null-hypothesis p-value. The optional tail at the exact observed minimum is also explicitly post hoc.

The simulation is conditioned on either the single last training coefficient or, for an additional reference-width sensitivity, three coefficients centered on 1996, 2001 and 2006. The conditioning values are treated as exact complex observations of the simplified model; no measurement or model-error covariance is included. Neither option conditions on the complete past. This distinction matters: a fully conditional forecast given all reliable historical observations, with annual leakage and observational error modeled, could differ.

### Gaussian conditional distribution

Let \(X_n=(Z_n,F_n)^T\), \(A=\begin{pmatrix}\rho&1-\rho\\0&a\end{pmatrix}\), and let \(P\) solve \(P=APA^*+\operatorname{diag}(0,1-a^2)\). The scalar covariance \(r_k=e_1^T A^{|k|}Pe_1\) is real and even for this real-coefficient model. If \(h_j\) are the complex weighted-fit coefficients and \(u_j\) the offsets in the Hann window, define \(w_j=h_j e^{2\pi i f u_j}\). The extracted, unscaled process has

\[
\Gamma(k)=\sum_{j,l}w_j\overline{w_l}\,r_{k+j-l},\qquad
\Gamma(-k)=\overline{\Gamma(k)}.
\]

Scale the process by \(S=R/\sqrt{\Gamma(0)}\), so the expected extracted squared amplitude matches the training mean. For conditioning vector \(Y_c\) and target vector \(Y_t\), construct \(K_{ab}=S^2\Gamma((a-b)/\Delta t)\). Proper-complex Gaussian conditioning gives

\[
E[Y_t\mid Y_c=y_c]=K_{tc}K_{cc}^{-1}y_c,\qquad
\operatorname{Cov}(Y_t\mid Y_c)=K_{tt}-K_{tc}K_{cc}^{-1}K_{ct}.
\]

The path simulation implements this law by the linear correction \(Y_t'=Y_t+K_{tc}K_{cc}^{-1}(y_c-Y_c)\). `verify_adversarial.py` and `verify_history.py` independently form the filter and double sums, then draw 20,000 samples from the dense conditional covariance instead of evolving paths. They agree within the stated combined Monte Carlo errors. Numerically tiny negative covariance eigenvalues (about \(-10^{-10}\) mas²) are clipped to zero in the dense sampler. All reported Monte Carlo intervals quantify simulation noise with other parameters fixed, not uncertainty about the Earth.

The discrete force power spectrum in radians per sample is proportional to \((1-a^2)/|1-ae^{-i\omega}|^2\), and the oscillator response adds \((1-\rho)^2/|1-\rho e^{-i\omega}|^2\). These are assumed Lorentzian-type spectra, not spectra estimated from independent atmospheric/oceanic measurements. As a limited training-only falsification diagnostic, compute the complex sample autocorrelation at lags 1, 5, 10 and 20 years, normalized by the full training mean power. Let \(D\) be the maximum modulus of its deviations from \(\Gamma(k)/\Gamma(0)\). Evaluate the same statistic in 5,000 unconditional reference-model training histories. The exceedance fraction 2485/5000 is not evidence that the full excitation spectrum or stationarity is correct; the reference parameters and diagnostic choices were selected with knowledge of the data, and the observed Chandler-band output also contains extraction and measurement effects.

### Finite-record attribution limit

Within the assumed linear recurrence, any finite complex sequence \(z_0,\ldots,z_N\) can be generated by setting \(F_n=(z_{n+1}-\rho z_n)/(1-\rho)\), then choosing \(\eta_n=(F_{n+1}-aF_n)/\sqrt{1-a^2}\). For \(0<\rho,a<1\), the stationary joint law of \((Z_0,F_0)\) is nondegenerate and the innovations have positive Gaussian density everywhere. Every open neighborhood of any finite trajectory therefore has positive probability under this idealized stochastic model. That mathematical support statement does **not** imply that all trajectories are equally likely, validate this model, or prevent statistical rejection under additional assumptions.

Also, knowing only the total forcing in the linear equation cannot uniquely split it into climate-related and other components: replacing \((F^{(1)},F^{(2)})\) by \((F^{(1)}+d,F^{(2)}-d)\) for any same-length complex sequence \(d\) leaves their sum, and hence the wobble, unchanged. Independent source measurements or constraining assumptions are needed for attribution. The identity is a mathematical limit of this underdetermined decomposition, not a new empirical claim about atmospheric, oceanic, hydrological or cryospheric contributions.

### Rolling historical cutoffs

`rolling_checks.py` repeats the one-coefficient model for sample-date cutoffs \(T=1940,1950,\ldots,2010\). For each cutoff, it fits only training centers from 1905 through \(T-4\), computes \(R_T\) from those centers, conditions on the coefficient at \(T-4\), and tests whether the minimum for centers \([T+5,T+11.5]\) falls below \(0.1R_T\). The 8-year windows imply no training sample dated after \(T\), and no target sample dated before \(T+1\). It uses Q=50 and Q=127, 1-year forcing correlation, 5,000 draws per combination, and separately recorded seeds. `verify_rolling.py` checks date support, independently refits the selected observed minima, and compares the 2010 simulations against the original single-cutoff run with different random seeds.

The record contains one threshold crossing among these eight selected target windows, in 2015–2021.5. Their conditional model probabilities differ because their historical scales and conditioning values differ; for Q=127 they range from 0.16% to 6.56%. Training records and raw supports overlap and were selected after inspection of the overall history, so no independent-Bernoulli calculation or combined p-value is justified. All windows use the modern revised C01 product. The 1920s event is present in training rather than evaluated as an independently forecast event.
