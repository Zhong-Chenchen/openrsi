# Out-of-calibration warning experiment on CESM trajectories

## Design and data

The fitted white-noise cubic supplies a specific, testable indicator. It compares the fluctuation patterns predicted by two local linearizations, well inside the high-AMOC branch and close to its end. This comparison concerns a particular warning design applied to the same observable across forcings. All calibration came from the standard-rate CESM freshwater experiment, including retrospectively selected collapse and recovery endpoints. The four historical/RCP series, the half-rate trajectory and the three fixed-forcing runs supplied no estimated parameters, training samples or alarm thresholds. They have common ancestry. The qualitative scenario outcomes in [van Westen et al. (2025), §§3.1 and 5, Figs. 3 and 10](https://esd.copernicus.org/articles/16/2063/2025/esd-16-2063-2025.html) were known. The design recorded in [the log](../log.md) preceded downloading the RCP transport data. The published [data repository](https://github.com/RenevanWesten/AMOC-Saddle-Node) stores the four historical/RCP series under `Data/CESM_{0600,1500}_climate_change/Ocean/AMOC_transport_depth_0-1000m_RCP{45,85}.nc`. File identities and the original plotting scripts can be checked with [the complete download script](../src/fetch_data.py) and [manifest](../src/data-manifest.json). Both scenario pairs have identical observations through 2005, which the program checks. Use 2006–2499 for monitoring. The two initial states retain fixed freshwater forcing of 0.18 or 0.45 Sv, while historical and RCP climate forcing is applied; the half-rate run is freshwater forcing only.

## Calibrated score

Write the fitted cubic in coordinate $x=a_0+a_1 X$. At freshwater forcing $F$, let $x_-$ be the smallest root of $-x^3+\beta x+\mu_0+F=0$. The tangent fluctuations in transport $X$ have mean-reversion rate $r=(3x_-^2-\beta)/I'$ and transport diffusion amplitude $\sigma$. Use $F_0=0.200$ and $F_1=0.500$ Sv, giving $r_0=1.12121$ and $r_1=0.26666$ per model year for the retrospectively calibrated $0.525$ Sv fold proxy. These are two reference fluctuation laws. No conversion of a temperature scenario into a freshwater forcing is assumed. In particular $0.500$ need not be on a stable branch of an alternative fitted cubic.

For annual samples the stationary Gaussian tangent covariance is
$$
K_{ij}(r)=\sigma^2 e^{-r|i-j|}/(2r).
$$
For a trailing vector $y$ of length $w=50$, choose orthonormal columns of $U$ spanning the complement of the constant and linear trends. Put $z=U^T y$ and $S_j=U^TK(r_j)U$. Score the log likelihood of the projected near-fold law relative to the projected reference law by
$$
s=\tfrac12\big[z^T(S_0^{-1}-S_1^{-1})z+\log\det S_0-\log\det S_1\big].
$$
This is an exact Gaussian contrast for the local models. Nonlinear or colored-noise prediction can give different scores. The independent implementation whitens the original series by the AR(1) innovations and eliminates the linear trend with generalized least squares. For the design $D=(1,t)$ it uses $\det S=\det K\,\det(D^TK^{-1}D)/\det(D^TD)$, from the Schur complement in an orthonormal basis completing $U$. The residual quadratic form equals the minimized weighted sum of squares.

## Benchmark and scoring

Compare to the variance (divisor $w$) and lag-one Pearson correlation of linearly detrended residuals, plus the negative trailing mean as a simple level control. Each method has its own empirical 95th percentile over the 401 overlapping windows entirely within model years 451–900 of the full-rate simulation. This matches the calibration quantile, not the realized test false-alarm rate. Thresholds are −5.203307, 0.459308 Sv², 0.291346 and −14.052792 Sv, respectively. A year is flagged if each of the last five eligible scores exceeds threshold. Date the flag at the fifth year or later. Every subsequent qualifying year is counted. Thus long episodes can contribute many **flagged years**. The predictor uses only current and earlier observations. The future is used for outcome labels.

Classify a low-state outcome by the final 50-year average being below 5 Sv. For that outcome date the first trailing 20-year mean below 5 Sv. Call a flag a 100-year hit when it occurs from 100 to 1 years before that date. The longest lead in that interval can come from an already active episode. A threshold crossing is a late stage of decline and need not measure loss of stability. Early flags and flags on a recovering run are reported separately. No significance or population success rate is inferred from four related paths.

| CESM initial branch, scenario | Low-state year | Tangent | Variance | Lag one | Negative mean |
|---|---:|---:|---:|---:|---:|
| 0600, RCP4.5 | recovery | 5 false years | 4 false years | 49 false years | 187 false years |
| 0600, RCP8.5 | 2147 | miss | miss | 100 | 89 |
| 1500, RCP4.5 | 2202 | miss | miss | miss | 100 |
| 1500, RCP8.5 | 2108 | 61 | 63 | miss | 98 |

Numbers on the three low-state rows give lead in model years within the horizon. Tangent and variance have zero earlier flagged years on the three collapsing runs. Lag one has six and the level control 92. Tangent and variance each hit the same one of three cases, with variance two years earlier and one fewer flagged year on the recovering run. Lag one hits a different case. The apparent advantage of the level control on hits coincides with sustained false flags.

The primary covariance treats annual means as point samples. As a post-hoc observation-operator sensitivity, replace it by the exact covariance of non-overlapping **annual averages** of the same stationary OU tangent. If $V=\sigma^2/(2r)$, then $K_0=2V(r-1+e^{-r})/r^2$ and $K_h=Ve^{-r(h-1)}(1-e^{-r})^2/r^2$ for integer $h\ge1$. Keep the point-fit latent parameters fixed and refit each score's empirical threshold; this is not an annual-average recalibration. The tangent method again hits only 1500/RCP8.5, but first flags in 2044, 64 years before its 2108 low-state threshold, and has three false years on recovery; variance remains at 63 years and four false years. The half-rate break remains a miss. The altered ordering on one case illustrates why neither setting supports a reliable advantage claim. Direct kernel quadrature, full-covariance GLS and all eight alarm histories are independently checked in [observation_sensitivity.py](../src/observation_sensitivity.py) and [its complete output](../logs/observation-sensitivity.txt).

In the half-rate simulation the paper's break estimate 0.534 Sv corresponds to year 2559 under $F=0.45+0.00015(t-1999)$. The tangent score and variance both miss the last 100 years, with six and ten earlier flagged years. Lag one has a flag at 69 years' lead and 65 earlier flagged years. The negative mean is already active before the horizon. On the final 500 years of the noncollapsing 0600, 1500 and 1550 branches the tangent method flags 47, 40 and zero years and variance 56, 41 and zero. These branches also include adjustment. Neither a low-state threshold nor the published break is the static fold.

For the **last 100 years only**, while retaining the preceding observations needed for the 50-year lookback and five-year persistence, both tangent and variance flag zero years in all three branches. Lag one flags 11, 0 and 0; negative mean flags 0, 100 and 100. This is a sensitivity to monitoring period, not a replacement for the full-branch false-alarm record. The years are 1001–1100, 1901–2000 and 1951–2050 in the three model-time coordinates. Every last-100 flag was independently reproduced in [audit_tail.py](../src/audit_tail.py).

## Sensitivity and replication

The conclusion is local to the chosen rule. A 25-year instead of a 50-year window gives 0/3 tangent and variance hits. A 100-year window gives 2/3 for both with 164 and 138 false years on recovery. Requiring only one exceedance gives 2/3 versus 1/3 at 20 versus 10 false years. At persistence ten the scores give 0/3 versus 1/3 with zero false years each on that run. The full nine one-factor settings, dates and threshold values are in [alarms.json](../results/alarms.json). All **288** run-by-setting-by-method records, including the flagged years, were reproduced independently. The largest threshold discrepancy was below $1.4\times10^{-11}$.

Eight additional **model-parameter** settings refit inertia and noise on the same training interval: fold proxies 0.495, 0.505, 0.515 and 0.525 Sv; recovery proxies 0.075, 0.093 and 0.110 Sv; and near-fold offsets 0.010, 0.025 and 0.050 Sv, varied one at a time. The endpoint state values were held fixed, so alternative inputs are a sensitivity exercise rather than independent estimates of static folds. All eight gave the same two tangent flag years, 2047–2048, on 1500/RCP8.5, the same five recovery flag years, 2037–2041, and no other 100-year RCP hit; the half-rate break remained a miss. Each of the 64 scenario histories and all eight thresholds were independently recomputed with the whitening implementation. See [parameter-sensitivity.json](../results/parameter-sensitivity.json) and [the code](../src/parameter_sensitivity.py). This robustness is within a small, post-hoc grid and does not establish comparative skill.

Run `python src/half_rate_source.py`, `python src/alarms.py` and `python src/verify_alarms.py` after obtaining the calibration and fixed runs. See the full [analysis](../logs/alarms.txt) and [independent checks](../logs/verify-alarms.txt).
