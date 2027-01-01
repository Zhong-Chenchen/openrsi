# Finite-window summary

Values are exploratory single-trajectory diagnostics; see ANALYSIS.md and STATIONARITY.md for definitions and limitations.

| Case, time | τ_RHS | τ_eq fixed | τ_RHS/τ_eq | k√(2E_low)τ | coherent fraction | centered τ |
|---|---:|---:|---:|---:|---:|---:|
| ABC, kf=3, N=24, 40–80 | 14.618 | 7.165 | 2.040 | 6.230 | 0.807 | 6.996 |
| CBA, kf=3, N=24, 40–80 | 6.335 | 10.592 | 0.598 | 1.692 | 0.394 | 4.976 |
| ABC, kf=4, N=24, 40–80 | 29.040 | 5.372 | 5.406 | 12.574 | 0.971 | 5.248 |
| CBA, kf=4, N=24, 40–80 | 8.504 | 8.135 | 1.045 | 2.448 | 0.693 | 4.893 |
| ABC, kf=5, N=30, 40–80 | 29.209 | 5.354 | 5.455 | 12.365 | 0.957 | 6.675 |
| CBA, kf=5, N=30, 40–80 | 9.480 | 8.180 | 1.159 | 2.656 | 0.716 | 5.196 |
| ABC, kf=4, N=32, 40–80 | 26.947 | 5.302 | 5.082 | 11.819 | 0.937 | 7.416 |
| CBA, kf=4, N=32, 40–80 | 6.814 | 7.493 | 0.909 | 2.130 | 0.646 | 4.164 |
| ABC, kf=4, N=40, 40–80 | 25.052 | 5.242 | 4.779 | 11.097 | 0.945 | 6.023 |
| CBA, kf=4, N=40, 40–80 | 6.938 | 7.432 | 0.933 | 2.186 | 0.470 | 5.124 |
| CBA phase, kf=4, N=24, 40–80 | 7.389 | 8.615 | 0.858 | 2.009 | 0.546 | 5.366 |
| ABC, kf=4, N=24, 80–200 | 25.806 | 5.162 | 4.999 | 11.620 | 0.930 | 6.943 |
| CBA, kf=4, N=24, 80–200 | 9.356 | 7.890 | 1.186 | 2.777 | 0.385 | 7.360 |

Standard errors below are block-to-block sample standard deviations divided by the square root of the number of blocks. Blocks are serially correlated; these values are not validated confidence intervals. The energy and target-U changes compare the second half with the first, divided by their mean.

| Case, time | SE ratio: 4 blocks | 5 blocks | 10 blocks | 20 blocks | kmax η | edge/E | ΔE_low | ΔU | B/D |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ABC, kf=3, N=24, 40–80 | 0.214 | 0.189 | 0.141 | 0.123 | 0.777 | 0.0024 | 0.057 | 0.004 | -0.059 |
| CBA, kf=3, N=24, 40–80 | 0.072 | 0.057 | 0.049 | 0.038 | 0.812 | 0.0164 | -0.201 | 0.059 | -0.062 |
| ABC, kf=4, N=24, 40–80 | 0.308 | 0.345 | 0.268 | 0.201 | 0.594 | 0.0098 | 0.103 | 0.006 | -0.657 |
| CBA, kf=4, N=24, 40–80 | 0.188 | 0.184 | 0.126 | 0.098 | 0.620 | 0.0581 | 0.316 | 0.653 | 0.102 |
| ABC, kf=5, N=30, 40–80 | 0.358 | 0.300 | 0.234 | 0.222 | 0.610 | 0.0131 | 0.163 | 0.451 | -0.344 |
| CBA, kf=5, N=30, 40–80 | 0.172 | 0.139 | 0.105 | 0.079 | 0.628 | 0.0769 | -0.053 | 0.312 | -0.168 |
| ABC, kf=4, N=32, 40–80 | 0.370 | 0.355 | 0.319 | 0.273 | 0.850 | 0.0015 | 0.012 | 0.085 | -0.116 |
| CBA, kf=4, N=32, 40–80 | 0.087 | 0.095 | 0.083 | 0.062 | 0.887 | 0.0118 | 0.314 | 0.333 | -0.064 |
| ABC, kf=4, N=40, 40–80 | 0.539 | 0.599 | 0.437 | 0.341 | 1.101 | 0.0007 | 0.027 | 0.010 | 0.191 |
| CBA, kf=4, N=40, 40–80 | 0.118 | 0.118 | 0.088 | 0.067 | 1.151 | 0.0052 | 0.012 | 0.253 | -0.013 |
| CBA phase, kf=4, N=24, 40–80 | 0.109 | 0.097 | 0.072 | 0.051 | 0.629 | 0.0571 | 0.049 | -0.497 | 0.219 |
| ABC, kf=4, N=24, 80–200 | 0.457 | 0.522 | 0.361 | 0.261 | 0.595 | 0.0099 | 0.028 | 0.151 | 0.077 |
| CBA, kf=4, N=24, 80–200 | 0.233 | 0.195 | 0.147 | 0.103 | 0.619 | 0.0564 | -0.198 | -1.462 | 0.007 |

For the first window, four blocks have length 10; for the 80–200 continuation they have length 30. B/D is a closed-window quadrature check, whereas the main τ uses half-open samples. N40 entries use the corrected integer wavenumber grid. All ratios and drift values are dimensionless.
