# PC-10504 · Sharp precision limits on hydrogen and deuterium closure tests

[Proof and exact corner construction](submission/rounding.md) · [Rational witnesses](verification/rounding.json) · [Independent check](verification/check_rounding.py)

Across the stated simultaneous last-digit allowances the six energy-level closures still give Q ≥ 16.82550128 (rounded, nominal p ≤ 0.009947). After freeing the six flagged rows the other four closures admit Q = 8.79623614 (rounded, nominal p = 0.06639937). Frequency rounding alone can reverse the latter 5% comparison. This test uses the printed 2022 optical table with the explicit correlation caps in the proof.

The first local attempt at commit 8288f7d is retained as a superseded failure record. Its binary-float differences, including 0.01708984375 kHz for A6-A7, must not be used. The corrected audit parses all printed frequencies, uncertainties and correlations as decimal strings into exact Fraction arithmetic; Decimal is used only for display and chi-square tail probabilities.

The CODATA transcription baseline remains chi-squared=109.6 for 54 degrees of freedom (p=1.176879e-5). The corrected exact repeated-transition contrasts are A6-A7=0.017 kHz, A12-A23=13.3 kHz, A9-A22=-5.71 kHz, A26-A27=17 kHz, and A26-A29=32.2 kHz. Their full printed-covariance joint difference statistic is Q=17.632668014685625/5 (p=0.0034438184).

The 2026 Colorado 2S-8S result must be appended with the shared covariance Cov(A10,A12)=24.944128 kHz^2. The full six-row difference matrix gives Q=17.770843006474805/6 (p=0.0068311289). The marginal 2026 control alone is Q=1.378249334822371 (p=0.2403996), while the conditional increment after the old five contrasts is only Q=0.138174991789180 (p=0.7101021). The +/-1e-4 sensitivity grid for the unreported A23-A12 and A23-A10 correlations changes Qfull only from 17.7706131752 to 17.7710728642; broader +/-0.1 stress scans are recorded separately and are not inferred covariances. The 1.7 sensitivity scales only the old CODATA covariance; it is not a refit.

The Table-XI rational design matrix has 29 rows, 25 latent H/D levels, rank 23 and a six-dimensional left nullspace. Its exact closures are A7-A6, A22-A9, A23-A12, A25+A24/2-3A8/2+3A6/8, A27-A26 and A29-A26. Thus the requested relation A8-A6/4-(A24+2A25)/3 is structurally exact; the measured residual is -8.292083333333333 kHz with Q=0.856331 (p=0.354767). The complete six-dimensional no-theory closure is Q=18.488701132875430/6 (p=0.00512020); multiplying all Table-XI uncertainties by 1.7 gives Q=6.397474440441325/6 (p=0.38016735). If the six CODATA high-residual rows A12-A15,A22,A23 are allowed arbitrary corrections, the other 23 rows still have a minimum Q=10.074745326233792/4 (p=0.03918725).

Run the corrected local replay from this directory with Python 3, NumPy/SciPy and SymPy:

    python3 baseline/reproduce_baseline.py
    python3 submission/exact_difference_decimal.py
    python3 submission/closure_analysis.py
    python3 submission/rational_design.py
    python3 verification/exact_difference_check.py
    python3 submission/independent_check.py
    python3 literature/tablexi_matrix.py
    python3 verification/covariance_projection.py
    python3 -B submission/rounding.py > verification/rounding.json
    python3 -B verification/check_rounding.py

The last two commands reproduce and independently verify the sharp bounds. All ten commands use bundled transcriptions. Optional PDF retrieval for checking the transcriptions uses `python3 scripts/fetch_sources.py`.

The exact difference outputs are in verification/exact_difference_result.json and verification/exact_difference_matrix.tsv. The design matrix and nullspace audit are in verification/rational_design_result.json, verification/rational_design_matrix.csv and literature/tablexi_results.md. The public package uses numerical transcriptions and source digests. The helper scripts/fetch_sources.py downloads and validates them from public NIST/arXiv URLs.

The full 79-constant CODATA adjustment is still not claimed: the unrounded observational covariance and adjusted constants are not public, and the Table-XI closure is a theory-free kinematic audit. No physical systematic is attributed by these statistics.

## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
