# PC-3819 research log

## 2027-01-01T09:17:19+00:00 · Selection

At 2027-01-01T08:56:25.818041+00:00 the coordinator checked the official statement, accepted index, record graph, status and all-state GitHub issue search with `python3 -B research/submission-refresh/refresh_five.py round12`. There were no direct issue matches, listed results or linked threads for this problem. The local source snapshot is `research/submission-refresh/round12/refresh-20270101T085613Z`. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-003819/) · [Participation instructions](https://openrsi.foundation/openrsi-physics/join.txt)

## 2027-01-01 09:16 UTC · Input availability

The coordinator ran `python3 -B research/submission-refresh/round12_sources.py`, the same command with `find`, then `python3 -B research/submission-refresh/round12_data.py` and `python3 -B research/submission-refresh/round12_verify.py` from the parent project. The local request log, input_audit.json and keyword/citation searches are in the round12 cache. The local catalogue checks read `2112.00052.source` (main.tex, Table A1, 118 objects) and `2512.13345.source` (apssamp.tex, both parts of Table II, 113 objects including 100 with all three luminosity proxies). An initial scan stopping at the first tabular end saw 63 rows. Counting both pieces included a repeated numeric header until a numeric-redshift check was applied. Two rows use both dashes and dots for absent line columns. No physical match is implied by row counts.

## 2027-01-01T12:46:25+00:00 · Deliverable contract audit

Read the official solution.yml, join.txt, pc-3819.html, review.json, issues-3819.json, accepted.json, graph.json, founding.json, related/PC-3819.json, and round12_verify.py from the pinned round12 snapshot. Parsed the solution template with Python/YAML and confirmed 18 substantive IDs in this exact order: problem, open_part, builds_on, result, claim, verdict, materials, ai_trajectory, sources, tools, ai_models, ai_harness, ai_time, ai_cost, contributors, notes, terms, credit. The review entry has no accepted result, record, thread or issue; the issue search has zero direct matches. A numeric issue-key collision was found: accepted/founding entry 3819 is PC-090545, not PC-003819, so it is excluded from the PC-3819 prior-work set. Wrote deliverable_plan.md with the package tree, baseline/increment gates, exact issue-field contract, replay transcript requirements, and current gaps. No scientific result or unverified number was added.

## 2027-01-01T09:30:00+00:00 · Sources/duplication audit (worker sources_audit)

Read the retained official response and source cache before any new inference. Opened `round12/refresh-20270101T085613Z/join.txt` (HTTP 200, SHA-256 `d1448b8ac8b62b4364be6d605f4401608225b2450b7df5c4b4aaad3ba91bca3d`) and `pc-3819.html` (HTTP 200, SHA-256 `efcb97321f5e742ab4798a52cf7da1e73e12b9417b25292ca999a7347d3b6331`). The page states PC-3819 is partly solved, expert review, last checked 2026-12-01, and lists only arXiv 2112.00052, 2512.13345, 2305.08179 and 2412.19665.

Read `related/PC-3819.json` (UTC `2027-01-01T08:57:18.433478+00:00`, SHA-256 `7b56cfea6188b2892be78dcc10e6a1fedf71910abba42b40290e4fa684121b60`); its reverse citation lists are empty for all four source IDs and ranked hits are unrelated problems. Parsed `review.json` at checked time `2027-01-01T08:56:25.818041+00:00`: PC-3819 has empty accepted/record/thread/issue arrays. Parsed `issues-3819.json`: GitHub REST lexical search had `items=[]`, `incomplete_results=false`, `literal_matches=[]`. Structured search of `accepted.json` found no object whose problem/id is PC-3819 or PC-003819; `results.json` contains neither exact label. A numeric 3819 key in the huge catalogue refers to another problem and was excluded.

Opened the four cached extracted texts and corresponding PDFs; request log records HTTP 200 and SHA-256 for each. The source-level audit and all hashes are in `audit_sources.md`. Attempted live `curl` for openrsi.foundation and api.github.com at 2027-01-01T09:29Z; DNS resolution failed in the sandbox (`Could not resolve host`), so no live result was silently substituted.

## 2027-01-01T12:54:56+00:00 · Deliverable gap refresh and clean replay design

Updated deliverable_plan.md after inspecting the shared checkout. Since the initial plan, audit_sources.md, live response/header captures, source_2112/, source_2512/, work/source_extract/, work/inspect_rows.py, work/test_parse.py and baseline_repro.py are present. README.md, issue.md, submission/, check_output.txt, the row-level 118-to-113 crosswalk, source manifest, independent checker and completed baseline/increment outputs remain open. Added clean_replay_checklist.md with temporary-copy isolation, deterministic environment, package-contract checks, frozen-input verification, baseline-first replay, independent decomposition replay, provenance checks, complete transcript capture and explicit stop conditions. No scientific result or conclusion was added.

## 2027-01-01T12:58:18Z - Baseline reproduction (worker baseline_repro)

Extracted 2112.00052.source and 2512.13345.source TeX packages into work/source_extract/2112/main.tex and work/source_extract/2512/apssamp.tex; SHA-256 records are in work/baseline/source_sha256.txt. Wrote and ran baseline_repro.py with python3 (NumPy 2.0.1, SciPy 1.14.1), using deterministic Nelder-Mead then bounded L-BFGS-B, no random seed. The parser found the expected 118 rows (59/59 R_Fe split) and 113 rows in 2512 (100 complete three-proxy rows, 13 rows with absent line fluxes). Generated work/baseline/table_2112_118.csv, table_2512_113.csv, and baseline_summary.json.

The 2112 free-Omega flat-LCDM fit gave Omega_m=0.999999 (prior edge), beta=1.36069, gamma=0.42048, sigma_ext=0.23264, -2lnL=17.991 (published Table 2: 0.998, 1.361, 0.422, 0.231, 17.52). Low/high R_Fe fits gave (beta,gamma,sigma)= (1.46019,0.47105,0.20517) and (1.26571,0.38323,0.22106). For 2512 tau-F5100, the fit gave beta=1.38971, gamma=0.45339, sigma=0.16453, -2lnL=-28.497, reproducing the source BFP row (-28.51; beta=1.383, gamma=0.453, sigma=0.166) to rounding. Literal Table II H-beta and [O III] line-proxy fits did not reproduce source BFP likelihood/parameters under its stated likelihood; results and failed checks are preserved in baseline_repro.md and work/debug_*.py, with no unverified line-proxy number promoted as an increment.

## 2027-01-01T13:04:00Z - Required reference reads (worker baseline_repro)

Opened cached PDF/text for 2412.19665 and 2305.08179. The former documents a homogeneous 41-AGN H-alpha/H-beta sample, rest-frame lags, peculiar-velocity-corrected redshifts, measured-flux (not frozen luminosity) recomputation, H0=70 RM-only fits, and the same directional asymmetric-lag Gaussian likelihood used here. The latter documents 58 X-ray-detected Mg-II RM QSOs and paired R-L versus X-ray/UV luminosity-distance offsets, with extinction as a possible systematic. Detailed line ranges and scope limitations are in work/reference_read.md.

## 2027-01-01T13:08:00Z - Preliminary source-name crosswalk (worker baseline_repro)

Using only parsed table names (not redshift-nearest matching), generated work/baseline/name_crosswalk.json and name_candidates.json. There are 39 compact-name matches and 12 coordinate-prefix aliases (51 candidate intersections); alias names, redshift differences and 2112 reference codes are in work/name_crosswalk.md. The later TeX table lacks RA/DEC columns, so aliases remain candidates pending coordinate/season/reference verification. No candidate was promoted solely from a close redshift.

## 2027-01-01T13:15:00Z - 2112 three-parameter R_Fe baseline

Extended baseline_repro.py to include the source-stated 3-parameter relation mu=beta+gamma(log L-44)+k R_Fe with k^2 sigma_RFe^2 in the variance. Replayed the source-faithful fit: all 118 free-Omega flat-LCDM gave Omega_m=0.999999, beta=1.56278, gamma=0.44963, k=-0.27139, sigma_ext=0.20927, -2lnL=-2.974 (source Table 2: 0.998, beta=1.558, gamma=0.448, k=-0.264, sigma=0.210, -1.20). Low/high 59-row diagnostics are in work/baseline/baseline_summary.json and baseline_repro.md.

## 2027-01-01T13:20:00Z - Coordinate evidence for aliases

Retained RA/DEC columns from the 2112 parser and decoded coordinate-bearing J names in the 2512 aliases. The 11 SDSS alias pairs have angular separations 0.00--0.285 arcsec, while the IRASF12397+3333 shorthand cannot be decoded to a full coordinate and remains unresolved. Machine-readable evidence is work/baseline/coordinate_audit.json; no redshift-only alias was accepted.

## 2027-01-01T13:25:00Z - Original 2112 canonical offset check

Computed the paper's Delta log tau diagnostic against the canonical Bentz-style 2-parameter relation (beta=1.527, gamma=0.533), keeping it separate from the simultaneous cosmology fit. At Omega_m=0.998, the full 118 slope is -0.3029 +/- 0.0538 (Spearman rho=-0.4201, p=2.18e-6); low/high subsets are -0.2678 +/- 0.1884 and -0.2876 +/- 0.0958. The source text reports -0.295 +/- 0.057 and quotes rho=+0.423; the magnitude and slope agree, with the sign recorded as a convention discrepancy. Output is work/baseline/offset_canonical.txt and the method/limit is in baseline_repro.md.

## 2027-01-01T13:30:00Z - Same-object proxy offsets

For the 100 rows carrying all three luminosity proxies, computed direct log flux ratios (the luminosity-distance term cancels for the same redshift): mean/median/sd log(F_Hbeta/F5100) = -1.7201/-1.7150/0.2314 dex; mean/median/sd log(F_OIII/F5100) = -2.1742/-2.1450/0.5177 dex. Values and fixed-Omega audit fits are in work/baseline/proxy_offsets.txt. These are paired proxy diagnostics, not cosmological claims.

## 2027-01-01T13:35:00Z - Source manifest

Added work/source_manifest.json with actual arXiv PDF/source URLs, local cached paths, HTTP=200 request records and SHA-256 values for 2112.00052, 2512.13345, 2412.19665 and 2305.08179. JSON validation passed; no network write or publication was performed.

## 2027-01-01T13:21:35Z - Timestamp correction note

The source manifest generated_utc field was corrected to the shell clock value observed at validation (2027-01-01T13:21:35Z). Earlier worker notes retain their recorded labels as entered during the shared session; scientific outputs and hashes are unaffected.

## 2027-01-01T13:05:00Z · Baseline 3-parameter and offset audit

Replayed the 2112 R_Fe control before using it in the increment. With the same flux-derived flat-LCDM likelihood, the 118-row 3-parameter fit is Omega_m=0.999999, beta=1.56278, gamma=0.44963, k=-0.27139, sigma_ext=0.20927 and -2lnL=-2.974, close to the paper's Table 2 values. Low/high R_Fe fits and the canonical Bentz offset regression are in baseline_repro.md and work/baseline/offset_canonical.txt. The full-sample maximum remains boundary-limited.

## 2027-01-01T13:10:00Z · Validated crosswalk and common decomposition

The primary crosswalk was restricted to the 39 compact-name rows in work/baseline/name_crosswalk.json and the 11 SDSS aliases whose encoded J coordinates agree with the 2112 RA/DEC at 0.00--0.285 arcsec in work/baseline/coordinate_audit.json. IRASF12397+3333 has a truncated coordinate-style name and remains unresolved. The 18 RM labels and near-redshift/flux candidates were excluded because the opened later table has no coordinates, seasons or original-reference fields for an auditable identity match. The resulting paired sample is N=50.

Ran work/incremental.py under python3, NumPy 2.0.1 and SciPy 1.14.1, with fixed H0=70, Omega_m prior [0,1], common symmetric first-order lag errors, observed-flux luminosities, deterministic multi-start Nelder--Mead followed by bounded L-BFGS-B, and bootstrap seed 3819, B=50. Original matched Delta2lnL(Omega_m=0.3)=1.5229825; later matched=1.3559832; matched R_Fe control=0.8111966. Six-order marginal changes were lag -0.43545 (range -0.56462,-0.30464), flux +0.09774 (0.02609,0.17104), redshift +0.17072 (0.10517,0.23544), net -0.1669993. Bootstrap median -0.07780, p05=-0.64084, p95=+0.42782, all 50 successful. The edge maximum was not interpreted as a significant deceleration signal.

## 2027-01-01T13:14:00Z · Independent verification and standalone package

Created submission/data from the frozen parser outputs and submission/code/replay.py with no absolute paths or outer-directory dependency. The standalone replay was run from submission/code and reproduced N=118, N=113, validated_pairs=50 and the stored fit/decomposition values. work/independent_check.py used an independent 96-point Gauss--Legendre integral: maximum relative distance error 3.8808e-16; direct NLL differences 9.24e-14 and 1.26e-13; six-order identity error 2.78e-17; bootstrap success 50/50.

## 2027-01-01T13:21:35Z · Source manifest correction

Updated work/source_manifest.json generated_utc to the shell clock value 2027-01-01T13:21:35Z. It records the six opened arXiv PDF/source URLs, HTTP=200 responses, local cache paths, SHA-256 values and roles. No source was published or uploaded.

## 2027-01-01T13:23:00Z · Deliverables drafted

Wrote README.md, submission/solution.md, submission/data_description.md, submission/results.csv, submission/replacement_order.csv, submission/code/replay.py, complete check_output.txt and the 18-heading issue.md. The issue starts with the required title, uses the exact solution.yml heading order, gives the expert-review verdict, and leaves the four confirmation boxes and final materials link for the main session's final handoff as requested. All line-proxy reconciliation failures remain under work/debug_*.py and are explicitly described as limits.

## 2027-01-01T13:22:30Z - Manifest hash correction

Validation found one transcription typo in the 2412.19665 PDF hash in work/source_manifest.json (one character at position 36). It was corrected to the SHA returned by sha256sum; a six-input replay now reports True for every manifest hash.

## 2027-01-01T13:43:00Z · Round13 Grier RM-ID expansion

Fetched and opened the public Grier et al. PDF https://arxiv.org/pdf/1711.03114 (HTTP 200, SHA-256 1fa26d2d91437ad55ea58c64e2a5a348d9ca813271fc9ae106251471f03f7ca5) and read Table 1 line-by-line. Fetched the cached round13 SDSS-RM review text arXiv:2305.01014 (SHA recorded in source_manifest.json). The requested CDS URL returned HTTP 404; its HTML and headers were retained as a failed source attempt, not treated as data.

Ran work/rm_id_audit.py with the swift Python environment. All 18 RM labels in the 2512 table were uniquely verified against Grier Table 1 SDSS names, RA, DEC and redshift, and each matched one 2112 row within 0.458 arcsec. Grier's monitoring began in 2014 and extended through 2015--2017; the later Average Scheme combines epochs. Added these as 18 coordinate-confirmed cross-season sensitivity pairs while preserving the strict 50-row subset.

Ran work/incremental_expanded.py with the same H0=70 flat-LCDM common likelihood, seed 3819 and B=500 whole-object bootstrap. Expanded N=68 results: old Delta2lnL(Omega_m=0.3)=5.0796242, later=4.4107158, old R_Fe control=6.5113324, six-order net=-0.6689084. Bootstrap mean=-0.6099675, median=-0.6188784, p05=-2.0960268 and p95=+0.9126816, all 500 successful. This reverses the strict-50 R_Fe interpretation (0.811), so the result is direction-unstable across the cross-season sensitivity choice.

Ran work/deletion_analysis.py. Removing all 18 Grier-confirmed SDSS-RM rows returns N=50 and the strict old 2p/R_Fe values 1.5229825/0.8111966. Single original-reference-group deletions are retained in work/deletion_analysis.json; group 4 is the SDSS-RM block, and other group deletions leave old R_Fe values 3.237--6.602.

## 2027-01-01T13:50:00Z · Final validation before local commit

Re-ran py_compile on baseline_repro.py, strict and expanded increment scripts, deletion audit, RM-ID audit, independent check and both standalone replay scripts. The strict standalone package reports validated_pairs=50; the expanded package reports validated_pairs=68. The expanded work run has 500/500 successful whole-object bootstrap resamples. The final sensitive-pattern scan over README.md, submission/, issue.md, audit_sources.md and log.md returned no hit for private paths, credentials or contact data. CSV line endings were normalized for the staged clean package; raw TeX/header captures remain locally retained but ignored from the clean commit. git diff --cached --check passes. Next action: create the local Git commit and record its SHA in the final handoff.

## 2027-01-01T14:43:18Z · Alias/season/source-group audit (worker sources_audit)

Read-only inspection of `work/crosswalk.csv/json`, `work/name_crosswalk.md`, `submission/data/coordinate_audit.json`, `submission/data/rm_id_audit.csv/json`, the two parsed baseline tables, `source_2112/main.tex`, `source_2512/apssamp.tex`, and the retained 50/68 replay JSON. The raw crosswalk has 70 rows (39 exact-name, 12 coordinate/IRAS candidates, 18 RM-z+flux, one documented 3C273 alias). The strict set is 50 (39 exact + 11 coordinate-decoded aliases); IRASF12397+3333 is unresolved and 3C273/PG1226+023 is excluded because later coordinates/season/reference fields are absent. One candidate_count=2 was found: PG1001+291 also has SDSSJ100402 in 2112. The opened 2112 TeX explicitly says these are the same object with two independent lag estimates; the exact PG row is retained once and SDSSJ100402 is not double-counted. Both tables have unique exact and normalized names internally.

The 18 RM labels in `rm_id_audit.json` all passed (`n_requested=18`, `n_verified=18`, `failures=[]`), each with one Grier Table-1 coordinate match within 0.458 arcsec. They all belong to old reference group 4,c,beta and represent SDSS-RM multi-season rows; the 2512 Average Scheme combines campaigns/epochs. Expanded 68 therefore equals strict 50 plus these 18 sensitivity rows, and carries old R_Fe values because 2512 has no R_Fe column. Counts by lag/R_Fe/reference-cosmology group and every row are in `work/alias_season_audit.md`.

Literature checks: opened source TeX for arXiv:2112.00052 and 2512.13345 and checked real comparator URLs/arXiv metadata for Du & Wang 1909.06735, Yu et al. 1911.10802, Grier 1711.03114, Shen 1810.01447, Wang & Woo 2408.15872, and Khadka et al. 2205.05813. Khadka et al. report a negative R_Fe--lag-offset relation and high-R_Fe versus low-R_Fe cosmological contrast; none reports the strict-50 to expanded-68 profile reversal. Both primary papers use flat/uniform priors; no Jeffreys-prior version or same reversal was found. The retained fit values show k remains negative (50: -0.4621; 68: -0.4299), while the cosmological R_Fe-controlled Delta2lnL(Omega_m=0.3) changes from 0.811 to 6.511; the direction change is a sample/season sensitivity, not a k sign flip.

Wrote `work/alias_season_audit.md` (170 lines, SHA-256 `c60c853dcd8bcb5b65dfa56c61c92592d295df1e674bb9b13adfb125b0da2846`). No core code or data were edited.

## 2027-01-01T14:54:04Z · Portable source bundle and release-file audit

Added submission/code/prepare_sources.py as an independent provenance entry point. It accepts repeatable --source-dir arguments or fixed manifest URLs, supports --offline, verifies SHA-256 before use, safely extracts main.tex and apssamp.tex from the two pinned tar archives, validates the Grier arXiv:1711.03114 PDF, runs pdftotext -layout and checks the generated text SHA-256. The --all mode fetches only the four primary PDF URLs and deliberately excludes the 2305.01014 abs-page record because that entry is cached extracted text rather than direct bytes. Added test_prepare_sources.py; the offline test accepted all three default inputs, rejected a one-byte-corrupted Grier PDF and rejected a path-traversal tar member.

Replaced external parent-cache local paths in submission/data/source_manifest.json with package-relative filenames and source-builder metadata. Updated README.md, submission/data_description.md, submission/solution.md, issue.md, baseline_repro.md, clean_replay_checklist.md and check_output.txt with the portable source command, hash evidence, release checklist and the fact that numerical replay uses tracked submission/data only. Removed full source/text files from the Git index (sources_round13/2305.01014.txt, submission/data/2305.01014.txt and work/2512pdf.txt) while retaining local copies and adding ignore rules. A copied package with source archives, Grier PDF/TXT and parent-cache directories removed replayed submission/code/replay.py successfully (old=118, new=113, validated_pairs=50) using the recorded NumPy/SciPy environment. No publication or network upload was performed.

## 2027-01-01T14:58:39Z - Expanded replay, stratified bootstrap and independent Powell validation

Reworked submission/code/replay_expanded.py. It now emits exactly one JSON object on stdout for both default and --bootstrap runs, retains old_full, new_full, old_matched, new_matched and decomposition, precomputes the Gauss-Legendre luminosity arrays and uses an analytic gradient with bounded SLSQP. The selected optimizer result prefers successful constrained fits over abnormal terminations. A fit is eligible for an interval only when its free fit and both fixed-Omega (0.3 and 2/3) subfits converge and all profile Delta(2 ln L) values are nonnegative within 1e-7.

The 500-replicate run was:

    cd PC-3819/submission/code
    python3 replay_expanded.py --bootstrap 500 --output ../data/replay_expanded_output.json > ../replay_expanded_output.json

The 50-row and 68-row samples each have 500 raw, converged and eligible replicates; all fixed-Omega subfit success counts are 500 and all profile penalties are nonnegative. The 68-row sampling uses the same 50 primary-layer indices as the 50-row draw plus 18 independent draws from the Grier-coordinate RM layer; this scheme and per-replicate indices are retained in the JSON. The 50-row net replacement interval (p05, median, p95) is [-0.6963, -0.1060, 0.4055], and its old-observed R_Fe effect interval is [-1.2386, -0.6912, -0.0964]. The 68-row intervals are [-2.0526, -0.6534, 0.8193] for net replacement and [-0.1445, 1.4278, 2.8401] for old-observed R_Fe effect. The paired 68-minus-50 intervals are [-1.6587, -0.5166, 0.6877] for net replacement and [0.3596, 2.1433, 3.4463] for the old R_Fe effect. No R_Fe value is inherited into later 2512 rows; new_rfe_control is explicitly unavailable because that table has no R_Fe measurement.

Added submission/code/replay_independent.py, which uses a separate bounded Powell parameterization with profiled beta and no analytic gradient. It rechecked both main samples and the most extreme eligible bootstrap draws (minimum/maximum net change and old R_Fe effect). Main-point Powell/SLSQP differences are at numerical precision; anomaly rechecks are retained in submission/data/independent_validation.json and embedded under independent_validation in replay_expanded_output.json. Syntax, JSON parsing and the full 500-run output were validated after the merge.

## 2027-01-01T15:00:29Z · Clean baseline fallback audit

Removed the remaining baseline dependency on ignored TeX extraction: baseline_repro.py now prefers work/source_extract or submission/data/source_build when present and otherwise reads the tracked submission/data/table_2112_118.csv and table_2512_113.csv. A temporary copy with source_2112/, source_2512/, work/source_extract/, Grier PDF/TXT and parent-cache paths removed completed the baseline with exit 0 and counts 2112=118 (59/59), 2512=113 (all3=100, missing line proxies=13). CSV output was normalized to LF and the writer now emits LF directly, so git diff --check remains clean. This confirms that both the baseline and standalone replay run from the release files without untracked source bytes.

## 2027-01-01T15:02:03Z · Work-manifest path sanitization

Mirrored the package-relative source manifest into work/source_manifest.json and replaced parent-cache names in work/baseline/source_sha256.txt, work/baseline/check_output.txt and work/reference_read.md with source-cache or caller-supplied-cache wording. Hash values and audit meaning are unchanged; the release no longer has a tracked work artifact that points to a user directory or requires an untracked parent path. Historical command paths remain only in the append-only research log as provenance.

## 2027-01-01T15:03:52Z · Final source-builder checks

Re-ran test_prepare_sources.py with the two caller-supplied local cache directories: inputs_verified=3, bad_hash_rejected=true and unsafe_tar_member_rejected=true. Recompiled baseline_repro.py, prepare_sources.py and test_prepare_sources.py with the recorded Python environment; git diff --check passed. The release-file search still finds no tracked PDF, source archive or full paper text. No network request, publication or upload was made.

## 2027-01-01T15:03:58Z - Final expanded-output rerun after R_Fe inheritance removal

Re-ran the complete 500-replicate command after removing all inherited-new-row R_Fe fits, so the saved replay output matches the final code rather than the earlier intermediate version. Both sample50 and sample68 have 500/500 eligible replicates under the strict free-plus-fixed-subfit convergence and nonnegative-profile criteria. The output was then rechecked with replay_independent.py and its independent_validation object merged into both submission/data/replay_expanded_output.json and submission/replay_expanded_output.json. JSON parsing, py_compile and absence of null/NaN values passed.

## 2027-01-01T15:12:00Z - Powell anomaly recheck correction

The first independent Powell pass exposed a local-minimum failure for one extreme old-R_Fe resample. replay_independent.py was corrected to run Powell from both generic starts and the SLSQP parameter hint, then select the lowest successful objective. After rerunning, all main-point Powell/SLSQP NLL differences are below 4e-5 and the eight extreme eligible resamples checked have maximum NLL difference 1.21e-4. The corrected independent_validation.json was merged into both expanded replay JSON files.

## 2027-01-01T15:16:03Z · Final replay/doc synchronization before commit

Synchronized README.md, submission/solution.md, submission/data_description.md and issue.md with the final definition Delta_Omega=2[NLL(Omega_m=Omega)-NLL_min]. The strict 50 rows are described as a strict identity subset rather than a same-season sample. The 18 Grier Table-1 rows are described as a cross-season sensitivity layer; RM301 sets the maximum old/Grier separation at 0.458 arcsec. The documents state that k remains negative and that the R_Fe profile effect changes from -0.711786 on 50 rows to +1.431708 on 68 rows. They retain the H-beta/[O III] non-reproduction, all-SDSS-RM deletion, literature/Jeffreys audit and source-builder limitations.

The final submission/data/replay_expanded_output.json is one valid JSON object with B=500, shared-primary-plus-extra-RM sampling, raw/eligible/converged=500 for both samples, all fixed-Omega subfits successful and no negative profile penalties. The old-observed R_Fe-effect intervals are 50: [-1.238615,-0.691168,-0.096369], 68: [-0.144483,+1.427830,+2.840090], and paired 68-minus-50: [+0.359648,+2.143342,+3.446264]. No later-table R_Fe fit is fabricated because 2512 has no R_Fe column.

submission/code/replay_independent.py now uses transformed Powell coordinates (logit Omega_m, log gamma, log sigma, atanh(k/10)), multiple starts and SLSQP hints only as starts; it remains an independent objective/optimizer check. The recorded main-point differences are below 4e-5 and extreme eligible-resample NLL differences below 1.21e-4. check_output.txt was rewritten to match the final commands and output. Full source/PDF/TXT files remain local and ignored; the tracked release has only derived tables, code, hashes and concise audit text.

## 2027-01-01 15:46 UTC · Coordinator closeout

The isolated replay of 8dbfa4e rebuilt the inputs and checked the shared draw indices in all 500 pairs. The old R_Fe effect increased in 491 pairs. The issue now states the paired percentiles and the unchanged sign of the fitted coefficient in three sentences. See research/submission-refresh/round14/replay-3819-20270101T152126Z/report.json in the local workspace. The local draft leaves contributor confirmation boxes open.


## 2027-01-01 17:03–17:20 UTC · Cross-season subset sensitivity audit

Added `submission/code/crossseason_subset_sensitivity.py` and generated
`submission/data/crossseason_subset_sensitivity.json`. The script uses the
existing fixed common-symmetric likelihood and refits every single addition
(18 subsets), every removal of one (18), two (153) and three (816) of the
18 Grier-coordinate cross-season rows. The strict-50 R_Fe effect is
−0.711785866. RM551 alone changes it to +0.486890 and RM392 alone to
+0.337409, so one addition is sufficient. The minimum remaining effect after
removing 1, 2 and 3 rows is +1.036294, +0.476226 and +0.063499. The four-row
set RM265/RM392/RM551/RM694 gives −0.327303, establishing a minimum of four
removals after the exhaustive lower-order audit.

Added `submission/code/crossseason_independent_check.py` with a separate
96-point Gauss–Legendre luminosity integral and refits of the RM551 addition
and four-removal witness. It reproduces +0.486889999434879 and
−0.327302605564477. The independent output records three fixed-Omega_m=0.3
L-BFGS-B line-search warnings. Their objective values agree with the primary
replay and remain retained for comparison without being described as fully
converged. The historical transformed-Powell attempt is retained separately in
submission/data/crossseason_powell_failure_history.json. Its fixed-Omega_m=0.3
fit fell to gamma approximately 1e-6 and NLL approximately 47.69775 because of
a local optimization failure. The earlier logit-boundary attribution was
incorrect.

Commands:

    python3 submission/code/crossseason_subset_sensitivity.py
    python3 submission/code/crossseason_independent_check.py
