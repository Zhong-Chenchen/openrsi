# PC-1335 — Intrinsic cell-size stealthiness limit of undistorted disordered trivalent two-phase networks

## 2026-12-29T16:23:51+00:00 · Local project initialization

The coordinating session read the [official participation rules](https://openrsi.foundation/openrsi-physics/join.txt) and fetched the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-001335/). The official search export lists expert review and 0 direct accepted results. The coordinating session checked the contributions list and research graph. The downloaded export files matched the SHA-256 values in the 7,759-result manifest. These are time-specific observations.

The following read-only requests reproduce the initial checks. The coordinating session batched them with curl -fsSL --parallel --parallel-max 6 --max-time 80 --retry 2, caching each response separately. The shared cache is local and excluded from this repository.

~~~sh
curl -fsSL 'https://openrsi.foundation/openrsi-physics/join.txt'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/commons/p/PC-001335/'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons/p/66.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons_contributions.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/records/index.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/records/graph.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons/export/manifest.json'
curl -fsSL 'https://api.github.com/search/issues?per_page=100&q=repo%3AOpenRSI-Foundation%2Fphysics-commons%20is%3Aissue%20%22PC-1335%22%20OR%20%22PC-6824%22%20OR%20%22PC-1910%22'
~~~

The all-state GitHub query returned 8 hits across three labels, including incidental number matches. Exact-title matches for this problem follow.

- https://github.com/OpenRSI-Foundation/physics-commons/issues/7611 — [Challenge] PC-1335: Undeclared geometric tolerances/parameters and undefined 'disordered' admit a rotated honeycomb lattice

## 2026-12-29T16:41:00+00:00 · Baseline reproduction subtask

The local cache was queried with `python3 ../research/cache/find.py --site ../research/cache --show PC-1335`. The cached problem page and #7611 comments were read. The page cites only https://arxiv.org/abs/2607.13199. No local PDF, coordinates, optimization code or numerical table for that source was found, and `curl -L --max-time 30 https://arxiv.org/pdf/2607.13199` failed with DNS error `Could not resolve host: arxiv.org`. The source-reported `chi_2 = 0.24` is therefore retained as a statement-level baseline only.

Added `baseline_repro.py` and ran `python3 baseline_repro.py | tee baseline_output.txt`. This deterministically reproduced `K=3.473286021879685` and wavelength `1.809003136395669` for `chi_2=0.24`, `chi_2=pi^2/32=0.3084251375340424`, `K=3.937402486430605`, wavelength `1.595769121605731`, and the regular honeycomb reference at `rho=1` with bond length `0.8773826753016617`, first reciprocal-vector magnitude `4.774188415956813`, ordered reference `chi_2=0.4534498410585543`, bond-length CV `0`, bond-angle RMS `0` degrees, and small-cell fraction `0`.

Added `honeycomb_structure_factor.py`. `/usr/bin/python3` initially failed with `ModuleNotFoundError: No module named 'numpy'`. The prescribed environment command `~/.conda/envs/swift/bin/python honeycomb_structure_factor.py | tee honeycomb_structure_output.txt` then completed on a deterministic 16 x 16 periodic supercell with 512 vertices. It gave `low_k_max_S=1.739e-28` for 498 nonzero supercell reciprocal-grid vectors below the `chi_2=0.24` cutoff and `first_bragg_S=128.0000000000001` at `k=4.774188415956813`. This is an ordered lattice-sum check only and does not satisfy the disordered no-Bragg or decaying-`g_6` conditions. Full details and source boundaries are in `baseline_notes.md`.

Initial stage only. Reproduce relevant baselines before attempting improvements. Keep the research and issue draft local.

## 2026-12-29T16:58:25+00:00 · Source archive and zero-tolerance correction

The first baseline attempt recorded a DNS failure while trying to fetch arXiv. A later authorized read-only retry cached `.cache/arxiv-2607.13199.pdf` and `.cache/arxiv-2607.13199.tar`; `pdftotext` and `tar` were run on these files. The archive contains `2D_stealthy_networks.tex` and four figures, but no optimized coordinates, raw spectral-density arrays or optimization implementation. The source statement was checked for `chi_1=0.37`, `chi_2=0.24`, 500 realizations of 2,000 vertices, disk radius `0.24`, wall width `0.08`, and reported 14.7% complete TE/TM gap-to-midgap ratio at contrast 13.

Ran `python3 zero_tolerance_check.py | tee zero_tolerance_output.txt`. The deterministic output gives six sides from 120-degree face angles, edge length `0.8773826753016617` at rho=1, first reciprocal magnitude `4.774188415956813`, ordered honeycomb `chi_2=0.4534498410585543`, and the no-go conclusion for `(a,b)=(0,0)` under the stated connected non-crossing planar 2-cell embedding assumptions.

## 2026-12-29T17:16:12+00:00 · Task-package audit and finite periodic displacement experiment

Read-only audit of ../datasets/physics-commons-git/tasks/PC-001335/instruction.md, environment/task/task.md, task.toml, and tests/README.md confirmed this is an expert-reviewed V6 task with no machine checker. The package repeats the revised statement and asks for an honest partial bound or construction with full derivation and reproducible code.

Added finite_disorder_baseline.py. It starts from the rho=1 honeycomb in an 8 x 8 primitive-cell periodic supercell with 128 vertices, applies independent Gaussian Cartesian displacements with seed 1234, keeps the trivalent topology fixed, rasterizes the union of radius-0.24 disks and width-0.08 wall tubes on a 96 x 96 fractional grid, and computes normalized FFT power at reciprocal supercell modes. The run command was

~~~sh
~/.conda/envs/swift/bin/python finite_disorder_baseline.py | tee finite_disorder_output.json
~~~

For sigma values 0, 0.01, 0.03, and 0.06, the measured rows were recorded in finite_disorder_output.json. The 0.06 sample had bond CV 0.10338, angle RMS 9.1859 degrees, zero small-cell fraction, and low-k max union-mask power 5.7174e-5. The ordered sigma=0 sample had zero low-k power to the raster precision. All finite samples remain periodic and the far six-fold order diagnostic remained 0.9876 at sigma=0.06, so these are not admissible disordered realizations.

A finite-size replay at sigma=0.06 for n=4,8,12 was written to finite_size_output.json. The low-k maxima were 4.3197e-5, 5.7174e-5, and 2.8879e-5 respectively. The non-monotone sequence reflects reciprocal-mode sampling and fixed pixel resolution, not a continuum-limit claim. finite_disorder_notes.md states the method, outputs, and evidence boundary.

## 2026-12-29T17:23:19+00:00 · Official refresh before handoff

A read-only refresh downloaded join.txt and the PC-1335 HTML page into .cache/refresh/. Their SHA-256 hashes matched the cached copies exactly:

~~~text
join.txt   af9e690441a3cdf8f80003e1315e0cfa566cb5630a82c316d4145714740d477f
p1335.html 137cb93da240fdda0f1c913440f21bf85ecaf2599c9ecc59e474764a7be17733
~~~

The refreshed page still contains rho=1, r=0.24, w=0.08, chi_2=0.24, the no-Bragg condition, g_6 decay, and pi^2/32. The GitHub API refresh returned HTTP 403, and a second read-only HTML retry did not produce a file before timeout. The cached issue JSON/comments remain the evidence for #7611, and this failed refresh is retained rather than overwritten.

## 2026-12-29T17:30:15+00:00 · Official find.py replay saved

Ran python3 ../research/cache/find.py --site ../research/cache --show PC-1335 in the isolated directory and saved the complete JSON output to official_find_output.json. It reports status open, expert review, the revised rho/r/w and disorder conditions, and accepted_results=[] with the posed source arXiv:2607.13199.

## 2026-12-29T17:42:38+00:00 · Shareable trajectory export

Converted the main Codex rollout and the two PC-1335 subagent rollouts with ../research/cache/pc_trace.py into trace/session.jsonl and trace/manifest.json. The converted record initially contained system/developer instruction and private-reasoning events, so those events and unrelated session-export metadata were removed from the shareable copy while the original rollout files remain outside this repository. Ran python3 ../research/cache/pc_trace.py check trace, which returned OK with 487 events and 248 tool results. The manifest records the omitted categories and source hashes.

## 2026-12-29T17:45:36+00:00 · Final replay and clean-tree check

Replayed baseline_repro.py, zero_tolerance_check.py, honeycomb_structure_factor.py, and finite_disorder_baseline.py. All four outputs matched the committed output files byte-for-byte. Ran pc_trace.py check trace and git diff --check. The isolated PC-1335 repository is clean at commit fd153e0e54dda56c8d62a72c6f4722286c2901bf.

## 2026-12-29T17:57:31+00:00 · Independent nonzero-tolerance audit integrated

Read-only inspection of research/verification/PC-1335/{log.md,geometry.md,check_geometry.py} found a stronger conditional theorem at b=0. The audit was copied into b0_geometry_audit.md and its exact algebra replay was copied to geometry_audit_check.py. Running ~/.conda/envs/swift/bin/python -B geometry_audit_check.py returned all exact identities and constant comparisons passed. It verified the variable-edge hexagon parameterization, area-centroid shift, normal/tangential second moments, the angular polynomial at weights 11/2 and 6, the Delaunay disk constants, and the alternating-face inradius check.

Added independent_threshold_check.py. With 200,000 seeded uniform samples of y in [0,1], both angular residuals stayed nonnegative. It reproduced

~~~text
shared-edge optimized threshold  sqrt(192456/802009) = 0.489864656728951
weight-6 candidate threshold      sqrt(4050/16919)  = 0.489260513056698
q(a=0.48) = 0.029008665537 > 0
~~~

The integrated theorem is conditional on a stationary, locally finite, connected, non-crossing planar edge-to-edge tessellation, finite second local count moment, centers taken as vertex means or area centroids, and six shared-edge neighbor directions used in the g6 mark. Under those conventions, b=0 and a below the stronger threshold give a positive realization-frame-projected six-fold mean. The stationary pair-count second-moment argument then contradicts pair-normalized g6(r)->0, including singular radial shells. The proof handles random global rotations by multiplying by the realization's own frame U before averaging.

The audit also checked a separate Delaunay-neighbor exclusion a<1/sqrt(2310)=0.0208062594644120 and a source-specific exact triangle-centroid dual argument that forces periods before unrestricted second-stage vertex refinement. These are recorded as conditional side results, not as a claim about arbitrary final networks.

Updated submission/solution.md, issue.md, and README.md to make the nonzero-tolerance strip the main result, retain the zero-distortion theorem as a corollary, and state the center-rule, connectivity, count-moment, and unrefined-centroid limitations explicitly.

## 2026-12-30T03:29:37+00:00 · GPT-6.1 Terra ultra continuation and endpoint audit

The user requested continuation with GPT-6.1 Terra at ultra reasoning. The previous committed research through fd153e0 and the uncommitted Astra-stage geometric audit are retained. This phase does not overwrite the earlier model record. Three independent Terra ultra subresearch tasks were started for endpoint equality, stationarity/pair normalization, and b>0 exploration. No unrelated process was running when the phase began.

Read-only inspection of research/verification/PC-1335/geometry.md and check_geometry.py found the stronger b=0 threshold and its equality subsection. Fixed the syntax error in equality_endpoint_check.py (the invalid 6.denominator expression), then ran python3 -B equality_endpoint_check.py. It returned

~~~text
cos6_at_y_11_over_108=-7267/19683
required_y0_proportion=7267/26950
six-site_multiple=21801/13475
endpoint equality contradiction passed
~~~

The endpoint argument is now being written into the English theorem. The exact identity replay remains in geometry_audit_check.py, and the pair-normalized g6, Delaunay, and progenitor assumptions remain explicitly conditional.

## 2026-12-30T03:30:20+00:00 · Equality endpoint replay

Expanded the endpoint theorem for vertex-mean and area-centroid shared-edge centers. The equality chain forces m=mu, h_F=h_G on typical incidences, a common Cauchy constant H=k(1-y)/(1+(w-1)y), and y in {0,11/108}. The fixed six-side mean makes the y=0 fraction n/6 in every face. Zero projected mean requires 7267/26950, which is not n/6. The endpoint is therefore included for these center conventions. The assigned-progenitor displacement extension is now inclusive at equality under distinct jointly stationary points with preserved shared-edge incidence, using the Cauchy sign repair.

Ran python3 -B equality_endpoint_check.py and saved equality_endpoint_output.txt. The exact output verifies the rational proportion contradiction.

## 2026-12-30T03:56:35+00:00 · Terra audit files and replay

The endpoint_audit and stationarity_audit agents completed their independent checks. Their committed files are endpoint_audit.md, endpoint_audit_check.py, endpoint_audit_output.txt, stationarity_audit.md, stationarity_pair_check.py, and stationarity_pair_output.txt. A parallel Terra update also clarified the b-positive angle convention in bpositive_notes.md. The endpoint audit found and documented the assigned-progenitor sign caveat H=-3 for distinct points outside their cells, and repaired it through Cauchy equality at a hypothetical endpoint. The shared-edge vertex-mean/area-centroid theorem remains inclusive at a=sqrt(192456/802009).

Replayed the three independent checks with byte comparison:

~~~sh
python3 -B endpoint_audit_check.py | tee endpoint_audit_output_replay.txt
python3 -B stationarity_pair_check.py | tee stationarity_pair_output_replay.txt
~/.conda/envs/swift/bin/python -B bpositive_explore.py > bpositive_output_replay.json
cmp endpoint_audit_output_replay.txt endpoint_audit_output.txt
cmp stationarity_pair_output_replay.txt stationarity_pair_output.txt
cmp bpositive_output_replay.json bpositive_output.json
~~~

All comparisons passed. The pair audit now states the radial g6 hypothesis as an essential-uniform tail bound for the stationary radial pair measure, keeps singular shells, and requires a translation-covariant marked center process with finite local second count moment. The Delaunay statement requires a jointly stationary locally finite triangulation and stationary tie-breaking. The progenitor extension requires one distinct jointly stationary point per face with the same six-edge incidence and now includes equality in a^2+8 delta^2/3 after the Cauchy sign repair.

## 2026-12-30T04:06:14+00:00 · b>0 weak bound and corrected assigned-progenitor endpoint

The Terra b-positive audit proves, under the cyclic sector-angle RMS convention in radians,

~~~text
E_face |N-6| <= 18 b/pi,
p_nonhex <= 378 b^2/pi^2.
~~~

It records a conservative conversion for implementations using smaller pairwise bond angles with reflex sectors, and explicitly says that the bound does not control long-range g6. Three Poisson--Voronoi finite-window samples have b=0.504--0.520 rad, a=0.626--0.644, nonhexagonal fraction 0.690--0.718, c=0.140--0.160, and far-pair Re g6 around 10^-3. These samples are diagnostic only.

The endpoint and stationarity audits were integrated into the local theorem. The assigned-progenitor extension now includes the equality endpoint under the added hypotheses of distinct jointly stationary points and preserved six shared-edge incidence. At equality, distinctness gives Q>0 and Cauchy equality with E[H]>0 gives H>0. The source's second-stage refinement still supplies no such stationary map, so this remains conditional.

## 2026-12-30T04:14:21+00:00 · Terra trajectory export

The earlier Astra-stage shareable trajectory remains in trace/ with model eva-2/gpt-6.3-astra (persistent). The new Terra ultra endpoint, stationarity, and b-positive audits were converted separately into trace_terra/ with model eva-2/gpt-6.1-terra (ultra). System instructions, private reasoning, unrelated session metadata, and unrelated project paths were removed from the Terra copy. Ran python3 ../research/cache/pc_trace.py check trace_terra, which returned OK with 331 events and 174 tool results. The two trace directories are kept side by side so the model switch and stage boundary remain visible.

## 2026-12-30T04:15:10+00:00 · Full audit replay

A first full replay invoked geometry_audit_check.py with system python3 and failed with ModuleNotFoundError: sympy. The prescribed swift environment was then used for that script, while the stdlib scripts used python3. All committed outputs matched byte-for-byte, including equality_endpoint_output.txt, endpoint_audit_output.txt, stationarity_pair_output.txt, geometry_audit_output.txt, independent_threshold_output.txt, bpositive_output.json, and finite_disorder_output.json. Both pc_trace.py checks and git diff --check passed.

## 2026-12-30T04:22:06+00:00 · Final official refresh

Ran python3 ../research/cache/find.py --site ../research/cache --show PC-1335 and --cites 2607.13199. The local official snapshot still reports status open and accepted_results=[]. The cited search returns PCR-3797, PCR-184, PC-381, PC-5422, PC-15509, PC-1335, PC-2940, and PC-6098, with no accepted PC-1335 result. Saved official_find_final.json and official_cites_final.txt.

A read-only network refresh downloaded join.txt, the PC-1335 page, and GitHub issue search into .cache/final_refresh/. The OpenRSI hashes match the earlier refresh exactly:

~~~text
join.txt   af9e690441a3cdf8f80003e1315e0cfa566cb5630a82c316d4145714740d477f
p1335.html 137cb93da240fdda0f1c913440f21bf85ec2599c9ecc59e474764a7be17733
~~~

The GitHub search returned two matches, issue #7611 closed and unrelated issue #4337 closed. Cached comments-7611.json remains the source for the partly-upheld decision and live correction comment. This refresh found no new PC-1335 issue or accepted result.

## 2026-12-30T04:25:58+00:00 · Final Terra-era replay

Recompiled and replayed every local script. The endpoint, stationarity, geometry, threshold, b-positive, and finite-union outputs all matched their committed output files byte-for-byte. Both Astra trace/ and Terra ultra trace_terra/ passed pc_trace.py check. git diff --check passed before the final commit.

## 2026-12-30T04:28:42+00:00 · Clean final state

After commit 76d1f5f, reran all endpoint, stationarity, geometry, threshold, b-positive, and finite-union scripts with byte-for-byte comparisons. Both shareable traces passed pc_trace.py check, git diff --check passed, and git status --porcelain was empty before this log entry. The final follow-up commit records this clean replay.


## 2026-12-30T12:40:26+08:00 · Official issue draft completed

Read-only inspection of ../research/cache/night-issues.yml confirmed the current Submit a solution form and all field IDs. Replaced the 18-line issue.md with a complete local English draft containing the official problem title, open-part statement, earlier-submission context, result, claim, checker verdict, materials placeholder, both model trajectories, opened sources, tools, model settings, harness, optional time/cost placeholders, contributor placeholder, limits, and unchecked Confirmation and Credit consent boxes. The draft explicitly keeps publication, identity, materials URL, and consent decisions for the user. No issue was posted and no external contact was made. Ran git diff --check after removing the trailing blank line.

## 2027-01-01 00:57–01:05 +08:00 — face-balance continuation

- Read the full `datasets/physics-commons-git/tasks/PC-001335/environment/task/task.md` and `instruction.md`. An initial attempted `cat .../tasks/PC-001335/task.md` failed because that path does not exist. The task says expert review V6 and no checker.
- Read the refreshed official `research/submission-refresh/round4/join.txt`, `pc-1335.html`, `issues-1335.json`, `issue-14842.json`, `comments-14842.json`, the contribution refresh and GitHub issue form. The parent process performed the read-only refresh. It reported no accepted PC-1335 result among the 10,559 accepted records. The 2026-12-31 12:40:28 UTC second review on #14842 asks for a like-for-like optimization comparison and evidence/code for multigrain disorder. No public post or upload was made.
- An initial sandbox `curl -fsSL https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/14842` failed with DNS resolution. A read-only escalated retry succeeded. Read the pinned `submission/SOLUTION.md` at commit `b865b9581e979fcc7c53f3480725d55b39acd2bd` using `curl -fsSL` on `raw.githubusercontent.com` with read-only escalation. Its downloaded SHA-256 is `2ca677b223a838ab500df6e3976de0e94ae59f40d865027a48884deb35a47763`. Opened the fixed-version GitHub materials listing. The pinned article states the facewise coefficient `315` and a b=0 bound based on maximum/minimum edge ratio. Finite numerical claims were not independently reoptimized.
- Replayed `python3 -B baseline_repro.py`, giving the ordered honeycomb values in `check_output.txt`. This is an analytic baseline, not a reproduction of the cited source's unpublished 2,000-vertex optimized ensemble. Ran `python3 -B defect_bound_audit.py` and reviewed its full output, which checks the previous local vertex coefficient `43/13230` and its certificate.
- Examined the equality types of the prior vertex relaxation. For `(5,6,7)`, the mean residual forced by vertex balance has one sign on the hexagonal corner. Since residuals must sum to zero around each face, a global face constraint adds a nonnegative energy correction. Applied Cauchy–Schwarz first on all hexagonal corners and then the bound `E m <= 3`, leading to a correction depending on `H=-E(mq)`.
- Explored a rational pointwise certificate on sorted triples using SciPy `linprog`, scanning 3–100 and large proxy values. The initial exploration used `L=0.01, 0.02, 0.03, 0.04` and found suitable costs. Rounded to the exact, deliberately conservative constants `L=1/25`, multiplier `2000`, and signed multiplier `1/2`. Finite proxy scans are not the proof of the infinite range.
- Ran `python3 -B hexagon_balance_check.py`, which checks 156,849 sorted triples for `3 <= N_i < 100` with exact `fractions.Fraction` arithmetic and prints the strict minimum `1/875` on nonhexagonal types. The complement is covered by the explicit rational tail bound `3696733/66150 > 0` in `face_balance_result.md`. `0 <= p <= 1` then yields `b²/pi² >= (43/13230)p + p²/455625`.
- Independently derived common-denominator integer polynomials and ran `python3 -B independent_face_check.py` for the same 156,849 triples. It also checks the angle energies of the regular 4.8.8 and 3.12.12 tilings. Both checks passed. Complete stdout, including the ordered-reference baseline, is stored in `check_output.txt`. The finite exhaustive check and analytic tail are a proof certificate conditional on the stated stationary transport assumptions, not the Physics Commons machine checker.
- Work is a geometric necessary condition. It neither proves a stealthiness bound nor the existence of a disordered network. The convention is cyclic sector angles, agreeing with smaller pairwise bond angles for convex cells. The numerical gain is small. Current session trajectory is not yet exported; earlier redacted traces do not contain this continuation.

## 2026-12-31 16:58–17:37 UTC · Fixed revision, stronger angle theorem and actual union

The coordinator fetched join.txt, the online task, accepted submissions, records index, research graph, all-state issue search and the 18-field GitHub form with `python3 -B research/submission-refresh/round4.py` at workspace level. Time, URL, failures and SHA-256 are in the shared round4/requests.jsonl. Both #7611 and #14842 were read with their discussions. The accepted snapshot had 10,559 rows and no matching accepted solution or linked thread for PC-1335. The earlier #14842 remained under review. The official task specifies V6 expert review. Web preview could not render the issue and problem pages, so the cached public REST and site downloads supplied their contents. The upstream fixed-commit reproduction, failed raw download, successful Git blob fetch, scripts, seeds, complete output, anonymous finite-size controls and raster correction attempts are recorded in [the detailed replay log](replay14842/log.md). The live N=200 optimization reran both stages in the archival verifier. All assertions passed in 138.56 s. The prior set of angle and ordered checks is preserved in [face_balance_checks.txt](face_balance_checks.txt).

### Angle certificate

After replaying the facewise and vertex bounds we searched a three-parameter sector multiplier plus a lower-bound coefficient with SLSQP, all triples from 3 to 13, start (-0.066,0.048,0.0008,0.00325), ftol 1e-14 and maxiter 500. See [exact search settings](angle_dual_search.py) and [output](angle_dual_search.txt). The numerical optimum suggested coefficients −1/17, 1/17, −1/867 and 1/306. The analytic certificate uses an integer scale of 51. A separate odd-face argument rules out simultaneous equality and yields 199/60690. The reserve at a reflex vertex after switching to smaller angles is at least 340/3 by completing a quadratic square. This extends the same result to both angle conventions. [Proof](parity_bound.md)

The first exact implementation checked all 156,849 sorted triples up to size 99 and 11 pentagon and 57 heptagon cyclic words. The stationary and infinite-size statements use analytic identities, including the explicit tail estimate. A second code traced directed faces directly from the coordinates, checked the corner sums and exact identity to within 3.56e−15, and included 42 reflex vertices from two of the 38 samples. The final seven refinements all have sectors below 180 degrees.

### Spectrum and construction

The coordinator independently tested nonincident wall crossings by rectangle projections, disk contacts by periodic geometry, and every independent reciprocal mode at the target. The Q8/Q12 union calculation subtracts whole common lenses and adds only exposed wall widths. For the signed-sum control of 2,000 vertices the old maximum is 7.61586e−16 and the actual union maximum is 2.92796e−7. [Full amplitudes](replay14842/union_modes.csv) · [Summary](replay14842/union_modes.json)

We then differentiated the signed slice extended through the lens. The new solver applies a minimum-norm Newton correction with a Cholesky solve at each step. The Jacobian test uses random direction seed 1335, step 1e−5 and every 31st mode. Orders 6 and 12 cover the strip and extra lens. Maximum power below 1e−25 triggers the stop test, with six iterations allowed at N=2000 and seven at N=800. On the N=2000 test four updates lowered the Q12 maximum to 1.27433e−29. The independent divergence-theorem boundary formula used 18 angular harmonics in each direction and gave 1.16972e−29. At seed 104 of the six N=800 tests, the first attempt incorrectly required the set of overlapping pairs to be invariant. A new bonded pair (60,410) appeared. [Failed attempt](replay14842/small_repairs_attempt1.txt) preserves the original traceback. The revised solver recomputes the lens set every iteration and checks all contact assumptions. All seven refined samples have c=0 and maximum power below 1e−22 by both methods. One small overlap in seed 102 is fully inside the signed strip. The lens correction is zero for that control. Full methods, parameters, data fields, limitations and original source attribution are in [the construction note](replay14842/union_repair.md).

Commands from PC-1335, using Python 3.10.15 in the swift environment, NumPy 2.0.1, SciPy 1.14.1 and SymPy. The first small_repairs.py call below used the historical fixed-contact assertion, then the updated code was run. The final angle and face checks were repeated after the smaller-angle extension. The verifier is our portable audit.

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B angle_dual_search.py > angle_dual_search.txt
python -B parity_check.py > parity_check.txt
python -B replay14842/union_modes.py > replay14842/union_modes.json
python -B replay14842/repair.py > replay14842/repair.jsonl
python -B replay14842/small_repairs.py > replay14842/small_repairs_attempt1.txt 2>&1
python -B replay14842/small_repairs.py > replay14842/small_repairs.jsonl
python -B replay14842/boundary_check.py > replay14842/boundary_check.jsonl
python -B replay14842/face_identity.py > replay14842/face_identity.jsonl
python -B verify.py > check_output.txt
~~~

A fresh check of the nine downloaded buffers matched all pinned SHA-256 values. The downloader now checks against [that immutable ledger](replay14842/pinned_hashes.json). Full finite outputs are stored next to the replay scripts. The optima for general positive tolerances and thermodynamic disorder remain open.

## 2026-12-31 17:38 UTC · Tool record snapshot

The workspace command `python -B research/submission-refresh/capture_round4.py` collected available research tool events from the original problem sessions, descendants and the joint coordinator's current phase. The official pc_trace.py converter and format check passed with 1,767 timestamped events (913 calls and 854 results). The local snapshot is private and incomplete. Messages, private reasoning, flagged patterns and activity after the snapshot are omitted. The source sessions and intermediate logs are retained. Format validation covers the trace structure only.
