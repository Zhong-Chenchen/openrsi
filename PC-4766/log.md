# PC-4766 research log

The initial coordinator entries below are retained from the round-12 run. A later draft had future placeholder timestamps; that draft is preserved at work/log_prefilled_before_time_correction.md but is not used as evidence. All entries after the correction use UTC command stamps or file-time ranges.

## 2027-01-01T09:17:19Z · Selection

At 2027-01-01T08:56:16.706537+00:00 the coordinator checked the official statement, accepted index, record graph, status and all-state GitHub issue search with python3 -B research/submission-refresh/round12/refresh_five.py round12. The only issue was upheld challenge #10855, already closed. The decision and amended statement were read. No submitted solutions, listed results or linked research threads appeared in the snapshot. The local source snapshot is research/submission-refresh/round12/refresh-20270101T085613Z. Problem: https://openrsi.foundation/openrsi-physics/commons/p/PC-004766/ .

## 2027-01-01T09:16 UTC · Input availability

The coordinator ran round12_sources.py, round12_data.py and round12_verify.py from the parent project. The request log, input_audit.json and keyword/citation searches are in the round12 cache. Tables B4–B5 in 2001.11564 have 35+28 pairs. The pinned galstreams archive 6a304c05bea7f774390a11082ea127719e99b70a passed ZIP validation, with 217 non-comment master rows, 141 enabled unique names and 220 summary ECSV entries. The alternate documentation URL returned HTTP 404; the primary archive and README returned HTTP 200.

## 2027-01-01T09:27–09:31 UTC · Integer significance audit

Read Section 3.5 of arXiv:2001.11564. First reproduced the fixed-axis tail 0.04206626075649221 at p=1/5 using integers. Then ran verification/orthogonal_scan.py. Its output and proof give the iid hard-count scan lower floor 0.125350533608887 at k=19 and 0.06632875038970167 at k=20. The actual observed maximum, measurement-probability sums, directional selection, duplication and confirmation data still need separate evaluation.

## 2027-01-01T13:05–13:09 UTC · Source and overlap audit

The source_audit.md file was written at local file time 21:05 (+08), corresponding to UTC 13:05. It records reads of join.txt, pc-4766.html, related/PC-4766.json, founding/review/issues/accepted/graph/discussion snapshots and solution.yml, plus the live DNS failures. The related query has no citation hits for the four listed papers; the only literal PC-4766 issue is closed #10855. No new accepted result was found.

## 2027-01-01T13:12–13:15 UTC · Original source extraction and baseline data

At local file time 21:21 (+08), build_baseline_data.py wrote baseline_streams.csv and baseline_meta.json. The command had previously extracted 2001.11564.source with gzip and tar. The parsed source has 35 + 28 anchor rows and Sagittarius from main.tex Section 3.1. No source row was fabricated; all inputs are retained under source_extract/.

## 2027-01-01T13:16–13:22 UTC · galstreams catalogue

catalog_extract.py and catalog.csv have local file times 21:21–21:22 (+08). The pinned ZIP was unzipped at commit 6a304c05bea7f774390a11082ea127719e99b70a (SHA-256 1a6ffc0afb0451f9d38fbc16ce16de4cbe516bca6094992946b0af2800b4243b). The master log has 217 rows, 141 On rows and 141 unique enabled names; no duplicate enabled Name occurs. Endpoint summaries were transformed to Galactocentric poles with x_sun=-8.122 kpc and z_sun=0.0208 kpc. Sagittarius uses the Law (2010) axis.

## 2027-01-01T13:16–13:31 UTC · Fixed direction, masks and exact scan

The observed calculations give 20/64 for the published baseline axes and 32/141 for all current enabled names. Explicit disk/warp or possible ACS-associated removal {ACS,EBS,Monoceros,Yangtze} gives 29/138. Discovery and InfoFlags strata, co-ancestry means and endpoint selection strata are in submission/results.json and derivation.md. submission/reproduce.py and the independent_scan_check.py file were written by local file times 21:30–21:31 (+08). Exact maxima are 25 for the baseline and 46 for the current catalogue; the independent implementation returns the same maxima.

## 2027-01-01T13:33 UTC · Independent bound files copied

The independent_bound.md and related JSONL files have local file time 21:33 (+08). They contain inclusion-exclusion, labelled small-n enumeration, a 100,000-draw seeded check, and the non-iid Fibonacci-hemisphere counterexample. These are retained unchanged in verification/ and submission/verification/.

## 2027-01-01T13:40:44–13:40:45 UTC · Final Python deterministic replay

The final_reproduce_stdout.txt, results.json and results_table.csv have local file time 21:40:44 (+08). The command was executed from PC-4766 with the Swift Python 3.10.15 environment as

    python submission/reproduce.py --mc64 200 --mc141 100 --uncertainty-draws 2000

It completed in 179.34 seconds. It reproduced 20/64 baseline, 32/141 current, scan maxima 25 and 46, baseline propagated sum 18.979 and current stress sum 33.511. This Python calibration was superseded for the requested large Monte Carlo by the C++ run below; its output remains in results.json and final_reproduce_stdout.txt.

## 2027-01-01T13:41:54–13:42:00 UTC · 2,000-repetition C++ all-direction calibration

scan_mc_start_time.txt and scan_mc_end_time.txt are command-generated UTC stamps. scan_mc.cpp was compiled with g++ -O3 -march=native -std=c++17 and run single-threaded as scan_mc 2000. It generated fresh independent isotropic axes with replacement for each repetition and exactly enumerated the pairwise cap-boundary candidates. Output is scan_mc_2000.jsonl; elapsed time was 6.08 seconds. Results: n=64, 223/2000 scans with max>=25 (0.1115; CP95 [0.0980328,0.126118]); n=141, 265/2000 with max>=46 (0.1325; CP95 [0.117938,0.148148]). Seeds are 4766601 and 4766602.

## 2027-01-01T13:43:40–13:43:42 UTC · Latitude-preserving conditional rotation

conditional_longitude.py was rewritten to standard-library Python and executed at local file time 21:43:40–21:43:41 (+08). It keeps each observed projective absolute pole latitude |b|, randomizes each longitude independently, and tests the fixed original direction. The exact Poisson-binomial tail for K>=32 is 0.7938496114342094; the 2,000-draw check with seed 4766603 has 1,576 exceedances (0.788; CP95 [0.769421,0.805730]). This is an auxiliary longitude-exchangeability null, not a full selection-function model.

## 2027-01-01T13:44–13:45 UTC · Documentation correction and remaining checks

README.md and derivation.md were edited at local file times 21:44 (+08) to replace machine-specific public replay commands with python3-relative commands, to document the actual 2508.05733 pole-track/HEALPix/Bernoulli method and the distinct contribution here, and to state the latitude-preserving null and C++ calibration. The old prefilled draft remains under work/ for provenance. No claim is made for any action not evidenced above. The next checks are public-path scan, issue-field order, check_output transcript, clean replay and Git commit.

## 2027-01-01T13:49:42–13:50:38 UTC · Final transcript and clean-directory replay

scan_mc_summary.json and check_output.txt have local file times 21:49:42 and 21:49:53 (+08). A fresh standalone copy of submission/ was made under work/clean_replay/ and replayed with python3 relative paths; the independent scan again returned maxima 25 and 46. The clean C++ 20-repetition smoke run returned the expected seeds and scan histograms. The full final 2,000-repetition calibration remains in submission/verification/scan_mc_2000.jsonl and scan_mc_summary.json. No external parent path was needed by the clean copy.

## 2027-01-01T13:47:36–13:48:09 UTC · Generic python3 final replay

After replacing public commands with relative python3 commands, the deterministic replay was run with python3 submission/reproduce.py --mc64 0 --mc141 0 --uncertainty-draws 2000. The command-generated start/end stamps are 13:47:36Z and 13:48:09Z. It reproduced the 20/64, 32/141, 25 and 46 results and the 18.979/33.511 propagation sums. The tracked check_output transcript contains this sanitized output with the absolute path removed.

## 2027-01-01T13:53:31–13:54:35 UTC · Alias normalization and final commit

The three TeX escape names in baseline_streams.csv were normalized to Fjorm, Gjoll and Svol without changing any numeric field. results.json was regenerated with the same 2,000 uncertainty draws, check_output was refreshed, and the final reproducible package was amended at commit ffc7010a6c9b8bb34ea3e5daa90b43604ff1d76c. Original raw CSV, source extraction, galstreams checkout, failed experiments and clean replay remain under the untracked work files in PC-4766.

## 2027-01-01T13:55:47–13:56:32 UTC · Final alias cleanup

The baseline CSV was rewritten through the CSV parser so the three TeX escape labels are exactly Fjorm, Gjoll and Svol; numeric fields are unchanged. The generic python3 replay was rerun with 2,000 uncertainty draws, check_output was refreshed, and the package was amended at commit e686113be4c8b37f0d3128e5a22f128e518aafd2. This is the final tracked state.

## 2027-01-01T14:35–14:40 UTC · Latest Astropy geometry audit

The independent audit first recorded that system and Swift environments cannot import astropy; the command log is in submission/verification/astropy_coordinate_audit.command_log. It then ran astropy_coordinate_audit.py with the pinned local galstreams checkout. Latest-frame rotation gives baseline fixed/scan 20/25 and current fixed/scan 32/47; the simplified current scan is 46. The audit also compared all 141 ECSV summary poles against midpoint adjacent-track cross products (median 0.133120 degrees, maximum 42.749213 degrees, 14 above 5 degrees). No Astropy package was claimed to have executed locally.

## 2027-01-01T14:48:41–14:48:42 UTC · Original archive rebuild

Ran from PC-4766 with relative paths: python3 submission/rebuild_inputs.py --galstreams-zip ../research/submission-refresh/round12/sources/galstreams.zip --riley-source ../research/submission-refresh/round12/sources/2001.11564.source --out work/rebuild_check. The command validated both fixed SHA256 values, extracted only whitelisted files, found 35+28+Sagittarius, 217/141/141 master counts and wrote audit.json. Rebuilt baseline and current CSVs matched submission/data field-by-field after excluding source metadata fields. The deliberate bad-archive run is retained in work/rebuild_bad_sha.stdout and records the expected SHA mismatch.

## 2027-01-01T14:53:40–14:55:02 UTC · Compatibility replay

Ran python3 replay4766.py --revision pre-final. The local compatibility entry point reran deterministic results, independent scans, bound checks, conditional longitude, the C++ 2000-repetition histogram and the Astropy geometry audit; it reported deterministic_results=true, simplified scan [25,46], Astropy geometry [25,47], cxx_reps=2000 and conditional_replay=true.

## 2027-01-01T14:55:29 UTC · Full final check transcript

check_output.txt was regenerated with the compatibility replay, Astropy command log/output, corrected threshold-47 interval, archive rebuild output, field comparison and SHA-failure record. All public tracked files are relative-path materials; raw archives and local replay directories remain in PC-4766/work or the external round-12 source cache and are not published.

## 2027-01-01T15:34:34+00:00 · Coordinator review of the fixed-pole convention

Earlier commit 9cd571e applied the Sagittarius exception only to the original sample in the coordinate audit. The primary census now uses its Law2010 entry under all three solar geometries. Ran `python3 -B submission/verification/astropy_coordinate_audit.py --galstreams-root work_galstreams/galstreams-6a304c05bea7f774390a11082ea127719e99b70a/galstreams` and saved both stdout and JSON. Explicitly recomputing the census endpoints for this one stream gives fixed counts 32,32 and maxima 46,47, also obtained with the published pole. Retained the 141-track diagnostic. Removed an unsupported inference about rounding in Section 3.5 and shortened the draft. The compatibility replay writes its audit to a temporary directory, checks it against the recorded summaries and uses the system temporary directory for compilation. The initial clean-export report at 15:11:58 UTC and its streams are retained separately.

## 2027-01-01T17:27:27–17:28:07 UTC · Group and input audit

Checked the locally opened PDF and text of arXiv 2508.05733, §2 p. 3. The file identifies itself as v2, correcting the earlier v1 label. The author choices are AAU-AliqaUma, Cetus, Jhelum-a. Verified both AAU names, all three Cetus names and both Jhelum names against the pinned 141-name CSV. Used the existing disk mask and the existing fixed Sagittarius convention. The PDF and CSV SHA-256 values are in the source audit and data description.

## 2027-01-01T17:28:27–17:29:08 UTC · Fixed-direction representative enumeration

Python 3.10.12, standard library only. Ran `python3 -B submission/verification/representative_sensitivity.py > submission/verification/representative_sensitivity.json`. All 12 choices and the three-group mean control have 29/134 hits for both endpoint geometries. Neither Jhelum member can reach the target cap at its observed latitude. Recorded individual projections, probability ranges and the 138-axis unmerged controls. The 26/134 earlier co-ancestry control uses a different list of groups.

## 2027-01-01T17:30:04–17:30:24 UTC · Independent checks

Ran `python3 -B submission/verification/check_representatives.py`. Both the stored report and a regenerated copy passed the independent chord rotation, northern-cap arc, 48-digit decimal accumulation and extremal-probability checks. Extracted the shared longitude helper and ran `python3 -B submission/verification/conditional_longitude.py` in a temporary copy. The original 141-name output matched byte-for-byte including 2,000 randomized draws with seed 4766603.

## 2027-01-01T17:30:58–17:33:25 UTC · Integration and failure record

An initial documentation patch missed the old README context. Re-read the affected lines and applied the corrected text. Added the representative checker to replay4766.py. Parsed the five Python sources with ast.parse. Ran the checker again in a clean temporary directory containing only the six necessary files. The clean run passed. Deliberately increasing one stored rotated conditional tail by 0.01 in that copy produced the expected ValueError for the conditional tail. The full pre-existing replay is scheduled separately by the coordinator.
