# LP audit review

The original preparation's field converged described a terminal feasibility
check and did not establish a small maximum-increment LP or physical jamming.
The corrected code calls the numerical status bounded_lp_tolerance_pass and
records the ascent stop reason, retry events, gap and terminal increment.
The former wording is preserved in data/revision_history/notes_lp_review_before_analytic_revision.md.

The 12,000 same-seed preparation endpoints are in
 data/multibody_M9_K3000_strict_v2/terminal_records.npz with full-precision
coordinates. The independent code src/independent_lp_recheck.py rebuilds the
nine-image tangent inequality matrix without importing the preparation's LP
assembly. Both use SciPy/HiGHS, so this is independent assembly, not an
independent optimization library. The box trust radius is 0.35; solver primal
and dual tolerances are 1e-9 and the increment-pass tolerance is 5e-8.

| sample | protocol | raw solved and increment-pass | raw infeasible | clipped solved and increment-pass | preparation retries |
|---:|---|---:|---:|---:|---:|
| 0 | coupled | 3000 | 0 | 3000 | 0 |
| 0 | no_pair | 2997 | 3 | 3000 | 28 |
| 1 | coupled | 3000 | 0 | 3000 | 0 |
| 1 | no_pair | 2992 | 8 | 3000 | 2 |

The independent audit found 8,357 endpoints with at least one negative raw
gap. In the clipped experiment negative right-hand-side gaps are replaced by
zero within the preparation's declared 5e-8 gap allowance; the physical
coordinates and radii are not repaired. Thus clipped LP success is not exact
geometric feasibility. The largest successful increment is 6.873e-14, and the
largest independently evaluated primal residual is 4.039e-13. The 11 raw LP
failures and all retry events are retained. Replaying the 30 retried starts
reproduced the saved full-precision terminal positions and radii bit-for-bit;
the histories are in data/independent_lp_recheck_v1/retry_details.json.

Per-sample and per-protocol all, raw-pass, paired-pass, paired-no-retries and
near-contact full-rank results are in
 data/independent_lp_recheck_v1/key_frequency_sensitivity.csv. Approximate
contact nullity can reveal candidate zero modes and rattlers, but does not
prove nonlinear motion. Rounded terminal keys can split continuous endpoint
families; singleton keys and their empirical frequency variances therefore do
not establish basin-volume broadening or suppression. See
results/terminal_lp_audit.md for the detailed table and limitations.
