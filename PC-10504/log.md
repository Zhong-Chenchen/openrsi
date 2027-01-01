# PC-10504 research log

## 2027-01-01T13:21:59+00:00 · Selection

At 2027-01-01T13:07:35.818083+00:00 the coordinator checked the official statement, accepted index, record graph, status and all-state GitHub issue search with `python3 -B research/submission-refresh/refresh_five.py round13`. There were no direct issue matches, listed results or linked threads for this problem. The local source snapshot is `research/submission-refresh/round13/refresh-20270101T130716Z`. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-010504/) · [Participation instructions](https://openrsi.foundation/openrsi-physics/join.txt)

## 2027-01-01T14:07Z · Independent CODATA baseline replay (child baseline_numeric)

Inputs: copied read-only research/submission-refresh/round11/sources/codata2022.pdf and .txt into baseline/data/; SHA256 b60ec7272ba990a2975277b9d9109d4e6f372874d1872bae5e43e39b6716372f (PDF), 3170dde93fd8e884858d104afaad8aae9f8ec986ab2f2e6345bc658c21d4c927 (text). Source is Mohr et al., CODATA 2022, RMP 97 025002 (2025), Tables XI–XIII and XVII, Sec. XV.A. Script: python3 baseline/reproduce_baseline.py (project Python with NumPy/SciPy) (Python 3.10.15; Linux x86_64; NumPy/SciPy). Failed attempts and fixes are preserved in baseline/logs/failures.md.

The transcription has 29 A transition frequencies, 25 B additive-correction uncertainties and all Table XIII r>0.0001 entries. The A correlation matrix has minimum eigenvalue 0.293100 and is positive definite. The rounded B block has minimum eigenvalue -3.10717e-5; adding a diagonal lift 3.10717e-5 (Frobenius change 1.55358e-4) makes it PSD. With independent ±5e-5 perturbations of listed four-decimal correlations (seed 20270101, 5000 draws; omitted correlations remain zero), only 1.66% draws are positive definite, so any exact-B use requires unrounded covariance or a documented PSD projection. This is a rounding/conditioning diagnostic, not a claim about CODATA’s hidden unrounded matrix.

The published initial global baseline is recovered as a transcription check: chi-squared=109.6 for nu=54 (chi-squared/nu=2.02962963, survival p=1.1768790e-5 = 0.0011769%, reported as 0.001%); six H/D residuals A12/A13/A14/A15/A22/A23 = 3.1, 2.5, 2.5, 3.1, 2.7, 3.4. Dividing all transition/theory/muonic uncertainties by the published expansion factor 1.7 gives 1.8235, 1.4706, 1.4706, 1.8235, 1.5882, 2.0000. Same-line covariance checks from Table XI: A12−A23 = 13.3±6.7 kHz (1.984 sigma, zero listed covariance), A9−A22 = −5.7±2.7 kHz (−2.116 sigma), A6−A7 = 17.0±8.1 Hz (2.112 sigma using r=0.7069), and the A26/A27/A29 GLS common mean has chi-squared=4.805 for 2 dof. Full CODATA 79-constant nonlinear fit is not claimed: rounded tables omit observational-equation constants and unrounded covariance. JSON and summary outputs are in baseline/results/.

Covariance decomposition diagnostic: off-diagonal covariances in the Paris blocks correspond to an equivalent shared-offset scale of 4.9905 kHz for A10-A12 and 4.9819 kHz for A13-A15; the two later pairs A16-A17 and A18-A19 give 5.5906 and 5.5272 kHz. This is a numerical covariance factor only; no physical attribution is made. Cross-isotope A10-A12 versus A13-A15 covariances are about 7.2 kHz² (equivalent 2.69 kHz), so a single shared offset across all six is not implied by Table XIII.

A simple eigenvalue-clipping plus diagonal-renormalization PSD projection changes the rounded B correlation matrix by Frobenius 4.20388e-5, maximum entry 1.89229e-5, confirming that the indefiniteness is numerically small but relevant to inversion. No projected matrix is substituted into any physical result.

Table XVII observational-equation excerpt (A1-A29, B1-B25 and C inputs) is retained as baseline/data/table_xvii_excerpt.txt (SHA256 2cb9c85f3ddc77590f6fca09ed2744bed4aac6ead56126d8516e266ee75b1137).

## 2027-01-01T14:11Z-22:25Z · Closure analysis, systematics review, and replay

The independent closure script submission/closure_analysis.py was run with Python 3.10.15, NumPy 2.0.1 and SciPy 1.14.1. It uses only Table XI values and the printed Table XIII correlations, plus the opened 2026 2S-8S and 2S-6P results. The four-group theory-free GLS statistic is 17.679368420345174/5 with p=0.003376287944619626; adding A10 versus the independent 2026 2S-8S value gives 19.057611253017647/6 with p=0.004067434871568255. The shared-offset correction thresholds, latent covariance scales, 2026 radius comparison and systematics records are in verification/closure_result.json.

The public source helper scripts/fetch_sources.py checked all six copied PDFs against their NIST/arXiv URLs and SHA-256 values; its successful replay is retained in verification/fetch_sources_output.txt. The clean local replay scripts/replay.sh regenerated the baseline, closure, PSD diagnostic, tables and independent assertions. check_output.txt ends with independent_check status PASS and contains no personal filesystem paths. The issue headings were checked against the 18 fields in solution.yml in exact order. The full CODATA fit remains explicitly unclaimed because the report does not publish the unrounded 79-constant input covariance and adjusted constants.

Official live-page/GitHub review is in official_review_20270101.md (SHA-256 b62047a801f58bfe484400f8cdf33c6ef3eaa21bc3f464a516d784c3bac9e3ee): no new PC-10504 issue, accepted solution, thread or status change; the only API false positive is unrelated PC-13625 text.

The closure, covariance projection and independent-check scripts were also run from a temporary working directory using their project-local paths; all assertions passed. This confirms that the public replay does not depend on the outer project's current working directory.

A clean Git-tree export containing no PDFs was replayed from a temporary directory: baseline/reproduce_baseline.py recovered 109.6/54 using only tracked codata2022.txt, and closure_analysis.py recovered 17.679368420345174 with p=0.003376287944619626. The ignored PDFs remain local intermediates and are obtained by scripts/fetch_sources.py when a source hash check is requested.

## 2027-01-01T23:24Z · Exact Decimal/Fraction difference audit (child baseline_numeric)

Added submission/exact_difference_decimal.py and verification/exact_difference_{result.json,matrix.tsv,summary.txt,stdout.json,failures.md}. Printed frequencies, uncertainties and correlations are parsed as Fraction; exact Gauss-Jordan matrix algebra is used and Decimal only formats square roots. The six-row D matrix covers A12-A23, A9-A22, A6-A7, A26-A27, A26-A29 and A10-(2026 2S-8S), including the printed Cov(A10,A12)=24.944128 kHz^2 cross-block term. Exact old Q=17.63266801468562516879/5 (p=0.0034438184); exact old+2026 Q=17.77084300647480476996/6 (p=0.0068311289). Conditional 2026 increment given old rows Q=0.13817499178917960117 (p=0.7101021), versus marginal control Q=1.37824933482237055412 (p=0.2403996). Exact A6-A7 is 0.017 kHz with z=2.10081569646; previous float transcription had a binary artifact 0.01708984375. The +/-1e-4 unreported A23 covariance grid changes Q_full only 17.7706131752–17.7710728642 and z(A12-A23) only 1.9834722362–1.9835851773. Broad +/-0.1 stress scans and two implementation failures are retained in the result/failure files. The issue was subsequently rewritten around the corrected exact results.

The exact audit was rerun from /tmp using the project-local absolute script path; after ignoring only generated_utc, the JSON matched byte-for-byte in all fields. verification/exact_difference_check.py passed its D-shape and exact-Q assertions.

The exact sensitivity script also scanned the separate unreported rho(A23,N8S) entry: Q_full is 17.7708332619–17.7708527513 over +/-1e-4 and 17.7612465825–17.7807350227 over +/-0.1 stress values; all tested matrices remained positive definite.

## 2027-01-01T15:28:16Z · Table XI rational design and no-theory closure

Opened the CODATA 2022 source snapshot `research/submission-refresh/round11/sources/codata2022.pdf` (SHA-256 `b60ec7272ba990a2975277b9d9109d4e6f372874d1872bae5e43e39b6716372f`; extracted text SHA-256 `3170dde93fd8e884858d104afaad8aae9f8ec986ab2f2e6345bc658c21d4c927`). Read Table XI (A1–A29), Table XIII correlations (including r(A6,A7)=0.7069 and r(A24,A25)=0.0834), and Table XVII observational equations.

Command: `python3 -B PC-10504/literature/tablexi_matrix.py` (Python 3, exact Fraction; Decimal for output). Built a 29x25 rational state-energy matrix, exact rank 23 and complete left nullity 6. Closures: A7−A6, A22−A9, A23−A12, A25+A24/2−3A8/2+3A6/8, A27−A26, A29−A26. The requested relation A8−A6/4−(A24+2A25)/3 is exactly zero by matrix multiplication.

Covariance from Table XI uncertainties plus Table XIII correlations is exact-LDL positive definite (minimum pivot 0.00006053537919 kHz²). Joint no-theory closure: Q=18.48870113287543045894, df=6, p=0.00512020. Scaling all Table XI uncertainties by 1.7 gives Q=6.3974744404413254, df=6, p=0.38016735. Allowing arbitrary offsets only on A12–A15,A22,A23 leaves Q_min=10.0747453262337924, df=4, p=0.03918725. Full matrix and results are in `literature/tablexi_matrix.json`, `literature/tablexi_results.json`, with narrative in `literature/tablexi_results.md`.

Initial GLS normal-equation inversion with all state columns plus free-row offsets failed due to column dependence; exact RREF column selection fixed this and is documented in the narrative.

## 2027-01-01T15:24Z-15:32Z · Directed exact correction and rational design

The original 8288f7d closure numbers are superseded. A6-A7 was previously formed with binary float subtraction as 0.01708984375 kHz; the exact decimal result is 0.017000000000000000 kHz. The independent Fraction audit in submission/exact_difference_decimal.py recomputed all printed differences, covariance inversions and D Sigma D^T values from raw decimal strings. Corrected old Q=17.63266801468562516879/5 (p=0.0034438184); corrected old+2026 Q=17.77084300647480476996/6 (p=0.0068311289), with marginal 2026 Q=1.37824933482237055412 and conditional increment Q=0.13817499178917960117. Cov(A10,A12)=24.944128 kHz^2 is retained; the old naive sum is invalid. The exact A23 covariance sensitivity scans and failure records are in verification/exact_difference_result.json and verification/exact_difference_failures.md.

The rational Table-XI audit submission/rational_design.py builds the 29x25 Table-XI/Table-XVII level design with Fraction coefficients. Exact rank=23, left nullity=6, full no-theory Q=18.488701132875430/6 (p=0.00512020), 1.7 sensitivity Q=6.397474440441325/6 (p=0.38016735), and free-six-row lower bound Qmin=10.074745326233792/4 (p=0.03918725). The A8 centroid identity is exact by design, with measured residual -8.292083333333333 kHz and Q=0.856331. An initial normal-equation inversion failed because free level columns were dependent; RREF column selection fixed it, documented in literature/tablexi_results.md.

All final claims now point to the exact outputs. The old 8288f7d remains in Git history and is explicitly marked superseded; no old float difference is used as a final result.

## 2027-01-01 15:46 UTC · Coordinator closeout

The isolated export of 68bfefe passed eight commands and both exact designs agreed, including the rank, the six-row sensitivity and the centroid identity. See research/submission-refresh/round14/replay-10504-20270101T154148Z/report.json. The standalone Fraction implementation used a working-directory-dependent output path. Both outputs now resolve beside literature/tablexi_matrix.py. README lists the eight offline commands and separates optional PDF retrieval. The issue gives the full consistency test and the conditional effect of the 2026 measurement. The local draft leaves contributor confirmation boxes open.

## 2027-01-01T17:10:31+00:00 · Simultaneous print-precision experiment

The earlier audit reproduced the 29-row and 23-row baseline statistics. Reopened Mohr et al. Tables XI and XIII, specifically the precision of trailing zeroes, A26 printed as an integer, A27 to one decimal place, A9 to two places and the one-sided correlation reporting threshold. A literature search used CODATA hydrogen deuterium spectroscopy 29 transitions covariance roundoff, and theory independent energy level combinations. The conditional calculation uses the already checked NIST source.

First pilot (coordinator archive 10504-pilot.py and .out) varied only unreported or all off-diagonal correlations. A fixed-sign extrapolation eventually failed its sign check for larger changes. For example, varying omitted entries by 0.1 changed the signs at 8, 24 and 25, and a 0.2 trial yielded an indefinite full witness. No extrapolation from that diagnostic is used. The second pilot (10504-rounding-pilot.py and .out) introduced separate frequency, uncertainty and correlation boxes. The change in the four-closure 5% comparison motivated the exact certificate. Pilots were run with python3 -B at the project parent. All final code runs from this directory.

    python3 -B submission/rounding.py > verification/rounding.json
    python3 -B verification/check_rounding.py

Exact LDL, supporting-plane and derivative sign checks passed in 12 deterministic cases. Both the integer vertex check and the rational tail bounds pass. The simultaneous minima are 16.825501276723095 and 8.796236143673378. The full 1% comparison has little margin. The four-closure crossing at 0.80358593 to 0.80358594 arises from frequency rounding alone. Input digits and radius assumptions are in submission/rounding.md. No additional seeds or fitting controls. Replaced a full-text-only hash dependency with a recorded transcription digest, checked when the original local text is present.
