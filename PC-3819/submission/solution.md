# PC-3819 solution: matched H-beta reverberation data and the reversal of R_Fe profile impact

## Scope and identity sets

This is an auditable partial answer to the matched-sample part of PC-3819. I first reproduce the two opened source tables and then use one likelihood, one cosmology prior and one uncertainty convention for paired substitutions. The 2112.00052 appendix has 118 H-beta observations, split into 59 low-R_Fe and 59 high-R_Fe rows. The 2512.13345 Average Scheme table has 113 AGN, 100 with all three flux proxies and 13 with missing broad-H-beta/[O III] fluxes.

The strict intersection contains 50 rows: 39 compact-name matches and 11 SDSS aliases whose decoded J coordinates agree with the 2112 RA/DEC at 0.00--0.285 arcsec. It is a strict same-identity set; the opened sources do not prove that all 50 are same-season observations. The raw candidate crosswalk has 70 rows. IRASF12397+3333 is excluded because its later name is truncated, and 3C273/PG1226+023 is excluded because the later table has no coordinates, seasons or source-reference fields. PG1001+291 has candidate_count=2 because 2112 also lists SDSSJ100402 as the same object with a second lag estimate from another group; the strict set keeps only PG1001+291 once. Both source tables have unique exact and normalized names internally.

The expanded sensitivity set adds 18 RM labels only after a row-by-row check of Grier et al. 2017 Table 1 RMID, SDSS name, RA, DEC and redshift. Every RM label has one unique 2112 coordinate match. All 18 belong to old reference group 4,c,beta. Grier monitoring began in 2014 and extended through 2015--2017, while the later Average Scheme combines campaigns and epochs. These 18 rows are therefore cross-season sensitivity pairs, not evidence that the strict 50 rows are same-season. RM301 is the largest old/Grier separation at 0.458 arcsec. The complete candidate, duplicate and season audit is in work/alias_season_audit.md.

## Likelihood and reported statistic

I use flat Lambda-CDM with H0=70 km s^-1 Mpc^-1 and 0 <= Omega_m <= 1. H0 is fixed because it is degenerate with the intercept in an AGN-only R-L fit. At every trial Omega_m I recompute the luminosity from the observed flux,

    D_L(z) = c(1+z)/H0 integral_0^z dz' / [Omega_m(1+z')^3 + 1 - Omega_m]^(1/2),
    log10 L = log10(4 pi) + 2 log10(D_L in cm) + log10 F.

The relation is y_i=log10(tau_i/day)=beta+gamma x_i, where x_i=log10(L_i/Lpivot). The R_Fe control adds k R_Fe,i. With beta profiled analytically, the Gaussian objective is

    NLL = 0.5 sum_i [(y_i-mu_i)^2/s_i^2 + log(2 pi s_i^2)],
    s_i^2 = sigma_int^2 + sigma_logtau,i^2 + gamma^2 sigma_logF,i^2
             + k^2 sigma_RFe,i^2 (for an R_Fe fit).

For the source-faithful baseline, 2112 uses its printed symmetrized lag error and 2512 chooses the directional upper or lower lag error as stated in that paper. For all paired substitutions I use one common symmetric first-order convention: the printed 2112 symmetrized error and the mean of the 2512 lower and upper day errors, converted to log10 errors. Reference-cosmology luminosities printed by either paper are never frozen.

The reported profile penalty is

    Delta_Omega = 2 [NLL(Omega_m=Omega) - NLL_min].

I quote Delta_0.3 because Omega_m=0.3 is the H(z)+BAO comparison point. The flat-Lambda-CDM acceleration boundary is Omega_m=2/3. A maximum at Omega_m=1 is a prior-edge optimum, not a detection. The profile penalty is not a posterior probability or a Jeffreys-scale claim.

## Baseline reproduction

The deterministic parser and source-faithful fit were run before any paired decomposition.

| data and relation | N | Omega_m at maximum | beta | gamma | k | sigma_int | -2 ln L |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2112 full, 2-parameter | 118 | 1.000 (edge) | 1.36068 | 0.42047 | -- | 0.23262 | 17.991 |
| 2112 full, R_Fe control | 118 | 1.000 (edge) | 1.56255 | 0.44956 | -0.27176 | 0.20932 | -2.975 |
| 2512 F5100, source-faithful | 113 | 1.000 (edge) | 1.38971 | 0.45339 | -- | 0.16453 | -28.497 |

The 2112 full 2-parameter fit gives Delta_0.3=4.718 and Delta_2/3=1.651. Its R_Fe control gives Delta_0.3=5.730 and Delta_2/3=1.945. The 2512 F5100 maximum reproduces the published likelihood to rounding. Literal independent H-beta and [O III] fits to the 100 complete rows do not reproduce the published line-proxy table values under the stated likelihood; the failed variants remain in work/debug_*.py and are not used as a new result. The paper's line-proxy values remain source claims only.

## Strict 50-row fit and replacement decomposition

On the strict 50 rows, the common symmetric audit gives:

| data and relation | N | Omega_m at maximum | Delta_0.3 | Delta_2/3 | sigma_int |
|---|---:|---:|---:|---:|---:|
| original 2112, 2-parameter | 50 | 1.000 (edge) | 1.523 | 0.645 | 0.21252 |
| later 2512 F5100 | 50 | 1.000 (edge) | 1.356 | 0.579 | 0.17709 |
| original 2112, R_Fe control | 50 | 1.000 (edge) | 0.811 | 0.304 | 0.13048 |

Thus the old observed R_Fe effect on the profile penalty is 0.811-1.523=-0.712. It reduces the penalty on this strict identity subset, but the remaining profile values are small and the maximum is at the boundary.

For each pair I replace delay, observed F5100 flux, or corrected redshift one field at a time and average all six replacement orders. The marginal changes are measured as new minus old in Delta_0.3:

| replacement | mean change | minimum | maximum |
|---|---:|---:|---:|
| delay | -0.435 | -0.565 | -0.305 |
| flux | +0.098 | +0.026 | +0.171 |
| redshift | +0.171 | +0.105 | +0.235 |
| all three | -0.167 | -- | -- |

The 50-row net effect is conditional on the validated identities and common symmetric errors. The direct three-proxy audit on the 100 complete 2512 rows gives mean log10(F_Hbeta/F5100)=-1.720 (SD 0.231) and mean log10(F_[OIII]/F5100)=-2.174 (SD 0.518). These are measured tracer ratios, not luminosity-distance offsets.

## Cross-season 68-row sensitivity and R_Fe impact reversal

Adding the 18 Grier-confirmed RM rows gives the following same-convention results:

| data and relation | N | Omega_m at maximum | Delta_0.3 | Delta_2/3 | k |
|---|---:|---:|---:|---:|---:|
| original 2112, 2-parameter | 68 | 1.000 (edge) | 5.080 | 1.994 | -- |
| later 2512 F5100 | 68 | 1.000 (edge) | 4.411 | 1.694 | -- |
| original 2112, R_Fe control | 68 | 1.000 (edge) | 6.511 | 2.437 | -0.42988 |

The six-order 68-row decomposition is delay -1.036 (range -1.250 to -0.826), flux +0.207 (+0.091 to +0.318), redshift +0.161 (+0.056 to +0.268), for a net -0.669. The old R_Fe effect is now 6.511-5.080=+1.432. The fitted coefficient remains negative; the change is in the cosmological profile impact caused by adding a cross-season source group. Deleting all 18 SDSS-RM rows returns the strict 50-row values exactly. Deleting each other original reference group leaves old R_Fe Delta_0.3 values from 3.237 to 6.602; the full table is work/deletion_analysis.json.

## 500-replicate paired bootstrap and stability

The expanded replay stores every whole-pair index, optimizer status, fixed-Omega subfit status and boundary flag in submission/data/replay_expanded_output.json. Seed 3819 is fixed. Each 68-row replicate reuses the 50 primary-layer draws and adds 18 independent draws from the Grier RM layer. All 500 replicates in both samples converged; all fixed Omega_m=0.3 and 2/3 subfits succeeded; every profile penalty was nonnegative within 1e-7.

| quantity | strict 50 p05 | strict 50 median | strict 50 p95 | cross-season 68 p05 | cross-season 68 median | cross-season 68 p95 |
|---|---:|---:|---:|---:|---:|---:|
| net replacement Delta_0.3 change | -0.696 | -0.106 | +0.405 | -2.053 | -0.653 | +0.819 |
| old-observed R_Fe effect | -1.239 | -0.691 | -0.096 | -0.144 | +1.428 | +2.840 |

The old-observed R_Fe effect is negative in 95.6% of strict-50 draws and positive in 93.6% of 68-row draws. Within the shared-index paired draws, the 68-minus-50 R_Fe-effect interval is [+0.360,+2.143,+3.446] for (p05, median, p95), and the difference is positive in 98.2% of replicates. The corresponding net replacement difference is [-1.659,-0.517,+0.688], so the delay/flux/redshift replacement direction itself remains uncertain. No R_Fe value is assigned to the later 2512 rows: that table has no R_Fe measurement, and new_rfe_control is explicitly unavailable.

## Cross-season subset sensitivity certificate

The 18 Grier-coordinate additions are treated as a fixed labeled layer. Starting from the strict 50-row sample, exhaustive refits of all 18 single additions find two positive flips of the old-observed R_Fe effect. RM551 gives +0.486890 and RM392 gives +0.337409, compared with −0.711786 at 50 rows, so one addition is sufficient and the minimum addition count is exactly one.

For the converse, exhaustive refits of every removal of 1, 2 and 3 additions give minima +1.036294 over 18 one-removals, +0.476226 over 153 two-removals and +0.063499 over 816 three-removals. Removing RM265, RM392, RM551 and RM694 gives −0.327303, so four is the minimum removal count after the exhaustive lower-order audit. These are conditional fixed-sample statements and do not make the cross-season layer a same-season sample.

An independent 96-point Gauss--Legendre refit reproduces the RM551 addition at +0.486889999434879 and the four-removal witness at −0.327302605564477. Fixed-Omega_m=0.3 line-search warnings are retained in the independent output, while the objective values agree with the primary replay. The independent output reports three such warnings, and their objective values are retained for comparison without being described as fully converged. The historical transformed-Powell attempt is retained separately in `submission/data/crossseason_powell_failure_history.json`; its fixed-Omega_m=0.3 fit fell to gamma approximately 1e-6 and NLL approximately 47.69775 because of a local optimization failure.


## Independent checks and limitations

A separate 96-point Gauss--Legendre quadrature agrees with the stored distances at maximum relative error 3.9e-16. Direct likelihood and six-order identity checks are recorded in check_output.txt. The main SLSQP fits use an analytic gradient after profiling beta. submission/code/replay_independent.py independently uses transformed Powell coordinates (logit Omega_m, log gamma, log sigma, atanh(k/10)) and rechecks the 50/68 main fits plus the extreme eligible bootstrap draws. Main-point parameter and Delta differences are below 4e-5; anomaly records are in submission/data/independent_validation.json.

The identifiable result is a strict-sample decomposition and a cross-season sensitivity bound. It does not establish a full causal decomposition of all 118 versus all 113 objects, a same-season interpretation of the 50 rows, or a new H(z)+BAO covariance likelihood. The profile edge is not treated as significant acceleration or deceleration. The opened primary papers and checked comparator literature use flat or uniform priors; no Jeffreys-prior version or published 50-to-68 R_Fe profile reversal was found. Related published results support a negative R_Fe--lag-offset relation and qualitative high/low-R_Fe cosmology differences, but do not state this sample/season reversal.

The numerical replay reads only the tracked relative CSV/JSON files under submission/data. Optional source reconstruction is provided by submission/code/prepare_sources.py; it accepts local pinned bytes or downloads the manifest URLs, verifies hashes, safely extracts the two TeX tables and runs pdftotext on the Grier PDF. Full source archives and PDFs remain local and are excluded from the release commit.
