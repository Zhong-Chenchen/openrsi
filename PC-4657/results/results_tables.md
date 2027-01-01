# Result tables

## Fixed-dimensional single-tracer bounds

For Z=rho*kappa_d*R^d, a=2^(d/2)-1 and the X-weighted well-centered shape law, Var(log V | R)>=exp(-aZ)*Var(X)/M^2 and TV(state, volume-biased | R)>=exp(-aZ)*Var(X)/(M E X), at almost every R.

| d | Var(X)/M^2 | Var(X)/(M E X) | stable-root intensity / rho | variance bound at Z=d-1 |
|---:|---:|---:|---:|---:|
| 2 | 0.02647073 | 0.03340704 | 1 | 0.00973804 |
| 3 | 0.03410680 | 0.05710421 | 1.85055083 | 0.000880419 |
| 4 | 0.02852558 | 0.06576978 | 4.74074074 | 0.00000352034 |
| 5 | 0.01950747 | 0.06363071 | 15.04924083 | 0.000000000158641 |

The numbers are summaries of outward-rounded intervals in [dimensions.json](dimensions.json). The state-intensity Palm law and its radius/shape formulas are prior work. The fixed-d lower-bound functions become small as d grows; this does not show the actual variances vanish.

## Rigorous state-Palm single-tracer bounds

The stronger planar bound is Var(log V|R)>=C_log exp(-aZ) for almost every R, where C_log=pi^2/6-2+2log(2)-2log(2)^2 and a=0.26838309914458708.... At Z=1 the right side is approximately 0.05376954803247 and is rigorously >0.05376954. For the rho=1 bands of half-width 0.04, 0.08, 0.12 below, its outward-rounded lower bounds are respectively >0.05371008, >0.05353284 and >0.05324136. See [log_area_certificate.json](log_area_certificate.json). The remainder of this section retains the earlier weaker bounds for comparison.

For every rho>0 and almost every R>0, Var(log V | R) >= C exp(-rho*R^2*G_max), with C=(16/27)[53/48-(pi/8+2/pi)^2]>0.02647 and G_max=pi/8+3sqrt(3)/4. The lower-bound function at rho=1, R=1/sqrt(pi) exceeds 0.0154. Unconditionally the bound is C/(1+G_max/pi)^2>0.01118.

| rho=1 radius band centered at 1/sqrt(pi) | rigorously rounded-down lower bound |
|---:|---:|
| half-width 0.04 | >0.01542 |
| half-width 0.08 | >0.01534 |
| half-width 0.12 | >0.01521 |

These are infinite-plane intensity-Palm bounds. The finite-sample table below averages state variances within equally weighted disorder samples and is not the same measure. The improved finite-band integrals are in [lune_singleton.json](lune_singleton.json); the weaker annulus bounds and independent shape quadrature are in [shape_isolation.json](shape_isolation.json) and [shape_isolation_independent.json](shape_isolation_independent.json).

## Singleton and adjacent-predecessor checks

The infinite Poisson state-Palm singleton fraction is 0.52616075435 by angular quadrature of the exact formula. In the 12 fixed-count periodic samples, 425 of 777 states are singleton basins: pooled 0.54698 and equal-disorder mean 0.54462. These correlated finite-sample observations are not a test with 777 independent trials. The 3,000 conditioned Poisson-neighborhood Delaunay enumerations found no lune/adjacent-predecessor or lune/singleton discrepancies; 429 nonadjacent direct predecessors were also found. See [lune_baseline_compare.json](lune_baseline_compare.json) and [lune_geometry_independent.json](lune_geometry_independent.json).

| Sampling law | Infinite Poisson singleton probability, quadrature | Mean over 12 finite disorder samples |
|---|---:|---:|
| Uniform state | 0.52616075 | 0.54462301 |
| Uniform initial position, all positions in denominator | 0.23979359 | 0.24574748 |

The uniform-start data use the sum of clipped singleton basin areas divided by L^2=64 in each sample. The exact Palm expression, numerical integrations and per-sample values are in [sampling_laws.json](sampling_laws.json); an independent quadrature and Gamma-integral check is in [sampling_laws_independent.json](sampling_laws_independent.json). At fixed R the state and size-biased laws have total variation at least 0.03340 exp(-rho R^2 G_max), for almost every R. The unconditional TV for both marked states and scalar V exceeds 0.295 by [log_area_certificate.json](log_area_certificate.json). Independent quadrature gives lower/upper integral bounds approximately 0.297569398/0.432386281, not certified decimal values of TV; the older singleton-event difference is approximately 0.28636717.

## Exact single-tracer 2-D baseline (M=64, L=8, rho=1, 12 disorder seeds)

| epsilon | mean state-uniform Var(log V) | mean volume-weighted Var(log V) | mean states | mean simplex shape | mean within-sample corr(log V, shape) |
|---:|---:|---:|---:|---:|---:|
| 0.04 | 0.072464 | 0.068478 | 5.92 | 0.7282 | 0.0002 |
| 0.08 | 0.108817 | 0.104118 | 12.00 | 0.7407 | 0.0897 |
| 0.12 | 0.146488 | 0.134011 | 19.92 | 0.7354 | 0.0636 |

Area and independent-start checks: maximum relative area-sum error 4.44e-16; 100,000-start L1 errors for seeds 20270101 and 20270102 were 0.01785 and 0.01759; maximum per-state absolute errors were 0.00150 and 0.00141.

Pooled diagnostic correlations over all states in the band were corr(log V, n_simplex) = 0.603, 0.536, 0.519 and corr(log V, mean simplex shape) = 0.211, 0.117, 0.069 for epsilon 0.04, 0.08, 0.12. These are descriptive within-disorder/pooled diagnostics; no causal regression is claimed. Each row retains its disorder sample, simplex count, full-triangle shape factor, circumradius and path bottleneck.

## Two-particle terminal-key diagnostics

The four-decimal contact/position keys can split continuous terminal families. Their frequency variances are not established basin-volume variances. The independently assembled 12,000-endpoint raw versus clipped LP audit and the per-sample, per-protocol all/paired/retry-free/full-rank key sensitivities are in [terminal_lp_audit.md](terminal_lp_audit.md) and [key_frequency_sensitivity.csv](../data/independent_lp_recheck_v1/key_frequency_sensitivity.csv).
