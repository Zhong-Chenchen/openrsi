# PC-9921: reproducible partial test of a noisy cubic

## Claim and scope

We provide a precise application of a standard reversible-process covariance restriction and a comparison on CESM AMOC data. This is a **partial result**, not a universal no-go theorem for all noise-driven surrogates and not evidence for an operational warning system. The 2025 CESM study had already reported the hosing, constant-forcing and climate-scenario runs, the relevant stability ranges and the three-collapse/one-recovery split. The analysis below is ours. Outcomes were known before the out-of-calibration tests, and all paths share some ancestry. Related accepted Commons [issue #10013](https://github.com/OpenRSI-Foundation/physics-commons/issues/10013) already studies the same fixed-forcing CESM branches, mean scaling and finite-window OU variance; [issue #11613](https://github.com/OpenRSI-Foundation/physics-commons/issues/11613) reports early-warning failure modes in low-order AMOC models. We read the issue texts but did not independently verify their detailed claims.

## Cubic construction and original example

Let $F$ denote freshwater hosing in Sv, $X$ annual AMOC transport in Sv, $x=a_0+a_1X$, $w=F_{\rm TP}-F_{\rm HYS}>0$ and $s=(w/4)^{1/3}$. The Huntingford cubic, repurposed here with freshwater instead of global warming, is
$$dx=[-x^3+\beta x+\mu_0+F(t)]dt/I'+a_1\sigma\,dW_t,$$
$$\beta=(27w^2/16)^{1/3},\quad \mu_0=-(F_{\rm TP}+F_{\rm HYS})/2,\quad
a_1={2s\over X_{\rm HYS}-X_{\rm TP}},\quad
a_0=-s{X_{\rm HYS}+X_{\rm TP}\over X_{\rm HYS}-X_{\rm TP}}.$$
Thus in transport coordinates the drift is $[-x^3+\beta x+\mu_0+F]/(a_1 I')$ and the state noise has amplitude $\sigma$. Since $a_1<0$ for AMOC here, the physical-coordinate coefficient in Huntingford's Eq. 7 is $c_p=a_1 I'<0$ while the unscaled-coordinate inertia $I'=c'_p$ is positive; the stable branch is the smallest cubic root and hence has larger transport. Adding independent white noise to the linearly coupled forcing yields the same diffusion family up to its amplitude. Colored noise and additional state variables are different models.

As a baseline check, the paper's illustrative parameter choices $(F_{\rm TP},F_{\rm HYS},X_{\rm TP},X_{\rm HYS})=(2.3,0.4,8.4,10.85)$ give $\beta=1.82634854$, $a_0=-6.13049938$, $a_1=0.63693500$, $\mu_0=-1.35$ and $X_{\rm PI}=7.06684034$, within 0.007 of the paper's reported 7.06. For the same example with $c_p=50$, $F=2$, $X(0)=8$, forward Euler with 0.1-year steps gives $X(15)=7.96546269$ and an adaptive ODE solver gives $7.96549047$. This reproduces the paper's *example setup*, not an entire published figure.

## CESM input, estimation and separation

The exact files, sizes, units, object IDs and forcing histories are given in [data.md](data.md). The reference data are CESM's processed annual model output, not real-world measured AMOC. The standard experiment's ramp rises at 0.0003 Sv/year and reverses. Its published collapse onset near 0.525 Sv is used **retrospectively as a fold proxy**. The recovery proxy 0.093 Sv is inferred from the ramp equation $F=(4400-t)0.0003$ and the approximately year-4090 start of recovery in [van Westen and Dijkstra (2023), §3](https://arxiv.org/abs/2308.14098); it is not an exact stationary threshold reported by the authors. We use the ramp's year 1701–1750 mean, $X_{\rm TP}=9.87932791$, and years 4051–4090 mean, $X_{\rm HYS}=4.75565933$. These states are not stationary fold measurements. In particular, the paper distinguishes a 0.495–0.51 Sv static-equilibrium upper bound, and 0.465–0.48 Sv critical range for direct branches, from the later 0.525 Sv ramp collapse. No conversion to degrees of warming is estimated.

The resulting coefficients are $\beta=0.68035737$, $a_0=1.36025157$, $a_1=-0.18589037$, $\mu_0=-0.309$. Forcing varies as $0.0003t$ in the calibration period. In years 451–900, remove a linear trend; fit $I'$ so the mean of $e^{-\lambda_t/I'}$ equals the observed residual lag-one ratio 0.32915893, with $\lambda_t=3x_*^2-\beta$ at the high-state equilibrium. Set $\eta_t=e_{t+1}-e^{-\lambda_t/I'}e_t$ and $q_t=(1-e^{-2\lambda_t/I'})/(2\lambda_t/I')$. Estimate $\sigma^2=\operatorname{mean}(\eta_t^2/q_t)$. This yields $I'=1.53926382$ and $\sigma=1.01142137$ Sv/$\sqrt{\rm yr}$. The baseline simulations use instantaneous annual tangent observations. For a descriptive colored-noise comparator only, fit an AR(10) to $\eta_t$ on the same interval; its innovation SD is 0.60705197 and maximum characteristic-root modulus 0.93554915. The ten coefficients are in the generated `results/results.json` and printed in [the full output](../check_output.txt).

The only observation windows used to fit inertia, noise, AR coefficients and alarm thresholds are within 451–900. The three 200-year fluctuation blocks, 1001–1200, 1201–1400 and 1401–1600, are held out from those fits but occur in the **same** ramp; the later 1701–1750 and 4051–4090 endpoint choices use future data from that same experiment. Thus the blocks are neither a blinded prospective test nor independent of the full surrogate construction. Fixed-forcing, half-rate and Hist/RCP continuations are out-of-calibration trajectories, but they share initial states and are not independent ESM realizations.

## Fluctuation comparison and survival

For a detrended block $e_1,\ldots,e_n$, let $\hat r_k=\sum_{t=1}^{n-k}e_te_{t+k}/\sum_{t=1}^ne_t^2$ and $Q=\hat r_5-\hat r_2$. The three ramp test windows give $Q=0.09223,0.09913,0.13468$ and mean $0.10868$. A 10,000-run seeded simulation gives the following 2.5–97.5% ranges for the **mean** $Q$: white tangent [−0.34150, −0.12229], full nonlinear white cubic [−0.28583, −0.04525], and colored-noise tangent [−0.04504, 0.17044]. The corresponding conditional Monte Carlo exceedance fractions with the plus-one convention are 0.000100, 0.000100 and 0.17808. They condition on the fitted parameters, selected statistic, forcing path and simulation design; they are not calibrated population-wide hypothesis tests. The colored comparator is a linear tangent process, not a fitted nonlinear colored cubic.

The white nonlinear ensemble has only 4,191, 234 and **zero** paths remaining on the initial side of the intermediate root by the ends of the three test windows. All 10,000 have crossed that boundary by year 1600; the simulation summaries retain escaped paths, and survivor-conditioned results are separately reported where survivors exist. This undermines treating its late summaries as high-state precursor predictions. The mean equilibrium transport predicted by the cubic in 451–900 is 12.127 Sv versus the observed 14.620 Sv; this is a further warning that the proxy calibration is imperfect. A separate 3,000-run seed with 0.025-year instead of 0.1-year numerical steps also has no survivors by 1600 and gives similar $Q$ ranges. No claim is made that a different fitting objective could not improve the model.

## Restriction for annual averages

For fixed forcing the additive-noise cubic is a stationary reversible diffusion when initialized from its invariant distribution. Its self-adjoint Markov semigroup $P_t$ satisfies, for any centered observable $f$, $C(t)=\langle f,P_tf\rangle=\|P_{t/2}f\|^2\ge0$ and $C(t)$ is nonincreasing. By the spectral theorem $C(t)=\int e^{-\lambda t}d\nu(\lambda)$, $\nu\ge0$. For annual averages $Y_n=\int_0^1 f(X_{n+u})du$, $h\ge1$ gives
$$C_Y(h)=\int_0^\infty e^{-\lambda h}
\left(\int_0^1e^{\lambda u}du\right)
\left(\int_0^1e^{-\lambda v}dv\right)d\nu(\lambda),$$
so $C_Y(5)-C_Y(2)\le0$. This holds for nonlinear observables and independent white measurement error, not for arbitrary colored forcing, correlated measurement error, explicit transient forcing or conditional survival.

Estimate the difference without estimating a mean via common start years:
$$\widehat D=\frac{1}{2(n-5)}\sum_{i=1}^{n-5}\{(Y_{i+2}-Y_i)^2-(Y_{i+5}-Y_i)^2\}.$$
On the three noncollapsing direct fixed-forcing branches, the 300-year estimates are 0.08647, 0.12283 and 0.04108 Sv². Their equally weighted mean is 0.08346, with circular block-20 percentile interval [0.03719, 0.13464], 9,999 draws, seed 9921007. A separate indexed-block implementation with a separate seed gives [0.03648, 0.13404]. On the last 100 years the individual estimates are 0.01130, −0.02123 and 0.13476, and the mean is 0.04161, with block-20 interval [−0.00266, 0.08742]. Other short-tail block lengths can change the sign of the interval endpoint; [lag-order.md](lag-order.md) lists all of them. These are descriptive branch-weighted estimates, not three independent climate ensembles. Stationarity, equilibration and bootstrap independence are unverified.

## Out-of-calibration warnings

[alarms.md](alarms.md) specifies all four indicators, exact likelihood, quantile training, persistence, event dating, scenario-level records and sensitivity tests. Briefly, on each trailing 50-year detrended record the tangent score is a Gaussian projected log-likelihood ratio between reference forcing 0.200 and near-fold proxy 0.500 Sv, at the fitted diffusion and local decay rates $r_0=1.12121$ and $r_1=0.26666$ yr⁻¹. The other scores are detrended variance, lag-one Pearson correlation and negative mean. Each uses its own empirical 95th percentile in the ramp calibration years. An alarm requires five consecutive exceedances and is dated at the fifth. The outcome is the first trailing 20-year transport mean below 5 Sv on a path whose final 50-year mean is below 5 Sv; a hit must occur strictly 1–100 years earlier. On the recovering trajectory every flag is counted as false for that endpoint. A flagged year is not an independent alarm episode.

| Path | Low-state year | Tangent lead | Variance lead | Lag-one lead | Level lead |
|---|---:|---:|---:|---:|---:|
| 0600/RCP4.5 | recovery | 5 false years | 4 | 49 | 187 |
| 0600/RCP8.5 | 2147 | miss | miss | 100 | 89 |
| 1500/RCP4.5 | 2202 | miss | miss | miss | 100 |
| 1500/RCP8.5 | 2108 | 61 | 63 | miss | 98 |

The point-sample tangent and variance miss the half-rate 0.534 Sv break at year 2559. They flag 47/40/0 versus 56/41/0 years over the final 500 years of fixed branches 0600/1500/1550, and zero/zero/zero each during only the final 100 years. Varying window, persistence, percentile and outcome threshold changes results; e.g. 100-year windows give both methods 2/3 hits at 164 versus 138 recovery false years. Eight additional one-factor surrogate-parameter settings produce the same tangent 1/3 hits and five recovery false years, but do not make the altered endpoint inputs independent observations.

Crucially, CESM records are annual averages, whereas the original tangent alarm uses a point-sampled OU covariance. Replacing its observation covariance by the exact average of a continuous OU, while keeping the point-fit latent parameters and recalibrating only the score cutoff, yields 64-year lead and three recovery false years, with the other two collapses still missed. A full annual-average parameter refit is not done. Both covariance versions therefore show that this small retrospective test cannot settle the comparative-skill question.

## Independent verification and remaining work

An independent checker recomputes the paper example and all observed ramp moments; a separate implementation uses bracketing, AR whitening and restricted likelihood to reproduce 288 scenario/method/settings and all dates. The tail audit uses independent scalar arithmetic and explicit indexed blocks; it checks annual-average covariance ordering by quadrature and reproduces every final-100-year alarm. The parameter and annual-average extensions use independent Gaussian GLS and verify 64 and 8 tangent histories respectively. [check_output.txt](../check_output.txt) contains all commands and stdout from a clean input set; [log.md](../log.md) records the run history. This is not the problem's official checker.

To resolve the original question more fully one would need independently calibrated stationary branches, realistic observation and noise models, a true temperature-to-parameter calibration, and enough independent ESM warming/cooling runs to assess false alarms, misses and lead times without using known outcomes for design. Current results are compatible with colored or multivariate dynamics and do not estimate real-world AMOC tipping time.
