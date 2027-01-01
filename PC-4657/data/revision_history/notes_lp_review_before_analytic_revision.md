# LP audit review (2027-01-01)

The original LP result marked converged from terminal feasibility only. The revised src/lp_calippso.py performs an independent terminal_increment_lp at the unchanged full precision terminal position. It records the strict maximum radius increment, solver status/message, terminal gap, stop reason, retry and backtrack counts. A result is strict-converged only when the exact terminal gap is within gap_tol=5e-8, the independent LP succeeds, and its maximum increment is at most terminal_tol=5e-8. The rounded state hash is never used in this audit.

run_multibody.py now writes these fields to runs.csv, state-level summaries, progress.jsonl, and terminal_records.npz. The NPZ contains unrounded positions padded only for mixed particle counts, the obstacle arrays indexed by disorder sample, radius, mode, start, active rank diagnostics, strict LP fields, and stop reasons. Existing M9 K3000 and M16/M25 outputs are preserved; new strict reruns must use a new output directory.

audit_terminal_lp.py independently resolves every terminal LP from the NPZ and reports solver success, increment tolerance, stop reasons, grouped radius-band singleton sensitivity, full-start versus deduplicated position groups, and same-sample coupled/no-pair radius pairs. The smoke replay (data/lp_audit_smoke2) rechecked 40 records: all independent LPs succeeded, all increments were below 5e-8, and all stored stop reasons were increment_below_tolerance.

No multi-particle physical conclusion should use an old row merely because its min_gap was small. Rows with a failed strict recheck, increment above tolerance or gap outside tolerance are retained and excluded in the strict sensitivity tables. Active-contact nullity remains a diagnostic; a rank-complete contact set and a strict LP increment are separate conditions, and singleton state groups remain a finite-start limitation.


## Strict replay result

The original 12,000 starts were rerun without changing M, seeds, starts or disorder samples into data/multibody_M9_K3000_strict_v2. Every row passed the independent maximum-increment LP after applying the declared gap tolerance 5e-8: all 12,000 terminal increments were below 6.88e-14, all stop reasons were increment_below_tolerance, and all 6,000 coupled/no-pair pairs passed. The no-pair preparation still recorded 28 retries in sample 0 and 2 retries in sample 1; these are retained as backtrack counts rather than hidden failures. 8,357 terminal checks had a raw negative gap within the declared tolerance and therefore used the explicit gap-clipping rule; no gap exceeded tolerance.

The independent audit found singleton fractions about 0.849, 0.846 and 0.851 in the epsilon 0.04, 0.08 and 0.12 bands. All strict and all-start deduplicated variance columns are reported in terminal_lp_audit.json. The paired radius difference (coupled minus no-pair) had mean -0.13811 and standard deviation 0.18656. These values remain finite-start diagnostics; strict LP certification and active-contact rank do not remove the singleton-state limitation.

The final strict_v2 replay uses explicit gap clipping only when the raw terminal minimum gap is negative but no smaller than -5e-8; 8,357/12,000 records were in this category. These records remain feasible under the declared tolerance, and the clipping flag is saved in runs.csv and terminal_records.npz. All 12,000 independent terminal LP rechecks pass with maximum dR 6.8723e-14; the older strict directory with 11 recheck failures is retained as a separate earlier audit.
