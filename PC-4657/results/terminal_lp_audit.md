# Independently assembled terminal LP audit

All 12,000 full-precision endpoints were checked by rebuilding the nine-image matrix independently, but using the same SciPy/HiGHS solver family. The displacement trust bound is 0.35 and HiGHS primal/dual tolerance is 1e-9. A negative constraint gap was set to zero only in the clipped column; the raw LP keeps it unchanged. A pass means a solver-reported optimum increment <=5e-8; it is not a physical-jamming certificate.

| sample | protocol | starts | raw LP solved | raw infeasible | clipped pass | negative gaps | retries | min raw gap | nullity 0 / 1 / 2 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | coupled | 3000 | 3000 | 0 | 3000 | 1883 | 0 | -1.597e-13 | 2144 / 258 / 598 |
| 0 | no_pair | 3000 | 2997 | 3 | 3000 | 1870 | 28 | -3.731e-08 | 2009 / 236 / 755 |
| 1 | coupled | 3000 | 3000 | 0 | 3000 | 2323 | 0 | -1.388e-13 | 2183 / 291 / 526 |
| 1 | no_pair | 3000 | 2992 | 8 | 3000 | 2281 | 2 | -2.993e-08 | 1868 / 76 / 1056 |

The maximum successful increment is 6.873e-14 in both LP formulations; the largest primal residual is 4.039e-13 against that formulation’s own right-hand side. At epsilon=0.08, the following table reports four-decimal terminal-key log-frequency variances, never exact basin-volume variances. Paired raw-pass removes an entire matched start when either raw LP fails; full-rank selection changes the population and is not a bias correction.

| sample | protocol | selection | starts | keys | singleton keys | key-uniform log-frequency variance | frequency-weighted log-frequency variance |
|---:|---|---|---:|---:|---:|---:|---:|
| 0 | coupled | all | 548 | 199 | 163 | 0.738063 | 1.855496 |
| 0 | coupled | paired_raw_lp_pass | 548 | 199 | 163 | 0.738063 | 1.855496 |
| 0 | coupled | paired_no_retries | 545 | 199 | 163 | 0.734295 | 1.844155 |
| 0 | coupled | observed_full_rank | 349 | 24 | 1 | 0.671362 | 0.252297 |
| 0 | no_pair | all | 453 | 336 | 305 | 0.188190 | 0.848984 |
| 0 | no_pair | paired_raw_lp_pass | 453 | 336 | 305 | 0.188190 | 0.848984 |
| 0 | no_pair | paired_no_retries | 453 | 336 | 305 | 0.188190 | 0.848984 |
| 0 | no_pair | observed_full_rank | 115 | 20 | 2 | 0.616581 | 0.394434 |
| 1 | coupled | all | 412 | 187 | 158 | 0.521051 | 2.075581 |
| 1 | coupled | paired_raw_lp_pass | 407 | 187 | 158 | 0.514073 | 2.030605 |
| 1 | coupled | paired_no_retries | 412 | 187 | 158 | 0.521051 | 2.075581 |
| 1 | coupled | observed_full_rank | 237 | 25 | 4 | 1.169853 | 0.709625 |
| 1 | no_pair | all | 257 | 163 | 147 | 0.280232 | 1.604043 |
| 1 | no_pair | paired_raw_lp_pass | 257 | 163 | 147 | 0.280232 | 1.604043 |
| 1 | no_pair | paired_no_retries | 257 | 163 | 147 | 0.280232 | 1.604043 |
| 1 | no_pair | observed_full_rank | 87 | 9 | 1 | 1.027127 | 0.435477 |

Near-contact nullity uses a 2e-5 gap threshold and 1e-6 singular-value threshold. Continuous endpoint families and rattlers can be split into many rounded position keys; singleton rates and changes under rank filtering therefore do not establish basin-volume broadening or suppression. The field unseen_upper_3_over_K in historical outputs concerns a single prespecified unseen category only and is not a bound on the total unseen mass.
