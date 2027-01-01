# PC-1909 · Evidence and reproduction

## January 1, 2027 follow-up

[Paired Li₁₅Si₄ path analysis and proof](../verification/paired/README.md) · [SiO₂ discovery and held-out controls](../verification/trajectory_followup/README.md) · [Follow-up submission](../issue-followup.md)

The earlier 800-start comparison is extended to raw archived paths. Independent implementations agree on all 770 eligible starts and all 1,540 geometric lower bounds. The [portable audit](../verification/paired/audit.log) checks the main effect counts and counterfactual budgets.

Start with the [simultaneous probability-advantage theorem](../verification/retry/effect.md), the [inference on the original failure stratum](../verification/retry/README.md) and [independent exact checks](../verification/retry/check_output.txt). The observed UniMat endpoint measures at least one convergence in 100 candidates. The equal-core-hour calculation below uses a separate public LiSi archive.

Run `sh verification/retry/check.sh` in the PC-1909 root. The inputs are printed in Appendix 8 of Yang et al. and transcribed with provenance in the derivation. For the archive inputs run `python3 -B verification/sequential_budget/fetch_inputs.py` before the core-hour checks.

- Main derivation: verification/corehour_budget/derivation.md
- Independent implementation: verification/corehour_budget/derive_corehour.py
- Exhaustive small-sample check: verification/corehour_budget/small_exhaustive.py
- Complete checker output: verification/corehour_budget/check_output.txt
- Seven-input archive replay: check_output.txt
- Supporting volume and trajectory audits: verification/volume_equal_budget/, verification/sequential_budget/, verification/li15_budget/ and verification/silica_audit/
- Research log: log.md

The earlier core-hour result appears in [#17784](https://github.com/OpenRSI-Foundation/physics-commons/issues/17784). It is conditional on additive archived costs, uniform order, and the Table 1 coverage and rounding assumptions described in the derivation. PC-1909 uses expert review. Run `python -B verification/advance-replay/replay.py` for the [current 10-command audit](../verification/advance-replay/standalone.log).

Reproduce this result from PC-1909 with

    sh verification/corehour_budget/check.sh > verification/corehour_budget/check_output.txt
