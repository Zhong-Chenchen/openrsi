# NYC annual LODESMap results, 2002–2022

This descriptive series uses the pinned third-party LODESMap `JT00` job aggregates, 2020 tract codes, and a fixed assignment of NYC tracts to 64 or 96 geographic groups. It contains 21 actual state/year files. The files have not been checked against Census originals, and their public object modification dates precede the current official LODES 8.5 vintage. The source processing, cross-state inclusion, geometry, models, job-pair construction, and 2019/2022 tract-matrix checks are described in [lodesmap_pilot.md](lodesmap_pilot.md).

The 2,325 tracts with the selected fixed NYC geometry define the analytic geography in every year. This excludes source records involving unmatched tract codes, which include `36047990100` and `36081990100`, the water tracts absent from the selected simplified geometry. `annual_lodesmap_ny.json` reports the unmatched resident-job and internal-OD job counts for each year. For example, 2002 has 57 resident jobs without geometry, of which 47 have workplaces in NYC. The source records are not silently assigned to a nearby tract.

All model inputs are job counts. For each year, the OD model uses all eligible directed pairs in the given fixed distance band, including zero cells, with separate origin and destination effects. The directed-pair result is estimated separately for each two-year comparison with 2002 and is conditional on the pair's two-year total. It is not a single panel model simultaneously fitted across all 21 years. The opportunity model uses products of home-group job totals as its exposure and combinations of jobs assigned to the same NYC workplace group as its constructed outcome. Neither output establishes interactions, actual attendance, internet effects, or causal explanations.

## Point estimates

| Groups | Distance range | OD gamma, 2022 − 2002 | Directed-pair OD change, 2022 − 2002 | Opportunity gamma, 2022 − 2002 |
| ---: | --- | ---: | ---: | ---: |
| 64 | 2–50 km | −0.095925 | −0.132127 | +0.094268 |
| 64 | 1–10 miles | −0.073016 | −0.120659 | +0.066428 |
| 96 | 2–50 km | −0.125090 | −0.146748 | +0.096542 |
| 96 | 1–10 miles | −0.099947 | −0.142725 | +0.068192 |

The first two columns of estimates use commuting-job OD counts and different fixed effects. The last uses a constructed job-combination outcome and a separable exposure. Their exponents have different interpretations. The annual ordinary least-squares slope of the 64-group 2–50 km OD gamma is −0.005534 per year. The corresponding opportunity slope is +0.005550 per year. These summarize this set of years and contain no adjustment for time-varying reporting, source composition or autocorrelation.

| Year | OD gamma | Directed-pair change from 2002 | Shared-work-group opportunity gamma |
| ---: | ---: | ---: | ---: |
| 2002 | 1.154182 | — | 0.276812 |
| 2003 | 1.160486 | +0.001538 | 0.273913 |
| 2004 | 1.162062 | −0.003687 | 0.285051 |
| 2005 | 1.165226 | −0.000310 | 0.294022 |
| 2006 | 1.147100 | −0.013005 | 0.288224 |
| 2007 | 1.152997 | −0.005494 | 0.275274 |
| 2008 | 1.180266 | +0.012368 | 0.299995 |
| 2009 | 1.141296 | +0.006543 | 0.267591 |
| 2010 | 1.129831 | −0.005062 | 0.272146 |
| 2011 | 1.128272 | −0.004397 | 0.275811 |
| 2012 | 1.123195 | −0.010141 | 0.273525 |
| 2013 | 1.130982 | −0.004412 | 0.276233 |
| 2014 | 1.108614 | −0.028888 | 0.274413 |
| 2015 | 1.120773 | −0.061615 | 0.343006 |
| 2016 | 1.107049 | −0.078538 | 0.339111 |
| 2017 | 1.102417 | −0.083653 | 0.343064 |
| 2018 | 1.089996 | −0.094778 | 0.362059 |
| 2019 | 1.080771 | −0.104187 | 0.365174 |
| 2020 | 1.056395 | −0.129597 | 0.377177 |
| 2021 | 1.063212 | −0.132352 | 0.376799 |
| 2022 | 1.058256 | −0.132127 | 0.371080 |

The opportunity increase is not smooth. Its 2014–2015 change is +0.068593, a large fraction of the 2002–2022 endpoint change. In a post-observation analysis for 64 groups and 2–50 km, omitting each workplace group individually gives changes from +0.035285 to +0.091408. Omitting group 7 gives the lower endpoint. NYC residents' jobs assigned to this group fall from 247,977 to 130,311 between 2014 and 2015.

Group 7 contains 33 Kings County and three Manhattan tracts. Within it, jobs assigned to tract `36047000900` from NYC residents represented in the fixed tract geometry fall from 135,762 to 9,376. Removing only this tract's contributions from the shared-workplace numerator gives a 2014–2015 change of +0.033589. The resident-job exposures stay unchanged. The tract and group were selected after observing the jump, and the calculation does not establish why their source counts changed. Detailed checks are in `opportunity_step_sensitivity.json` and `opportunity_step_group7.json`.

## Spatial deletion and resampling sensitivities

The following are paired eight-block spatial-deletion standard errors for the 2002–2022 changes in the point-estimate table. Each deletion removes the same geographic block in both years from the home and workplace axes. The opportunity deletion also removes that block from the set of shared workplaces.

| Groups | Distance range | OD change SE | Directed-pair change SE | Opportunity change SE |
| ---: | --- | ---: | ---: | ---: |
| 64 | 2–50 km | 0.148844 | 0.113024 | 0.263827 |
| 64 | 1–10 miles | 0.108433 | 0.081007 | 0.124892 |
| 96 | 2–50 km | 0.125089 | 0.101471 | 0.274665 |
| 96 | 1–10 miles | 0.094428 | 0.078212 | 0.142210 |

For the 64-group 2–50 km specification, 500 paired block-resampling fits produced 2.5%–97.5% percentile ranges of [−0.316363, +0.009118] for OD, [−0.309554, −0.043036] for directed-pair OD, and [−0.255062, +0.125518] for opportunity. Eight blocks were sampled with replacement in both years and replicated on both home and workplace axes. All 500 fits converged without recorded separated cells or margin-pruning events. The complete draws are in `bootstrap_2002_2022_km_500.json` and all eight deletion estimates for each specification are in `endpoint_lodesmap_jackknife.json`.

The two spatial procedures give different results. For example, the 64-group 2–50 km opportunity change is +0.094268 in the full data, while individual spatial deletions range from −0.207848 to +0.107867 and the block-resampling percentile range crosses zero. The results depend on the chosen blocks and omit disclosure protection, source processing, coverage and model uncertainty.

## Separable exposure and fixed effects

For a doubly constrained OD model with positive exposures, the product offset `log(E_i) + log(E_j)` can be absorbed into the origin and destination fixed effects. It adds no separately identifiable term to that model. On the 64-group data, numerical fits with and without the product offset give exponent differences of at most `5.42e-14` across 2002 and 2022 and the two distance ranges. Solver gradients and estimates are in `verify_offset_equivalence.json`. The opportunity model in this report uses a constructed outcome and an intercept with its product exposure, so it is a different specification.

## Reproduction and diagnostic record

`lodesmap_inputs.json` records the fixed static URLs, sizes, Parquet row counts and SHA-256 for the 21 annual NY files and four additional pilot-validation files. `lodesmap_ny_downloads.json` retains the original annual download log and available ETag checks. `annual_lodesmap_ny.py` reads these fixed local inputs, reconstructs the fixed geography and performs both models for both distance ranges and group counts. `annual_lodesmap_ny.json` contains annual model results, gradients, support counts and excluded jobs. `annual_lodesmap_ny_matrices.npz` contains the grouped yearly matrices, exposures, centroids and tract-to-group mappings, with SHA-256 `d9248a5874f8cc680940421ebfe090ca2c55073d9d9191e2727348e8a80a51db`. The script verifies the 2019 and 2022 annual OD and opportunity results against the prior pilot. All pair-model fits reported convergence, with no separated cells removed. The input and rebuild procedure is described in `reproduction.md`.

The 96-group 2010, 2–50 km original conditional root did not converge from its initial values. It retained positive origin and destination margins and four zero eligible cells. The separately implemented conditional Newton solver converged to 1.169100820357798. An independent iterative proportional fitting profile gave 1.169100820349714. The annual script records its use of the Newton fallback. Complete diagnostics and the first failed attempts are retained in `diagnose_2010.json` and [the work log](../../log.md).

The successful annual run used one CPU core, took 110.5 s and reached 347,068 KiB peak RSS. The exact command and environment are in [the work log](../../log.md). The 500-replicate run used one CPU core, took 387.8 s and reached 284,076 KiB peak RSS.
