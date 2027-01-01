# PC-7588 research log

> **Audit status.** Entries below are chronological; references to an earlier “authoritative” run are superseded by the 2027-01-01 12:17 UTC correction. The final analysis preserves Hubble-flow zHD and compares exactly the same matched hosts. Early per-row velocity and truncated-magnitude trials were exploratory, not a hierarchical selection model. Commands show a portable python executable; the actual environment was Python 3.10.15 in the user-specified Conda environment, with its personal path redacted.

## 2027-01-01T08:32:43+00:00 · Selection

At 2027-01-01T08:27:56.186617+00:00 the coordinator checked the official statement, accepted index, record graph, status and all-state GitHub issue search with `python3 -B research/submission-refresh/refresh_five.py round11`. There were no direct issue matches, listed results or linked threads for this problem. The local source snapshot is `research/submission-refresh/round11/refresh-20270101T082750Z`. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-007588/) · [Participation instructions](https://openrsi.foundation/openrsi-physics/join.txt)

## 2027-01-01 08:35–08:43 UTC · Input preflight

The coordinator retrieved the release README, table and both covariance matrices at PantheonPlusSH0ES/DataRelease commit 82af1443540fa9e046c317545c9b93cbbad573f8. The download records retain connection timeouts and successful fetches. The local audit is in `research/submission-refresh/round11/sources/pantheon-audit.json`. From the project parent, ran `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B research/submission-refresh/round11_verify_data.py`. Counts are 1,701 light curves for 1,543 distinct CID values, 77 calibrator rows for 43 CID values, 277 SH0ES Hubble-flow rows for 238 CID values. The number of galaxies requires separate matching.

The first absolute symmetry check requiring skew below 1e-8 failed for both 1,701-square matrices. Direct inspection of both triangles gave a maximum absolute difference 3e-8 in each file. For the total covariance the [84,97] pair in zero-based indexing is 0.00048592 versus 0.00048595. For the statistical covariance the [38,95] pair is 0.00030471 versus 0.00030474. Rechecked the eigenvalues of the symmetric average and both triangle reflections separately. All were positive. The symmetric means have minimum eigenvalues 0.00080278 and 0.00071136 respectively, greater than the Frobenius change bound 2.323e-7 for either triangle reflection. The original files retain their recorded hashes. Report the numerical symmetrization convention when using these covariance matrices.

## 2027-01-01T11:23:56–11:24:49 UTC · Independent catalogue replay

Ran python3 -B PC-7588/scripts/audit_pantheon.py --source-dir research/submission-refresh/round11/sources --output PC-7588/audit/pantheon_audit.json with Python 3.10.12 and no random seed. The first run failed after all checks because the script omitted import json; the failure and fix are retained in the working-tree history, and the corrected run exited 0. The machine-independent JSON and narrative report are PC-7588/audit/pantheon_audit.json and PC-7588/audit/pantheon_audit.md.

The replay confirms 1,701 rows, 1,543 unique CIDs, 127 multi-survey duplicate groups (158 extra rows), 77 calibrator rows / 43 CIDs / 37 CEPH_DIST values, and 277 Hubble-flow rows / 238 CIDs. No host coordinate is usable (HOST_RA/HOST_DEC are only -999 or -9). All repeated-CID redshift, velocity and calibrator fields are invariant, while five CIDs have mixed Hubble-flow flags across surveys. Covariance parsing confirms both 1,701² matrices, finite entries, the recorded hashes, 3e-8 maximum triangle mismatch, and strong same-CID off-diagonal covariance (STATONLY median 0.00727823, 182/191 pairs >1e-3; STAT+SYS median 0.00853093, 184/191 >1e-3). These checks establish that row-level survey light curves must remain in the supplied full covariance and that host-level matching needs an external versioned map.

Opened and line-audited sources/2509.09665.txt (37 parent hosts, two most distant removed to 35, selection discussion and Table D1) and sources/2610.31181.txt (zHD/zhel luminosity-distance convention, full Cstat+syst covariance, Manticore correction and three-host leave-out N4424/N4536/M101). The source URL, commit, hashes, request timestamps and timeout retries remain in research/submission-refresh/round11/sources/requests.jsonl and pantheon-head.json.

From inside PC-7588 itself, ran the same script against ../research/submission-refresh/round11/sources and wrote audit/pantheon_audit_replay.json. The replay exited 0 and matched the table, covariance and method-note sections of pantheon_audit.json byte-for-byte after excluding timestamps and the source-dir argument. This is the clean-package path check; no external issue file or machine-specific path is required by the script.

After the replay, replaced the initial hard-coded exact-line count with a direct Counter over the catalogue data lines, reran both paths, and again obtained exit 0 with exact_duplicate_lines=0. The JSON now records this check as a computed quantity.

Added a coordinate-level remeasurement diagnostic keyed by exact SN RA/DEC. It found ten distinct-CID pairs with peak dates within roughly one day, including calibrator rows 2005df/2005df_ANU (same IDSURVEY 50, CEPH_DIST 31.4903) and nine cross-survey naming pairs. The corresponding STATONLY covariance is nonzero only for the 2005df pair (0.01198507); all ten have nonzero STAT+SYS covariance. This is retained as an audit flag rather than an automatic merge rule because the public table does not supply a canonical host/SN key.

Ran python3 -m py_compile scripts/audit_pantheon.py and JSON assertions for row count, unique CID count, ten coordinate pairs, zero exact duplicate lines, and finite 1701-square covariance matrices; all passed.

## 2027-01-01 11:18–11:31 UTC · Independent intercept replay

The clean replay implementation is scripts/intercept_replay.py; it has no
project imports and uses only Python 3.10.15 and NumPy 2.0.1. The exact
PantheonPlusSH0ES release is downloaded by scripts/fetch_pantheon_release.sh
from commit 82af1443540fa9e046c317545c9b93cbbad573f8; the expected SHA-256
hashes are recorded in the script and in results/intercept_replay.json.
The covariance is read in release row order and symmetrized as (C+C.T)/2
before GLS; no cosmological parameter is fit to the group difference. The
fixed late-time shape is flat LCDM with Om=0.3 and a 64-point Gauss–Legendre
integral for dL/(c/H0).

Command (single-threaded replay):

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B PC-7588/scripts/intercept_replay.py --data research/submission-refresh/round11/sources/Pantheon+SH0ES.dat --cov research/submission-refresh/round11/sources/Pantheon+SH0ES_STAT+SYS.cov --out PC-7588/results/intercept_replay.json

The selected sample has 354 rows (77 calibrator rows / 43 CIDs and 277
Hubble-flow rows / 238 CIDs). The full-covariance zHD baseline gives
Delta(cal-HF) = 0.205814 +/- 0.030957 mag (6.648 sigma); zCMB gives
0.165764 +/- 0.030957 mag. Taking one release row per CID gives
0.195937 +/- 0.032501 mag, while dropping all off-diagonal covariance gives
0.143717 +/- 0.019431 mag, showing why the published covariance and duplicate
light-curve correlations matter.

For a conditional external velocity check, the 35 host velocities in Table D1
of Stiskalek et al. (arXiv:2509.09665) were matched to Pantheon CIDs by the
published sky coordinates (the two Table-D1-excluded distant CIDs, 1999dq and
2007A, retain zCMB). Applying the central Manticore-Local velocities only to
calibrator hosts gives 0.106356 +/- 0.030957 mag (3.436 sigma). This is a
diagnostic because those posteriors already used a selection prior and are not
recombined with the selection calculation. A deterministic common calibrator
velocity shift of -150 km/s gives -0.0344 mag; the velocity stress grid
(sigmav=150,250,350 km/s and within-calibrator rho=0,0.25,0.5) spans
Delta=0.0753 to -0.1257 mag with sigmaDelta=0.0393–0.1100.

The exploratory leave-one-CID diagnostic ranks 2011by, 2012ht, and 1998aq
as the three largest changes; deleting all three gives
0.130449 +/- 0.032076 mag (4.066 sigma). An independent smooth magnitude-limit
pressure test (external H0=73, MB=-19.253, mlim=14, sigmasel=0.13) predicts a
forward selected-sample shift of only -0.00966 mag; it is therefore not a
stand-alone explanation of the 0.206-mag baseline. The full grid and signs
are retained in the JSON. The two-run deterministic replay and hashes are in
check_output_model.txt.

### Failure records

An initial exploratory np.loadtxt covariance read exceeded the short shell
window; the final script uses np.fromstring and completed successfully. No
input file was modified. The covariance's measured 3x10^-8 triangle asymmetry
and positive-definiteness audit remain in audit/pantheon_audit.json.

## 2027-01-01 11:38 UTC · Replay correction

The first intercept replay used (1+z_integration) in the luminosity-distance
prefactor. After checking Dong et al. Eq. (6), the script now uses the
published convention dL=(1+zHEL) times the integral to zHD (or to the corrected
Manticore redshift). The authoritative rerun is in check_output_model.txt and
results/intercept_replay.json: zHD full sample 0.206624813 +/- 0.030957482 mag;
zCMB 0.167106292 +/- 0.030957482; matched 35-host Manticore 0.111728102 +/-
0.031139364; the fixed N4424/N4536/M101 leave-out (CIDs 2012cg, 1981B,
2011fe) gives 0.042835799 +/- 0.031660610. Earlier values in the preceding
section are retained as an intermediate attempt; use these corrected values
for the final solution.

## 2027-01-01 11:42 UTC · Exact velocity-composition update

The Manticore and common-velocity pressure paths now use
z_corr=(1+zCMB)/(1+Vpec/c)-1 exactly (the convention in 2610.31181 Eq. 8),
while retaining the zHEL luminosity prefactor. The latest check_output_model.txt
is authoritative: matched-35 Manticore gives 0.111212746 +/- 0.031139364 mag;
the N4424/N4536/M101 leave-out gives 0.042172947 +/- 0.031660610 mag. The
zHD full-sample value remains 0.206624813 +/- 0.030957482 mag. The previous
linear-composition numbers are retained only as an intermediate failure/limit
record.

## 2027-01-01 UTC · Release URL path check

The clean-fetch script and replay constants were corrected to the exact pinned
raw subdirectory recorded in sources/requests.jsonl:
Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES*. The first sandbox curl
probe to raw.githubusercontent.com failed with DNS error 6 (network unavailable
in this environment); no source file was changed. Existing local hashes and the
offline replay remain the authoritative verification.

## 2027-01-01 11:50 UTC · Requested baseline refinements

The downloader and replay now use the pinned encoded DataRelease subdirectory:
Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES.dat and
Pantheon%2BSH0ES_STAT%2BSYS.cov at commit 82af1443540fa9e046c317545c9b93cbbad573f8.
The fixed flat-LCDM shape is Om=0.3153, with the zHEL prefactor retained. The
Table-D1 central value for 2018gv/N2525 is +25 km/s (the table's +81 is its
upper error), corrected in the explicit map and notes.

A host-level baseline was added. It excludes the two D1-excluded CIDs,
retains all 277 HF rows, and selects the first release row in file order for
one each of the 35 explicit D1 hosts; no intercept-tuned reweighting is used.
The resulting Manticore one-per-host baseline has 312 rows (35 calibrator,
277 HF), Delta(cal-HF)=0.120134172 +/- 0.033117209 mag (3.628 sigma).
The matched all-light-curve result under Om=0.3153 is 0.107655593 +/-
0.031139364 mag. The standalone JSON is results/one_per_host_baseline.json;
its map/provenance is notes/manticore_cid_map.tsv.

## 2027-01-01 11:56 UTC · Authoritative Om=0.3153 replay

After the baseline refinement, reran the current intercept script with the
pinned table/covariance and single BLAS/OMP threads. The authoritative output is
results/intercept_replay.json and the appended section of check_output_model.txt:
zHD full covariance Δ=0.205389234 +/- 0.030957482 mag (6.63456σ), matched-35
Manticore Δ=0.107655593 +/- 0.031139364 mag (3.45722σ), and fixed
N4424/N4536/M101 leave-out Δ=0.038442538 +/- 0.031660610 mag
(1.21421σ). Script SHA-256 is 1b1a9cda6c6bb1866d857c138eef186b767b582ff3e26db973389979533e87a3;
result SHA-256 is 5eaf5d9b5cf78eaec8c257a122c5df79720e26d5b629913869f4720f03aaec03.
The earlier Om=0.3 values are retained as an intermediate attempt only.

From inside PC-7588, reran the same Om=0.3153 command with ../research/... source paths and wrote results/intercept_replay_replay.json. It exited 0; all diagnostics matched the authoritative result exactly (replay SHA-256 8426f4e8053c0132b41f01ca6a5d937df0ef07b2cb6621e1b0ef0f1b4102a0fa).

## 2027-01-01 12:05–12:33 UTC · Independent review and corrected analysis

The user identified that the early Manticore branch initialized every row
with zCMB, silently changing the 277 Hubble-flow rows as well as the
calibrators. Fixed this in scripts/intercept_replay.py by adding a separate
zManticore_hf_zHD branch; the former branch remains named as a sensitivity.
Within the identical 73-calibrator/277-flow matched sample, the independent
published-redshift result is 0.210048598 ± 0.031139364 mag and the corrected
Manticore result is 0.122834795 ± 0.031139364 mag. The latter's independent
calibrator-only intercept is 23.9354426 versus Dong et al.'s 23.932 ± 0.030;
our 77-row release-zHD calibrator-only intercept is 24.0173945 versus the
published 24.017 ± 0.030. The exact paper selection and likelihood choices
are not recoverable from these summaries and are not asserted identical.

The user's coordinator supplied scripts/verify7588_deletions.py. Copied it
byte for byte; both source and copy SHA-256 are
bdcd9dc36ab383b96087a7e2dba1e0fe5bc2eb74cbb32034ab7777f1db449a50.
With one BLAS/OMP thread ran:

    python -B scripts/verify7588_deletions.py --data INPUT/Pantheon+SH0ES.dat --cov INPUT/Pantheon+SH0ES_STAT+SYS.cov --out results/deletion

The output CSV and summary hashes are respectively
fb1a33dca5725d2b6b03d50a644b31b8b995203f284db77e4b400f98840d3743 and
505130d8c511e38c89c0a1535ec1abcae3c235cbe44e05a72c3260f71073715d;
both equal the coordinator's independent output byte for byte. The code
enumerates 35, 595 and 6545 subsets and performs 17 direct Cholesky/QR checks,
maximum error 7.22e-14. The Manticore fixed-HF three-host result is
0.053692846 ± 0.031660610 mag. Forty-six triples lie below 2 conditional SE,
all containing N4536; all contrasts are positive. C15 has six such triples,
all containing N4424 and N4536. These are subset influence counts, not a
probability or calibrated physical significance.

Source auditing corrected the erroneous N5468/1999dq candidate: the release
has zCMB=0.01334 for 1999dq (cz≈3999 km/s) and zCMB=0.00998 for N5468's
1999cp/2002cr (cz≈2992 km/s), at different sky positions. Riess Table 1
identifies N0976 as 1999dq's host. The two early candidate/representative TSV
files and the literature note are preserved, explicitly marked retracted.
The D1 central value for N2525 is +25, not the +81 upper uncertainty. The
first representative-host audit inadvertently duplicated 2011by for N3982;
its claim of exact paper reproduction and its 0.044-mag difference are
retracted. The final host map assigns 2011by to N3972 and 1998aq to N3982,
and the supplied deletion script tests the swap.

A first exploratory velocity simulation produced non-positive cosmological
redshifts, emitted an invalid-log warning, and was interrupted before writing
a result. The revised host-level Monte Carlo draws one shared velocity per
host, uses the asymmetric D1 widths and explicitly rejects non-positive
cosmological-redshift draws; seed 7588 and 20,000 accepted draws per case.
The actual joint rejection fractions are approximately 0.18–0.25, so the
truncation matters. Results and all rho/residual assumptions are in
results/hierarchical_partial_id_v2.json. Early per-row independent velocity
and truncated-magnitude experiments are retained as historical artifacts but
were removed from the final replay; they are not hierarchical inference.

The Stiskalek SN-magnitude-selection branch includes a likelihood for
bias-corrected SN apparent magnitudes in addition to selection normalization.
Thus its Table D1 velocity posteriors are not independent of the SN sample.
The full field posterior and covariance decomposition are unavailable; adding
marginal velocity errors independently to the released covariance may double
count unknown terms. In this release, naively subtracting the squared plotting
velocity-error column from C gives negative diagonal elements for 61/73
matched calibrator rows, so we do not subtract it. A distinct z²/selection
prior integral is normalized and reported only as a separate stress test,
not multiplied into the D1 posterior or called a calibrated interval.

The publication-snapshot duplicate check was supplemented by reading the
full accepted-index entries for the closest results on SN age, magnitude
steps and host mass. Their index descriptions do not state this enumeration;
full linked materials were unavailable in the restricted environment, so
non-overlap is not claimed exhaustively. The older posed-source PDF was also
not present locally. An attempted read-only curl of PCR-5055 failed DNS (exit
6). The automatic approval reviewer rejected the requested network escalation,
reasoning that the external request would write its response to a project file
and was not necessary under the read-only authorization. No alternative
network route was attempted after that rejection. The existing official
snapshots remain the evidence base.

The Table D1 extractor verified the pinned v3 PDF and generated the 35-row
input locally; the clean replay generated exactly the same CSV (SHA-256
 e18749ffbe1e3bb5fe2213f3509fae1db2f6d778a8cdb979b030f6a9650533bf).
One delegated extractor check temporarily wrote a file in /tmp and then
removed it, contrary to the requested directory-only/preservation constraint;
the event is recorded in notes/extract_audit.md. The PDF and extracted input
are now retained as ignored local files in the clean replay directory and are
not committed as third-party material.

A genuinely standalone directory containing only scripts and hash-verified
input copies, with no issue.md and no parent-project imports, was replayed at
12:31–12:32 UTC. Its first attempt used the system's Python 2.7 and failed to
import SciPy; the failure is preserved in audit/failures/. After selecting the
specified Python 3.10.15 environment (NumPy 2.0.1, SciPy 1.14.1), all four
scientific scripts and cross-checks passed. Deletion, velocity-pressure and
baseline output hashes matched their independent local counterparts exactly.
The complete portable commands, input hashes, output and verdict are in
check_output.txt. An attempted preliminary copy using a path relative to the
wrong working directory also failed before changing files and was rerun with
the correct relative path.

A quick exploratory equatorial-to-Galactic longitude calculation used an
incorrect arctangent sign; its printed longitudes were not used in a fit.
Rechecking with the standard fixed IAU rotation gave, for example, 2001el
(l,b)=(251.516°,−51.399°), 2021hpr=(136.306°,39.450°), 2018gv=(231.853°,10.770°),
and 1999dq=(152.839°,−35.871°), consistent with the final matching audit.
The original printout remains in the retained session. The final independent
script uses the coordinator's redshift/sky/host-distance matching checks,
not that failed longitude formula.

The independent covariance audit script originally had a parent-project source
path as its default. Changed it to accept --source-dir with a standalone inputs
default, and replaced the intercept script's project-specific example with
standalone input paths. Ran both audit scripts inside the clean directory;
the scope JSON matched the independently generated result byte for byte
(SHA-256 92e91590fb7fd42dffcd5fe9077221b24a94062a280701f117d8661d9b9f5bf4),
and the catalogue audit's table, covariance and method-note sections matched
the previous audit exactly. The only differences were run metadata.
The same standalone fixed-flow-zHD intercept and cross-check commands were
rerun after the documentation-only example-path change, and passed against the
clean deletion, pressure and separate-rung outputs.

At 12:40–12:41 UTC, exported the scripts directly from local commit
8c79ad90e14cf86984a749de6e8d7af0e9898883 into a second standalone directory
without issue.md or outer-project imports. After generating the D1 CSV from the
hash-checked PDF, the baseline, all deletion sets, host-pressure simulation
and cross-checks passed; deletion and pressure hashes again matched exactly.
Full output is audit/postcommit_check_output.txt. The first archive extraction
attempt failed because the target directory had not yet been created; its
failure is retained in audit/failures/postcommit_archive_target.txt, and the
subsequent extraction and replay succeeded.

## 2027-01-01 16:38–16:47 UTC · Deterministic velocity-box improvement

Read the round16 PC-7588 join file, page snapshot, review JSON, existing
README, submission files and replay inputs. The baseline is the 35-host,
73-calibrator-row, 277-Hubble-flow-row joint GLS fit with fixed Table D1
Manticore velocities and the full released covariance.

Added `scripts/velocity_box_worst_case.py`. It computes the exact GLS contrast
coefficient row, separates the contrast into one host term per physical host,
and evaluates the asymmetric Table D1 endpoints. A 101-point grid per host
checks the endpoint extrema. The common interval scale λ is bisected to find
the first lower-bound zero. The stored JSON includes both all-host and the
published M101/N4424/N4536 leave-out cases, endpoint witnesses, row counts,
coefficient audits and the positive-redshift-domain diagnostic.

Command:

    python3 -u scripts/velocity_box_worst_case.py --data replay_clean/inputs/Pantheon+SH0ES.dat --cov replay_clean/inputs/Pantheon+SH0ES_STAT+SYS.cov --velocity-table inputs/table_d1_velocity.csv --out results/velocity_box_worst_case.json

Results are −0.026485758 mag as the all-host λ=1 lower bound and
−0.056442363 mag for the three-host leave-out. The lower bound reaches zero at
λ=0.809919676 and λ=0.480182945. The full-host upper endpoint is unbounded in
the raw box because N4424's +340 km/s endpoint makes the 2012cg corrected
redshift non-positive. Direct GLS refits at the stored critical witnesses give
3.11e−15 and 8.44e−15 mag residuals.

Failures and corrections during this addition:

* The first run raised `ValueError: redshifts must be positive` at N4424's
  +340 km/s upper error endpoint. The endpoint is physically outside the
  positive-redshift domain, so the script now records an unbounded upper
  endpoint while retaining the finite lower bound.
* Two initial runs exceeded the short command window because each scale
  evaluation recomputed quadrature nodes and host terms. The script was
  corrected to cache Gauss–Legendre nodes and reuse the GLS fit. The final
  run completed in 3.5 seconds.
* A first documentation patch invoked the system Python 2.7 and failed on
  Unicode text. It was rerun with the requested Swift Conda Python and made
  the intended documentation edits.

## 2027-01-01 16:49–16:51 UTC · Independent box coverage verification

The initial endpoint-only audit was strengthened with an analytic derivative
check. For each host, the derivative of the row magnitude with respect to
velocity was evaluated over 1001 points on the positive-redshift interval.
All 35 host terms had a single derivative sign in both the full and leave-out
scenarios, so endpoint selection is monotone on the audited domain. The 101-
point value coverage audit also passed for every host.

Added `verification/velocity_box_independent_check.py`. It uses an independent
SciPy Cholesky solve to form the contrast coefficient `a`, verifies `a^T X =
[0,1]`, refits the central, λ=1 lower and critical-witness velocity vectors,
and tests 100 valid random interior points per scenario against the reported
bounds. The all-host case rejected five of 105 proposals for non-positive
corrected redshift. All accepted points were within the bounds and no point
was outside. Output and hashes are in
`verification/velocity_box_independent_check_output.txt`.


## 2027-01-01 16:54 UTC · Continuous monotonicity certificate

To avoid relying only on sampled derivative points, added a continuous interval
enclosure to `velocity_box_worst_case.py`. For each velocity subinterval it
uses the exact positive factor form of dy/dv and the integral bound
z/E(z) <= I(z) <= z, then propagates coefficient signs to derivative lower and
upper bounds. With 64 subintervals, all hosts certify one derivative sign in
both scenarios. The mixed-sign coefficient hosts N3147, N5584, N5728 and N7250
have positive all-host derivative lower bounds 4.7381e-06, 7.0826e-05,
5.5606e-06 and 1.9970e-05 mag per km/s. Endpoint selection is therefore a
continuous interval result on the positive-redshift domain.

The independent checker now accepts `--data`, `--cov`, `--velocity-table` and
`--results`, defaulting to the standalone `inputs/` layout used by README. The
local replay command passes `replay_clean/inputs/` explicitly. It asserts the
saved central value, λ=1 lower bound and zero critical witness before testing
interior points.

## 2027-01-01T17:03:32+00:00 · Final mathematical audit

The working copy of the velocity result had reverted to an earlier endpoint-only output with nonstandard Infinity tokens. Archived its exact bytes (SHA-256 216fe38d9e328f06df5c7f80d2e9a19efc38c6e08afaa3870b8ef2881072f778) in the coordinator archive and recovered the continuous certificate from a4ea36d. Checked both positive N4424 coefficients and supplied the limiting argument at z approaching zero. Reproduction uses the README commands and the independent verification script.

## 2027-01-01T17:05:57+00:00 · BLAS replay

The one-thread archive check matched four baseline products but failed byte comparison on velocity_box_worst_case.json. A recursive comparison found 765 floating-point differences, maximum absolute 1.092e-11 (on the near-boundary derivative of about 19545) and maximum relative 1.146e-12, with identical remaining fields. Retained the previous product in c3edfd5. Used the new single-thread output for the reproducible reference and specified the BLAS settings in README.
