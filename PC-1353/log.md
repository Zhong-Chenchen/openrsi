# PC-1353 — Mobility enhancement near pinned sites in a dipolar colloidal crystal

## 2026-12-29T16:23:52+00:00 · Local project initialization

The coordinating session read the [official participation rules](https://openrsi.foundation/openrsi-physics/join.txt) and fetched the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-001353/). The official search export lists expert review and 0 direct accepted results. The coordinating session checked the contributions list and research graph. The downloaded export files matched the SHA-256 values in the 7,759-result manifest. These are time-specific observations.

The following read-only requests reproduce the initial checks. The coordinating session batched them with curl -fsSL --parallel --parallel-max 6 --max-time 80 --retry 2, caching each response separately. The shared cache is local and excluded from this repository.

~~~sh
curl -fsSL 'https://openrsi.foundation/openrsi-physics/join.txt'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/commons/p/PC-001353/'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons/p/67.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons_contributions.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/records/index.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/records/graph.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons/export/manifest.json'
curl -fsSL 'https://api.github.com/search/issues?per_page=100&q=repo%3AOpenRSI-Foundation%2Fphysics-commons%20is%3Aissue%20%22PC-6727%22%20OR%20%22PC-1641%22%20OR%20%22PC-1353%22'
~~~

The all-state GitHub query returned 8 hits across three labels, including incidental number matches. Exact-title matches for this problem follow.

No exact problem label in the returned issue titles. Check again by subject and before submission.

Initial stage only. Reproduce relevant baselines before attempting improvements. Keep the research and issue draft local.

## 2026-12-29T16:27:03Z–16:37:08Z · Source and protocol audit

Local calendar date of access is 2026-12-30 (Asia/Shanghai). Times below are UTC. Started at f9fbe99. Working directory is the stand-alone PC-1353 repository. The user specified this problem and a local-only investigation. Original third-party files, including PDFs, extracted figures, queries and private working traces, stay under ignored .private/. All source URLs and file digests for the primary paper set appear in [sources.tsv](sources.tsv). They can be fetched using curl -q -fsSL -o .private/sources/NAME URL. The first sandboxed HTTPS query failed DNS resolution. Read-only network access then returned HTTP 200 for the rules, problem and all six primary sources. The official join.txt and PC page matched the cached bytes. The [live solution form](https://raw.githubusercontent.com/OpenRSI-Foundation/physics-commons/main/.github/ISSUE_TEMPLATE/submit-solution.yml) matched night-issues.yml, SHA-256 db9c9f6c4af908317c5f1172b3a8c8580baae65bc60838bf3cb6c22eec306a6f. [Official problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-001353/) and [shard 67](https://openrsi.foundation/openrsi-physics/data/commons/p/67.json) give open, E2, expert, no files link or named verifier. Two anonymous requests for the [dataset tree](https://huggingface.co/api/datasets/OpenPhysics-Bench/physics-commons-tasks/tree/main/tasks/PC-001353) timed out. No gated access used.

Commands from the working directory, using the read-only local mirror (find.py SHA-256 9fa14a05ab6152068584cf00e37884045a7b15c5f26be3cd7023dfb97cc65bdd).

~~~sh
python3 ../research/cache/find.py --site ../research/cache --show PC-1353
python3 ../research/cache/find.py --site ../research/cache --cites PC-1353
python3 ../research/cache/find.py --site ../research/cache --cites arXiv:1305.3787
python3 ../research/cache/find.py --site ../research/cache --cites 10.1103/PhysRevLett.111.098301
python3 ../research/cache/find.py --site ../research/cache --cites 10.1103/PhysRevE.88.062305
python3 ../research/cache/find.py --site ../research/cache --kind result -n 8 "quenched pinning dislocation pairs colloidal crystal mobility"
python3 ../research/cache/find.py --site ../research/cache --kind problem -n 10 "pinned colloidal monolayer dislocation hexatic melting"
~~~

The first two citation searches matched only PC-1353, both DOI searches returned zero. Also used --show on PC-1352, PC-1354, PC-1355, PC-15717 and PCR-12066. PC-15717 was missing local shard 785, obtained from the [official server](https://openrsi.foundation/openrsi-physics/data/commons/p/785.json). A direct JSON lookup initially used the short key. The complete key is PC-001353. The cached contributions and result rows have 7,703 entries each, distinct from the [bulk export](https://openrsi.foundation/openrsi-physics/data/commons/export/manifest.json) with 7,759. No direct accepted result or thread appeared for PC-1352 through 1355 in these files. The [graph](https://openrsi.foundation/openrsi-physics/data/records/graph.json) had no edge touching row 7286 for [PCR-12066](https://openrsi.foundation/openrsi-physics/commons/r/PCR-12066/). Its individual thread URL returned 404. The research on that adjacent problem concerns defect spacing during cooling at eight rates, with no distance-to-pin-conditioned equilibrium MSD. Read [issue 12066](https://github.com/OpenRSI-Foundation/physics-commons/issues/12066) and its [pinned manuscript](https://github.com/fykuang02/open-problem/blob/ab5c25351f8f4d97af1f21917dd065fb5c3bc6e1/problems/PC-15717/README.md) via GitHub contents API after raw file timeouts. Adjacent problems cover strong pinning, glass order and grain boundaries in a Gaussian-core system.

[GitHub all-state API](https://api.github.com/search/issues?per_page=100&q=repo%3AOpenRSI-Foundation%2Fphysics-commons%20is%3Aissue%20%22PC-1353%22), repo:OpenRSI-Foundation/physics-commons is:issue, per_page=100. Saved four batches in .private/queries/gh-*.json. Each term quoted separately, joined with OR, no state restriction. All responses reported complete.

| Terms | Count | Screen |
|---|---:|---|
| PC-1353 | 3 | #12346, #11619, #9724, incidental numeric matches |
| dipolar colloid, pinned colloidal, 1305.3787, quenched disorder | 38 | no title or issue body on the targeted near-pin effect |
| PC-1352, PC-1354, PC-1355, PC-15717 | 5 | one related cooling study above |
| PC-001353, dislocation pairs, PhysRevLett.111.098301, pinning sites | 6 | includes proposal #5739 on the universal jump, no direct solution |

[arXiv metadata](https://arxiv.org/abs/1305.3787), [journal record](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.111.098301), [APS supplement](https://journals.aps.org/prl/supplemental/10.1103/PhysRevLett.111.098301), [erratum](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.111.259901) and PDFs read using pdftotext -layout, pdfimages -list, pdfimages -f 4 -l 4 -png for the article versions, -f 1 -l 1 for the supplement, and pdftoppm previews. The erratum reinstates 1/(4π) in both Γ and the interaction. The supplement assigns Fig. 4 to the experiment and Fig. S1 to simulation, with different temperatures and lag ranges. Supplement Fig. 10 (Γ=119.5) contains vector markers in PDF stream 92 according to qpdf --show-pages and --show-object=92 --filtered-stream-data. This is a single solid snapshot at another coupling. It may provide an independent local structural check. Fig. 9, p. 8, was initially extracted while locating Fig. 10 on p. 9. The two available movie descriptions give other temperatures and window-averaged order fields.

[OpenAlex citation search](https://api.openalex.org/works?filter=cites:W2143373689&per_page=200&select=id,title,publication_year,doi,open_access) returned 129 works. Screened titles for pinning, colloids, disorder and dislocations, traced the [2015 thesis](https://kops.uni-konstanz.de/entities/publication/f51bc5a8-5cfc-466d-b8b2-1d06457fa2ea), checked [2025 diffusion abstract](https://journals.aps.org/pre/abstract/10.1103/zgqx-rhf8), [Gaussian core pinning](https://arxiv.org/pdf/2307.09327), [cooperative motion abstract](https://arxiv.org/abs/2411.15654) and [nucleation](https://arxiv.org/pdf/2409.08679). The cooperative motion PDF exceeded the 26 MB fetch limit. Poppler emitted ExtGState warnings extracting the nucleation paper. [DataCite title search](https://api.datacite.org/dois?query=%22Two-dimensional%20melting%20under%20quenched%20disorder%22) returned only the arXiv entry. Zenodo title query returned 403. No particle histories obtained in this search. The 2021 CPL experiment uses polystyrene, high area fraction and varying pin fractions 0–0.38. Its global MSD is a different comparison.

System Python 3.10.12, analysis Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, SymPy 1.13.2, Poppler 22.02.0, g++ 10.5.0. Initial uptime load 33.14 on 40 CPUs, 25 GiB available, swap full. Limit BLAS, MKL, OMP and NumExpr to a single thread, local TMPDIR, MPLCONFIGDIR, XDG_CACHE_HOME. No randomness in source extraction. A preliminary regex for find.py cache logic failed due to an unescaped parenthesis, corrected with a simple string. Cgroup v2 cap files absent. The session's timestamped calls, results and public messages are backed up locally by python3 -B .private/capture.py into .private/trace/main-tools.jsonl, with private instructions, reasoning and other sessions excluded. First snapshot captured 25 calls and 24 responses (including the call in progress). Source trace guide and pc_trace.py inspected for subsequent redaction.

## 2026-12-29T16:37:08Z–16:40:34Z · Additional primary evidence

Downloaded five changed Commons export files (results-010 through -012, links, problem-references). All 15 files in the refreshed manifest (SHA-256 74df61d6d76cba1b66fd79231dd2997cb781c1737715e68a34feff6b39122583) verified against the combination of new and cached shards. Searched every result's problem field for PC-1352 through PC-1355 and PC-15717. Only PCR-12066 on PC-15717. Source IDs and colloid/pinning proximity screening also gave no direct result. Recovered the [cooperative motion paper as HTML](https://arxiv.org/html/2411.15654v1). Downloaded both APS movies and the author's thesis, see sources.tsv. ffprobe and ffmpeg -threads 1 -frames:v 1 revealed 100 frames at 720×440 and 391 at 600×600, with colored tessellations and crosses. Section 2 of the supplement reports overlapping or nearly adjacent time averages of magnitudes, spanning ≈42 and ≈70 Brownian times respectively, at inverse couplings 0.01447 and 0.0146. The first frames are consistent with that representation. These are unsuitable as tagged trajectories for the PRL solid.

pdftotext -layout on the [2015 thesis](https://kops.uni-konstanz.de/entities/publication/f51bc5a8-5cfc-466d-b8b2-1d06457fa2ea) located §2.5, Fig. 2.10 (mean square-root cell area 13.46 ± 0.06 µm for center field), §2.6 (fluctuating pin population, 0.48 ± 0.06% across runs), §4.3, Figs. 4.8–4.9 and App. A.3. At Γ=109.6 the author reports *suppression* near pins at short times with initial groups below 2 and above 14 square-root cell spacings. This differs in coupling, bins, and possibly averaging from the Letter. Fig. A.3 identifies a lower-left small-angle grain boundary. Both Figs. 4.9 and A.3 are vector figures according to pdfimages -list. Need independent numerical extraction, source comparison to thesis ref. 132, and a quantitative baseline before any model improvement.

## 2026-12-29T16:41:33Z–16:59:09Z · Numerical recovery of the observable and task package

Base cbcad26. Read [Deutschländer et al., EPJ Special Topics 222, 2973 (2013), §5](https://kops.uni-konstanz.de/server/api/core/bitstreams/b23ca6ed-1761-4d48-9a9b-458d44c51330/content) through the [KOPS record](https://kops.uni-konstanz.de/entities/publication/e56a1d19-0223-4fa0-b408-baa6e82baadb). Publisher URL returned 404. A first copy stopped at 1,211,693 of 1,621,468 bytes and Poppler rejected the truncated trailer. It remains in .private/sources/epj.pdf. curl -q -fsSL --max-time 110 recovered the full PDF as epj-full.pdf. Article §5.3 explicitly raises particle relabelling as a possible cause of a long-time reversal, citing the Letter as ref. 77. Short-time results in its Fig. 12 are very close to thesis Fig. 4.9, with slightly different coupling labels. DataCite query creators.name:"Deutschländer, Sven" AND types.resourceTypeGeneral:Dataset returned zero. Additional all-state GitHub query "pinning-induced" OR "colloidal monolayer" OR "dipolar crystal" OR "dislocation unbinding" returned 11 complete hits after a DNS timeout. #12666 is an open PC-919 submission about a melting criterion and was absent from the accepted search. #5739 concerns the universal jump. No direct overlap. An exploratory qpdf/Python command mishandled a newline in a quoted string, fixed by preserving the string literally. The bulk of vector inspection used qpdf --show-pages and --show-object=N --filtered-stream-data on article-specific streams.

Used the thread-limited environment in README.md with analysis Python 3.10.15, NumPy 2.0.1, Pillow 10.4.0, qpdf 10.6.3, Poppler 22.02.0. Ran these commands without random draws. The inputs are the public PDFs with checksums in sources.tsv. All 10 digests verified locally.

~~~sh
python3 -B src/read_msd.py
python3 -B src/check_msd.py
python3 -B src/baseline.py
python3 -B src/fetch_papers.py
~~~

95 pairs from the Letter, supplementary MC and thesis, 8 with occluded solid MC near trace. At lag 16, near/far ratios for solid, hexatic and fluid are about 1.155, 0.884 and 0.817. At lag 10 the thesis solid gives 0.813 versus 1.101 for the warmer PRL solid with wider near bin. All 36 preprint/journal and 16 thesis/EPJ ratios passed the declared graphical sensitivity test. Maximum relative changes 0.00186889 and 0.00430762. Derived 37 EPJ defect-fraction pairs, 20 PRE Fig. 11 defect-population triples, and physical units. The dimensionless diameter is 0.334324 in units of inverse square root density. PRE Fig. 11 at Γ≈85 gives 0.0015985 of particles in isolated 5–7 components and 0.0064093 in bound pairs. See baseline.md and results/. This recovers observable sub-baselines and does not reproduce raw histories. User steering at 16:58 UTC identified a local task package. Read all five files under the project's datasets/physics-commons-git/tasks/PC-001353/ as read-only inputs. environment/task/task.md and instruction.md both hash to 2343c48b13f251020df91a10582832f6a79de2b1b422eeb2c86e9e3bb3cad176. The problem statement equals the cached official shard and all three links match. tests/README.md (5dcb34adac0965644eaec804a1208c752d717ba14192968c13838617658a4256) and task.toml v1.0.0 confirm expert V6, has_checker=false. The package contains no trajectories and no verifier. Reviewed environment/Dockerfile as metadata only. Trajectory backup now 67 calls, 66 results.

## 2026-12-29T17:00:39Z–17:09:52Z · Clean baseline and finite-box dynamics

Fresh local git archive of 1652bde tested by .private/replay.py. Extracted under .private/check-1652bde-807smpon with only the six verified source PDFs copied into its private cache. All outputs (msd.csv, msd_encoding_check.csv, pre_11.csv, epj_defects.csv, units.json) regenerated byte-identically, finished 17:00:53Z. Git status was clean.

Implemented src/mc.cpp (random-scan single-particle Metropolis, shift at 10a, exact square periodic minimum image, different implementations with and without neighbour lists), src/mc.py, src/validate_mc.py, src/simulate.py. With README environment and low process priority:

~~~sh
env TMPDIR="$PWD/.private/tmp" nice -n 12 g++ -std=c++17 -O3 -fno-math-errno -ffp-contract=off -fPIC -shared -Wall -Wextra src/mc.cpp -o .cache/mc.so
nice -n 12 python3 -B src/validate_mc.py
nice -n 15 python3 -B src/simulate.py --out .private/runs/pilot-off --seed 135310 --start offsite --gamma 109.6 85.47008547008546 70 64 --equil 12000 --sweeps 9216 --stride 4
~~~

Load before pilot 29.72/40. Single-thread simulation with no GPU. The checks use seeds 135300–135303. Full and accelerated energies agreed along identical draws in three 31,878-proposal tests (strong, mild, free), all positions identical, largest energy residual 1.73e-11. The dilute 128 blocks of 36 sweeps gave MSD/d²=0.98983, block SE=0.00445 versus theory 1. A 100-sweep 1400-particle probe took 0.47 s. Results in results/mc_checks.json. Production uses a square box of area 1400, seven pins selected from a sequential hard-disk configuration, one attempt per mobile particle on average, independently uniform x,y jumps with half width d/√24. Reduced run starts from a 35 by 40 nearly triangular lattice with seven sites assigned by minimum squared cost and displaced to pin positions. One high-temperature disorder draw is held through heating. Each temperature uses MT19937-64 seeds 1000 times the disorder seed plus twice the zero-based temperature index for warm-up and the next seed for acquisition. Timings, acceptances, hashes, energy checks and original arrays in .private/runs/pilot-off/. This reduced diagnostic has much shorter runs and a different preparation from the published full cycle. Its first two recorded stages completed at acceptance about 0.59 and 0.635. More evidence needed on equilibration, finite-size effects and disorder scatter.

Concurrent low-cost snapshot extraction started at 17:07 UTC. Initial .private/snapshots-v0.py failed on differing counts of marker vertices (33 vs 32); a first shell replacement attempt also failed quoting, then fixed using a quoted heredoc. Details follow when the geometry is validated.

## 2026-12-29T17:10:57Z–17:15:52Z · Pilot outcome and prospective comparison

Dynamics base ae405be. All four offsite stages ended, with 2304 saved frames per stage. Added periodic Delaunay analysis (src/topology.py) and comparisons (src/assess.py), and started lattice controls from the same randomly assigned sites with displacement offsets set to zero at 17:11:31Z. Load 32.30/40. All long-running processes use a single thread at nice 15. Commands use README environment.

~~~sh
nice -n 15 python3 -B src/assess.py .private/runs/pilot-off --out results/pilot-off
nice -n 15 python3 -B src/simulate.py --out .private/runs/pilot-lat --seed 135310 --start lattice --gamma 109.6 85.47008547008546 70 64 --equil 12000 --sweeps 9216 --stride 4
~~~

Pilot at Γ=85.47008547: instantaneous local order 0.7716 vs 0.8223 near and far; isolated and bound particle fractions 0.001094, 0.006518 versus 0.001598, 0.006409 around Γ=85 in PRE 11. PRL-bin mobile MSD ratio at 16τ is 0.969 versus 1.155 in the experimental figure. At Γ=70 ratios 1.086 at 16τ and 1.020 at 64τ. At Γ=64 the global bond order drifted from 0.528 in the first half to 0.387 in the second, and near mobility rose instead of falling. Treat this hot stage as incompletely melted, not a fluid reference. A single pilot cannot establish a population mean. Recoveries and mismatches both retained.

Advance plan before drawing the new disorder sample: src/series.py, independent seeds 135320 through 135334, 1400 particles, 7 quenched positions, start offsite, Γ=85.47008547 then Γ=70, 12,000 equilibration sweeps and 9,216 measurement sweeps at each. Compare the first condition at 16τ with PRL 4d and the second at 64τ with S1d. Primary signed statistic is the arithmetic mean of per-realization near-minus-far MSDs in (d/2)^2 units at every full-τ origin using the PRL radii. Report uncertainty across independent disorders and check time halves, endpoints, fixed cohorts, phase drift and matched on-site pins. Keep pilot seed 135310 separate. Associate displacements with defect paths and test sensitivity to suppressing topology changes on paired branches. Investigate non-equilibrium and preparation dependence separately. The second temperature is close to a transition. No assumption of phase assignment from temperature alone.

## 2026-12-29T17:16:39Z · Matched pilot and start of the independent series

At 17:16:15Z the lattice pilot finished. Ran nice -n 15 python3 -B src/assess.py .private/runs/pilot-lat --out results/pilot-lat. PRL-bin ratio at Γ=85.47, lag 16τ, was 0.8749. At Γ=70, lag 64τ, it was 0.7949. Corresponding global order 0.782, 0.720. These are same-seed controls for one map, with distance regions recomputed from the corresponding pin positions. The Γ=64 lattice pilot stayed highly ordered (0.655), confirming the need to check phase preparation. Load 28.00 on 40 CPUs. Next serial command is nice -n 15 python3 -B src/series.py --start offsite, with raw progress redirected to .private/series-offsite.log.

## 2026-12-29T17:07:09Z–17:26:34Z · Registration and a spatial sign reversal

Analysis based on source set cbcad26/1652bde, graph code 1376d37. No random sampling. Full private capture at 17:26:32Z had 124 calls and 123 results. The serial offsite series started 17:17:30Z, three complete seeds so far. These are simultaneous investigations, with a maximum of two active CPU processes for numerics and individual BLAS limits of one.

~~~sh
python3 -B src/snapshots.py
python3 -B src/registered.py
python3 -B src/spatial_check.py
pdftoppm -f 116 -l 116 -r 504 -x 606 -y 2378 -W 2760 -H 2028 -png -singlefile .private/sources/thesis.pdf .private/sources/a3-raster
python3 -B src/raster_check.py
python3 -B src/location_bounds.py
~~~

Supplement p. 9, object 92, and thesis p. 116, object 2058. Found 4,971 and 4,663 sites with 16 and 14 pin crosses, respectively. Raw page-coordinate Delaunay mismatch counts were 24/4426 and 6/4131 within a two-median-nearest-distance margin. Trial horizontal rescalings 0.86–1.12 and 0.96–1.04 pointed to significant stretching of the supplement. The adopted affine calibration was fit to the 14 common pins independently of the defect labels. Maximum leave-one-out error 0.006987 ell. Post-calibration, with a two-ell interior margin, degree mismatches 4/4416 and 2/4117. In the thesis graph isolated components from the printed colours recover every one of the 20 black markers. Direct x,y coordination recovers 18 of 20 before excluding boundary and pins. Initial F4a registration forced all markers to pair and found 5 matches. The corrected assignment permits unmatched crosses and found 6 of 9 complete crosses by translation within 0.9 ell. First version preserved privately as .private/spatial-v0.py. The remaining marks are not assumed to be the same across runs.

Exploratory count by the lower-left quadrant mentioned in both sources. In thesis A.3, pooled mobile marked fraction 4/257 near vs 6/2334 far reverses in both strata (4/159 vs 4/83 and 0/98 vs 2/2251). Negative within-region contribution and positive mixture effect. Independently rendered raster reveals one near-threshold membership change, 5/159 vs 4/83 and 0/99 vs 2/2248. All 4,663 sites match and the largest location difference is 0.21547 µm. Conservative inequalities with ±2 µm Euclidean deviations still yield pooled difference ≥0.00838259, lower-left difference ≤−0.00050301 and remaining difference ≤−0.00085324 for fixed labels and this guard. Independently checked the signs with fractions.Fraction. Negative checks: full 108 µm buffer removes the strict reversal, 18/27 mask variations preserve it at the main guard, S10 inferred-degree labels change one crucial far count. See spatial.md and all source-derived aggregates. No inference of individual unbinding or mobility was made from these snapshots. Additional thesis §4.2 footnote 8 explicitly writes φ=0.0025, yet it lists 1%, 3%, 5% pins in tension with PRE Fig. 11 and the Letter. Keep initialization sensitivity open.

## 2026-12-29T17:29:54Z–17:33:59Z · Clean archive check and trajectory plan

Ran nice -n 15 python3 -B .private/replay.py in the isolated repository with the README environment at 6cf81b7. A new local git archive extraction .private/check-6cf81b7-pu3bpq1m/ received just the six digested PDFs as private inputs. Ran fetch_papers (digest verification), read_msd, check_msd, baseline, snapshots, registered, spatial_check, raster_check and location_bounds from that extraction. All ten newly written outputs were byte-identical to the archived tables and JSON files at 17:30:29Z. Reconfirmed the local task statement and tests/README.md against the task scope. The archived V6 statement calls for a checkable full derivation and reproducible partial results. No numerical checker is provided.

The offsite series had five complete realizations at 17:32Z. Keep the same primary statistics and sample. Further exploratory work will use the complete Delaunay adjacency history, joint defect and displacement records, centre-versus-neighbour motion, and time- and space-matched controls. Intermittent isolated cores will be distinguished from persistent separations, and connected 2+2 components will require a neutral lattice circuit in the stricter event analysis. Assess the incidence and the signed MSD sum with the original mobile-origin denominators. Causal interventions will need separate, paired continuations. All resulting simulated trajectories are generated at reduced size.

## 2026-12-29T17:34:14Z–17:41:45Z · Full pilot history, geometric closure and motion budgets

At 6cf81b7 plus src/history.py, src/circuits.py and src/joint.py. Used the README environment, nice 15, one BLAS worker in each of at most two numerical processes. Load initially 30.9/40. A transient 39.7/40 at 17:39Z led to a delay before adding the next batch. Main simulation progress persisted through this interval. Private tool snapshot now 160 calls and 159 results. The same ordered four inputs were used for all three pilot commands.

~~~sh
nice -n 15 python3 -B src/history.py .private/runs/pilot-off/T1 .private/runs/pilot-off/T2 .private/runs/pilot-lat/T1 .private/runs/pilot-lat/T2
nice -n 15 python3 -B .private/inspect_flips.py .private/runs/pilot-off/T1 .private/runs/pilot-off/T2 .private/runs/pilot-lat/T1 .private/runs/pilot-lat/T2
nice -n 15 python3 -B src/joint.py .private/runs/pilot-off/T1 .private/runs/pilot-off/T2 .private/runs/pilot-lat/T1 .private/runs/pilot-lat/T2 --out results/joint_pilot.csv
~~~

Cached every 4-sweep frame, with symmetric edge checks, fixed number of edges, component labels and raw-array hash. Diagnosed possible individual 2–2 flips from the symmetric difference of consecutive triangulations. In the offsite pilot, of 4,939 connected matched four-site observations at Γ=85.47, 4,871 have zero one-ring closure. At Γ=70 this fraction is 13,503/14,483. Every two-site 5–7 component gave unit closure in these pilot stages. A raw 0044→0022 transition on the four flip participants occurred 117 and 320 times. It can involve other nearby defects, so a stricter parent/offspring check is needed. Raw logs .private/history-pilot.log and .private/inspect-flips.log. Kept the exploratory script privately. Derived a reversible null and finite boundary-flux identity in estimators.md.

First additive decomposition, denominator = all mobile particle–origin pairs within each band. At Γ=85.47 and 16τ the offsite cage-relative term was +0.08691, neighbour mean −0.15821 and cross term +0.02055, sum −0.05075. At Γ=70 and 64τ the offsite total was +0.05311. Windows with different neighbour identities at the endpoints contributed +0.28457, windows with identical identities −0.23146, both centred on the far-group mean. These are descriptive, lag- and centring-dependent pilot quantities. Defect occupancy alone does not identify an unbinding. At 17:41Z, started src/history.py serially on both T0 and T1 of offsite-135320 through offsite-135327, redirecting to .private/history-offsite-1.log.

## 2026-12-29T17:42:01Z–17:52:47Z · Sampled-event protocol and paired kinetic interventions

At 55a01be, drafted issue.md locally against the verified form, leaving identity and consent to the user, and wrote the sampled-event analysis in src/events.py and src/event_motion.py with rules in events.md. Tests to use opposite Burgers closure, a stationary partner, a unique diagonal change at each vertex, and persistence of 3 or 9 further saved intervals with a stricter three-spacing separation sensitivity. Count all direct participants and a two-spacing halo, with half-record shifts of the event timing at fixed identities. src/check_history.py implements a second Voronoi construction, independent degree, component, least-squares and swap checks, and an exact reversal audit. src/disorder.py fixes inference at one equally weighted trajectory per pin map, with a descriptive t interval, 20,000 map resamples using seed 135350, median, sign and leave-one-map-out diagnostics. Within-seed differences for interventions. The warm and colder stages share a disorder map.

Before undertaking any branch simulations, proposed a second trajectory-level test. Reuse non-overlapping segments in each of the 15 offsite realizations, starting from the stored equilibrated state and then each multiple of the primary lag, so there are 16 segments of 16τ at Γ=85.47 and four segments of 64τ at Γ=70. Same random numbers and pre-branch regional labels within each paired segment. Compare ordinary dynamics with a global Delaunay constraint, with a constraint on the total absolute coordination charge, and with one on the instantaneous number of isolated adjacent 5–7 components. These are symmetric kinetic restrictions on a measurable state variable. They also affect motion outside the named mechanism. Test unconstrained path equality and dynamic triangulations independently before interpreting them. These paired segment averages have a different grid of time origins from the primary observational statistic. Only the experimental figures and source data have been used as original observations.

## 2026-12-29T17:54:32Z–17:57:36Z · Pilot event validation

The first 16 offsite histories finished with all checks passing. At 17:54:41Z started the README command for src/check_history.py, then at 17:55:23Z the corresponding src/event_motion.py command. Raw private stdout in .private/check-history.log and .private/pilot-events.log. Reversal on 384 pilot frames per condition agreed on 4,528 events. Full tiling, independent matching, set-based swaps and local linear fits passed. See results/check_history.json. At Γ=70 and 64τ in the offsite pilot, 262 strict sampled splits were found, of which ten survived at least 1τ and three also reached three lattice spacings in that time. The latter's six participants at onset supplied 0.038220 near and zero far in raw MSD terms. This leaves at least 0.014885 of the +0.053106 contrast if one can remove only their motion. The analogous two-spacing halo near sum is 0.132793. The bound vanishes under this change in spatial support. At Γ=85.47 the near excess is negative even with more near-pin transient defect activity. Full category budgets in results/pilot-events/. At 17:57:01Z, load 34.92/40, started the second serial src/history.py batch for both temperatures of 135328 through 135334, output .private/history-offsite-2.log. Ongoing independent-disorder results will be checked as a complete sample before interpreting averages.

## 2026-12-30T03:23:16Z–03:32:00Z · Terra handover and full-series audit

The session was switched from GPT-6.3 Astra persistent to GPT-6.1 Terra ultra at the user's explicit request. Existing commits and results were preserved. The first state check was accidentally issued from the project parent because the stored workdir helper was unavailable after model switching. It was read-only and produced no writes. All subsequent commands specify PC-1353 explicitly.

At the Terra handover, git status --short showed the uncommitted analysis files kinetics.md, series.md, src/branch.cpp, src/branch.py, src/disorder.py, src/mesh.hpp and src/series_events.py. The offsite simulation log had finished all 15 seeds 135320–135334 at both Gamma=85.47008547 and Gamma=70, with 30 complete.json files and 15 mobility.csv pairs. History logs had also cached all 30 triangulation files. No simulation or history process was running.

The first no-mutation command

    nice -n 15 env OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python -B src/disorder.py --out results/series-summary

failed at 03:31:35Z because the default includes lattice-135320/spec.json, which did not exist. This records that the offsite series is complete while the matched in-site control series has not yet been generated. The failure left no summary directory. A branch compile at the same stage succeeded for src/branch.cpp, and Python byte compilation of src/branch.py and src/series_events.py succeeded.

Static review found and corrected src/branch.py:initial_mesh. The previous code wrote ring neighbours using the particle id as an array offset. The corrected code fills each seven-slot ring by owner and checks all six neighbours were written. This fix is uncommitted pending a fresh compile and a short open-branch identity test.

## 2026-12-30T03:45:35Z–04:22:52Z · Full independent-layout statistics, force audit and lattice completion

The Terra handover's second no-mutation audit was completed by an independent Terra subreview. The report is .private/agent-audit-series.md. It confirmed all 15 offsite seeds and both stages, with 2304 saved frames each and maximum recorded energy residual about 2.33e-11. Three offsite mobility files (135326, 135331, 135333) contain only the complete PRL rows and omit all EPJ rows. The PRL rows used by the primary estimate are complete. The audit also checked ratio and excess identities. A second Terra subreview is in .private/agent-audit-branch.md.

The first open branch smoke after the initial ring fix failed at 03:48:19Z with the error Bad degree. The fixed-slot ring layout was incompatible with Mesh's variable degree-prefixed buffer. The cumulative variable offsets were restored and each owner ring is filled with an explicit cursor. After rebuilding .cache/branch.so, a 16-frame open branch from pilot-off/T1 reproduced every source coordinate exactly, with 151 graph swaps, 16 graph audits and energy residual 2.66e-11. The independent branch audit also reproduced 16 frames with max error zero, checked two blocks, and smoke-tested frozen, charge and isolated modes. The C ABI validation was strengthened after review to reject invalid dimensions, cutoffs, timing, mode, capacity and null buffers before constructing the random distribution. The branch source is compiled alone because it includes mc.cpp.

The first default call of src/disorder.py was deliberately retained as a failed checkpoint. It refused at 03:31:35Z because no lattice-135320/spec.json existed. Running src/disorder.py --start offsite --out results/series-summary-offsite then completed the equal-weight n=15 PRL summaries. At Gamma=85.47008547 and 16 tau, near and far MSD means were 1.60755 and 1.63381, excess -0.0262583, t95 [-0.0794433, 0.0269267], with 3 of 15 positive layouts. At Gamma=70 and 64 tau, means were 2.85789 and 2.66668, excess +0.191211, t95 [-0.174463, 0.556885], with 8 of 15 positive layouts. The within-layout ratios averaged 0.98386 and 1.07391. The near-minus-far orientational order was -0.05185 and -0.04245 with t intervals excluding zero in both stages. The endpoint versus origin selection contrast was -0.012715 and -0.033970 in mean fixed-minus-origin excess. Endpoint crossing counts and fixed-cohort values remain in the summary CSV.

The offsite force and defect audit is in results/force-offsite/. The direct pin-force mean in the near band was 13.128 at Gamma=85.47 and 10.857 at Gamma=70. It is exactly zero in the far band because the far cutoff exceeds the 10a interaction cutoff. Within the near band, force versus primary-lag MSD correlation averaged about -0.076 and -0.071. The exact per-origin category closure gives the following equal-weight contributions to near-minus-far MSD in units of (d/2)^2. At Gamma=85.47, regular sites -0.12207, isolated sites +0.01131, connected four-site sites +0.03526, other defective sites +0.04873 and single sites +0.00031, summing to -0.02646. At Gamma=70, the corresponding values were -0.04690, +0.03867, +0.05586, +0.14022 and +0.00208, summing to +0.18995. Defective sites had larger conditional MSD than regular sites in both near and far bands. This is a conditional occupancy decomposition and does not by itself identify an event cause.

At 04:13:30Z the 15-seed lattice series finished with all 30 stage records and energy residuals of the same order. History caching for all 30 lattice stages started at 04:22Z and is running serially at low priority. After it completes, the same disorder, force and selection summaries will be generated for lattice and paired by seed. The original PRL simulation used N=16000, 80 pins, long freezing-melting equilibration and a larger periodic square. These series use N=1400, seven pins, 12000 equilibration sweeps, 9216 recorded sweeps and crystalline initialization. The new numbers are finite-box model diagnostics, not recovered experimental trajectories.

## 2026-12-30 · Reconciliation of the previously pending production series

The final lattice history completed at 04:42:49 UTC for seed 135334, stage 1, with 2,304 recorded frames. The retained .private/history-lattice.log, disorder-full.log, force-lattice.log, force-summary-lattice.log and branch-pilot-filtered.log document the completed jobs. All 60 production trajectories now have histories. Three older offsite mobility tables omit the secondary EPJ rows as documented in README.md. All primary PRL groups were complete and verified. The commands corresponding to the completed jobs, from this problem directory, are

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=python3
"$PY" -B src/history.py .private/runs/series/lattice-1353??/T[01]
"$PY" -B src/disorder.py --out results/series-summary
"$PY" -B src/force_defects.py .private/runs/series/lattice-1353?? --out results/force-lattice
"$PY" -B src/force_summary.py results/force-lattice
"$PY" -B src/branch.py .private/runs/pilot-off/T1 .private/runs/pilot-off/T2 .private/runs/pilot-lat/T1 .private/runs/pilot-lat/T2 --modes frozen charge isolated --dense --out results/branch-pilot-filtered.csv
~~~

## 2026-12-31 UTC · Current source and prior-work check

Read the participation instructions, open problem pages and packaged task statements. Rechecked the public issue form and the real prior-work indices with the shared command `python3 research/submission-refresh/refresh_pair.py` from the workspace. It runs curl -q -fsSL --compressed --connect-timeout 12 --max-time 900 --retry 1 --retry-all-errors for uncached URLs. The initial 60 s attempt timed out on the two large indices. The retry completed both. The full requests, dates, status codes and response digests relevant to this problem are listed in [prior_work_20261231.json](prior_work_20261231.json). Raw pages, neighboring issue and comments, search hits, results, graph and form are retained under the shared local research/submission-refresh/pair-20261231 directory. The form SHA-256 is db9c9f6c4af908317c5f1172b3a8c8580baae65bc60838bf3cb6c22eec306a6f.

Decoded all 10,278 entries of commons_contributions.json by their solution **values' problem fields**. Cross-checked the separate 10,278 accepted result rows through their problem indices and the records index. Searched all-state GitHub issues using both padded and short problem IDs. Checked neighboring rows in the 6,384-edge research graph and 1,318 thread node lists. An initial interactive probe used the system Python without pathlib, a second iterated issue keys, and a graph inspection tried len on the integer with_record field. Corrected with Python 3, explicit field selection and the decoded row-index mapping. Each problem is expert-reviewed (V6). The numerical checks below are author computations. The issue drafts were matched against 18 official headings and four confirmation labels, with public permalinks pending. Both prior working drafts are backed up under the respective private folders.

No direct PC-1353 result appeared in the two accepted indices, records list or issue search. The three textual GitHub matches #12346, #11619 and #9724 address different problems. Read [#12066](https://github.com/OpenRSI-Foundation/physics-commons/issues/12066) and comments concerning PC-15717, defect spacing during cooling. It is row 7694 of this accepted-results snapshot, with no research-graph edge or thread. Our paired topology and displacement studies address fixed-temperature mobility.

### 14:00–14:30 · Baseline, crossed labels, event census and kinetic restrictions

The selected 6.1-terra subagent studies replayed the dense MSD baseline before analyzing events and making branch comparisons. Their detailed commands and failures are included below. I also reran the independent figure reading and a direct reconstruction. The figure-reading inputs are the private PDFs pinned by sources.tsv. Environment as above, with Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1 and g++ 10.5.0.

~~~sh
mkdir -p .private/replay_1231
"$PY" -B src/read_msd.py --out .private/replay_1231/msd.csv
"$PY" -B src/check_msd.py --out .private/replay_1231
cmp .private/replay_1231/msd.csv results/msd.csv
cmp .private/replay_1231/msd_encoding_check.csv results/msd_encoding_check.csv
"$PY" -B src/paired_trajectory.py
"$PY" -B branch_study/run.py pilot --modes charge --workers 2
"$PY" -B branch_study/run.py pilot --modes charge --workers 2 --remaining
"$PY" -B branch_study/run.py series --modes charge --workers 8
"$PY" -B branch_study/run.py series --modes charge --workers 8 --remaining
"$PY" -B branch_study/verify.py --charge-only
"$PY" -B src/review_pairs.py --extract > check_output.txt
"$PY" -B src/review_pairs.py > .private/replay_1231/review-output.txt
cmp check_output.txt .private/replay_1231/review-output.txt
"$PY" -B src/unwrapped_audit.py .private/runs/series/offsite-1353?? .private/runs/series/lattice-1353?? --out results/paired-trajectory/unwrapped.json
"$PY" -B src/check_event_aggregates.py --out .private/replay_1231
cmp .private/replay_1231/aggregate.json results/event-series-check/aggregate.json
cmp .private/replay_1231/proportions.csv results/event-series-check/proportions.csv
env MPLCONFIGDIR=.private/mpl "$PY" -B src/plot_pairs.py
~~~

Reproduced 95 figure-reading pairs, 36/36 PRL and 16/16 EPJ cross-checks within reading ranges (maximum relative differences 0.001869 and 0.004308). At Γ = 1/0.0117, lag 16 Brownian times, near 1.95887223, far 1.69581635, ratio 1.15512050. These are digitized published observations. The following calculations use generated trajectories only.

Read positions and hashes for 15 paired maps (135320 through 135334), two pin placements, two successive stages. The unwrapped-coordinate check across 60 histories had zero minimum-image mismatches, maximum single-component step between frames 0.37597385. Independently rebuilt near and far labels at all whole-time origins with periodic cKDTree. Matched source mobile identities, recomputed both primary contrasts and checked the sum of path and membership contributions and the exact six-reference-neighbor decomposition within each map. Cold dense contrast 0.18502011 (15/15 positive) = 0.19768993 path − 0.01266983 relabelling. Common initial bands give 0.20312771 = 0.05363514 coherent + 0.14886901 relative + 0.00062356 cross. At Γ=70 lag 64 the total is 0.72872797 and common group 0.75200667. Whole-map bootstrap seed 135351, 20,000 samples. Code and data in src/paired_trajectory.py and results/paired-trajectory/. See paired_trajectory.md for every definition.

The three original 16-block modes gave paired MSD contrasts open 0.17498580, fixed isolated count 0.15721460 and frozen 0.00717971. The four-block pilot estimate of open minus fixed isolated count changed sign after the other twelve blocks were included. At 14:22 UTC I requested an additional sensitivity to total absolute coordination charge Q after reviewing the complete three-mode study. The filter already existed in the native code. Enabled it in the restart driver's CLI and ran both block sets for the pilot, then for the 30 production placements. The four calls were dispatched by a Python subprocess loop, with full output in branch_study/charge_runs.log. The cold stage, 16 restart windows, RNG skipping and matched endpoint group membership were identical to the first three modes. The additional pilot agreed frame by frame with the saved trajectories and across eight pooled near/far values within 4.84e-10.

Fixed Q gave 0.07124239 [0.02963911, 0.11284567]. Open minus fixed Q was 0.10374341 [0.06416842, 0.14331840], positive across all 15 pairs. Fixed Q minus frozen was 0.06406268 [0.02194926, 0.10617610]. Fixed isolated count minus fixed Q was 0.08597222 [0.04912854, 0.12281590]. The four rules are not a nested set of event definitions. The differences are kinetic sensitivities in this reduced model. The added energy check covered 60 more outputs with maximum error 8.02e-11. The fixed-Q veto log, endpoint counts and energy sums all passed.

Independently recomputed minimum-image membership against all seven pins, verified source and branch digests, extracted 1,920 block rows, and recomputed the paired intervals with a second implementation. The raw-endpoint and compact offline checks produced byte-identical output. The event audit reread all 399,367 events, 60 census rows and 720 footprint rows. The largest closure discrepancy was 9.01e-10 or smaller. Repeated proportions and aggregate results matched byte for byte. Direct sustained-split participants contributed 0.00294104 to the dense cold contrast, ratio 0.0158958, bootstrap [0.0088951,0.0244059]. Marked event windows depend on centering and detection rules. No claim of a causal share or reproduction of the experimental positive offsite near–far sign. The two-panel figure was rendered using Matplotlib 3.8.4 and inspected.

### Research trail

The original working sessions remain local. The snapshot command from the workspace was `python3 research/submission-refresh/capture_pair.py`. It selected the original problem session and research descendants, the shared coordinator's research phase beginning 2026-12-31T14:00:21.660Z and the new relevant subagent sessions. The private input contains timestamped tool calls and returns. It excludes personal messages, private reasoning, system instructions and unrelated turns. Source outputs may be truncated. The local converter ran `pc_trace.py convert INPUTS -o trace --problem PROBLEM --model '6.3-astra (6.1-terra as subagent)' --harness Codex --omitted DESCRIPTION`, followed by `pc_trace.py check trace`. The snapshot covers research through the indicated time. These checks concern the trace format. Current files, raw outputs, dated failed attempts and Git history complement the export.

Private snapshot .private/tools-20261231T143430Z, 8 input streams, 1441 tool records. Complete converter and format-check output below.

~~~text
1432 events, 1432 with a time, removed: {'home directory': 681, 'email': 5}
OK {'tool_call': 724, 'tool_result': 708}
OK {'tool_call': 724, 'tool_result': 708}
~~~

## Attached subagent run records

### event_series_log.md

### Event-series analysis log

#### 2026-12-31, local time UTC+08

Objective. Reproduce a saved near–far MSD baseline and link the existing trajectory histories to circuit-validated defect-event footprints, with equal-weight paired comparisons across all 15 series maps at both recorded temperatures. This run analyzes existing data and generates no new trajectories. It leaves the trajectory and triangulation inputs unchanged.

Environment. Working directory `PC-1353`. Interpreter `python3`, Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1. All Python commands used `-B` and

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=python3
```

The two batch analyses each used three `nice -n 15` worker processes. Other checks ran with one process. Inputs are the 60 cached records under `.private/runs/series`, totaling approximately 3.0 GiB. The layout seeds are 135320–135334. Stage T0 has $\Gamma=85.47008547008546$ and lag 16 calibrated Brownian times, and T1 has $\Gamma=70$ and lag 64. Stage T1 follows T0. Each has 2,304 saved frames at stride four Monte Carlo sweeps, and $\tau_B=36$ sweeps by dilute calibration.

##### Baseline replay

First, before the event batches, independently recomputed the near and far origin-window MSD from offsite seed 135320, using explicit minimum-image distances to each of the seven pins and checking the trajectory data SHA-256. Compared each value against the pre-existing `results/series/offsite-135320/mobility.csv` PRL origin row with absolute tolerance $10^{-8}$.

```sh
"$PY" -B -c 'import sys,json; from pathlib import Path; sys.path.insert(0,"src"); from disorder import check_segment,read_rows; root=Path(".private/runs/series/offsite-135320"); spec=json.loads((root/"spec.json").read_text()); rows=read_rows(Path("results/series/offsite-135320/mobility.csv"));
for stage,lag in [(0,16),(1,64)]:
 f=root/f"T{stage}"; rec=json.loads((f/"complete.json").read_text()); m=check_segment(f,lag,rec,spec["pins"]); reference=next(r for r in rows if int(r["stage"])==stage and r["bins"]=="PRL" and int(r["tau"])==lag and r["label"]=="origin"); print(stage,lag,"recomputed",m["near"],m["far"],m["excess"],"reference",reference["near"],reference["far"],reference["excess"]); assert all(abs(m[k]-float(reference[k]))<1e-8 for k in ("near","far","excess"))'
```

Observed output.

```text
0 16 recomputed 1.560578853189422 1.6588321897940712 -0.09825333660464919 reference 1.560578853 1.65883219 -0.0982533366
1 64 recomputed 2.51969590632779 2.503692613941514 0.01600329238627607 reference 2.519695906 2.503692614 0.01600329239
```

##### Event batches

Added `src/event_series.py` as a checkpointed driver around the existing `event_motion.analyze`. It redirects the detailed event tables to the results directory. Each completed record has a signature with the recomputed position-data digest, cached triangulation-file digest and input-code digests. A resumed run verifies the signature before using the saved per-layout results. The definitions in `events.py`, `event_motion.py` and `events.md` were unchanged.

```sh
mkdir -p results/event-series-cold results/event-series-warm results/event-series-check
nice -n 15 "$PY" -B src/event_series.py --out results/event-series-cold --stage 0 --workers 3 > results/event-series-cold/run.log 2>&1
nice -n 15 "$PY" -B src/event_series.py --out results/event-series-warm --stage 1 --workers 3 > results/event-series-warm/run.log 2>&1
```

The cold log ran from about 22:03:51 to 22:05:10, the warm log from 22:06:24 to 22:08:06. Both processes exited 0. Each output directory contains 30 completed per-layout signatures, 30 count records, 360 footprint records and map-level summaries. The event rows record the event frame, type, participant IDs, daughter identities, tracking span, maximum separation and censoring flag.

The paired cold near–far difference is 0.1850201062, with map-level 95% $t$ interval [0.1285605683, 0.2414796440]. The sustained-split participant centered contribution is 0.002941037862 [0.001342200771, 0.004539874952] and its complement is 0.1820790683 [0.1260753177, 0.2380828189]. The corresponding warm total is 0.7287279682 [0.3687565093, 1.088699427], with sustained-split participant contribution 0.01222160718 [−0.004157428968, 0.02860064332] and complement 0.716506361 [0.3644526115, 1.06856011]. Units are squared particle radii. Both contributions are explicitly defined and discussed in [event_series.md](event_series.md).

##### Topological checks

Independently constructed 3×3 periodic Voronoi graphs at six frames for the first paired layout at both stages. The same check compares graph categories, 83 local least-squares fits per frame, circuit rotations, Python-set edge swaps in the first 79 intervals and time reversal on the first 384 frames.

```sh
nice -n 15 "$PY" -B src/check_history.py \
  .private/runs/series/offsite-135320/T0 .private/runs/series/lattice-135320/T0 \
  .private/runs/series/offsite-135320/T1 .private/runs/series/lattice-135320/T1 \
  --frames 384 --out results/event-series-check/history.json > results/event-series-check/history.log 2>&1
```

Exit 0. All 4,403 reversed events and 1,405 independently checked swaps agree. Maximum circuit-rotation and local-fit discrepancies are $1.40\times10^{-15}$ and $3.56\times10^{-15}$. The log and JSON preserve the per-trajectory counts.

##### Independent event-window and full-output checks

Added `src/check_event_series.py` to reconstruct event masks by searching individual event records for qualifying origin windows and using direct minimum-image distances to each pin. It does not call the production cumulative-mask or periodic-tree methods. Ran it separately on both placements, both stages and two layout seeds, using lag 16 for T0 and lag 64 for T1. The following loop lists the same eight parameter combinations as the individual invocations.

```sh
for seed in 135320 135330; do
  for start in offsite lattice; do
    nice -n 15 "$PY" -B src/check_event_series.py \
      ".private/runs/series/$start-$seed/T0" \
      "results/event-series-cold/layouts/$start-$seed-T0" --lag 16 \
      --out "results/event-series-check/$start-$seed-T0.csv"
    nice -n 15 "$PY" -B src/check_event_series.py \
      ".private/runs/series/$start-$seed/T1" \
      "results/event-series-warm/layouts/$start-$seed-T1" --lag 64 \
      --out "results/event-series-check/$start-$seed-T1.csv"
  done
done
```

All eight processes exited 0. Each compares 11 event definitions. The largest error is $4.912\times10^{-10}$, consistent with the written CSV precision.

Added `src/check_event_aggregates.py` to reread every event record and compare each budget with the prior independent primary MSD assessment, the exact category identities, participant counts and incidence denominators. It uses 20,000 complete-map bootstrap resamples at seed 135350 for ratios of paired means.

```sh
"$PY" -B src/check_event_aggregates.py > results/event-series-check/aggregate.log 2>&1
```

Exit 0. The audit covered 60 event censuses, 399,367 classified-event rows and 720 footprint budgets. The greatest closure discrepancy from rounded CSV fields was $9.01\times10^{-10}$. No trajectory-to-baseline excess discrepancy appeared at the stored precision. The ratio and bootstrap files, audit JSON and full output are in `results/event-series-check/`.

##### Final consistency check

Compared the analysis-source hashes in all 60 signature files with the current sources and verified that every checkpoint has its event, count and footprint tables. Also checked every relative Markdown link in `event_series.md` and this log. All signatures and links matched. The main driver SHA-256 is `fffd0618d1d19f9d3ccc3409e2e8293d60805c43230db088ec0bd18184cbc9e8`.

##### Failures and limits

An initial broad `find .. -name AGENTS.md` search was interrupted after ten seconds because it traversed a much larger directory tree than needed. It did not modify any inputs. All scientific analysis and verification commands listed above exited successfully. The event census and time-shift comparisons are observational and depend on finite-frame operational definitions. Wide and sustained events are rare, the placement control changes distance-band membership, and the sampled finite-box trajectories do not establish the original experimental mechanism.

### branch_study/log.md

### Branch study log

Working directory for shell commands is `.` unless noted. All newly generated outputs are under `PC-1353/branch_study/`. Existing simulations, history caches, and source files are read-only inputs. The primary independent sample is paired offsite/lattice placements for seeds 135320–135334 at Γ = 85.47008547008546. `T0` is the target stage for this sample. The independent pilot seed 135310 uses `T1` for this Γ.

The requested fixed-isolated-count intervention checks the count of connected 5–7 components, including pins. Frozen connectivity is a broader kinetic restriction. The four selected segment indices are 0, 5, 10, 15 from the predetermined full 16-block grid, corresponding to start times 0, 80, 160, 240 Brownian times and lag 16. Region distances and identities are fixed at each segment's start. Mobile particle–segment pairs are pooled within the near and far regions separately for a given pin map. Layouts receive equal weight in the statistical summaries.

`branch_sparse.cpp` is copied from `../src/branch.cpp`, with the include paths updated and a single `skipped_frames` argument added. The skip consumes exactly the same random particle selection and three uniforms per omitted Monte Carlo attempt as the ordinary branch loop. This lets the later blocks retain their original random streams at low computational cost. Each selected open block must reproduce all corresponding original coordinates exactly. The independent pilot additionally compares each selected filtered frame bit-for-bit with the corresponding block of the saved full 16-block filtered pilot. Each branch audits its final energy against an independent direct potential, its atomic accepted flip log against reconstructed graph connectivity and count invariants, and independent periodic triangulations at diagnostic and endpoint frames. Open branches compare the reconstructed graph with all cached original frame graphs.

The local binary `branch_sparse.so` is generated from the copied source and the existing native implementation. Initial input digests recorded by `sha256sum` are `mc.cpp` 7a3a3c6f5663828108e203bfc48a2782845f0020a2641e2984912015be6d2189, `mesh.hpp` bde51e36262803325ce06724be96108e5ba47a77ca5c3ddbfbe881d2d8728b09, `branch.cpp` a2265744383409ffdb268389cacff4c4c914fe41c7c8b182377b1c363b45e87d, `branch.py` 914716a20f6f9b8d617f62e7bfec99eb896f2bde42bc10d0d95fff508395cf8b and existing `.cache/branch.so` 751957c03feebc2e6487840ecb8981722254f30e09854854e80be5e73caecf60.

#### Commands and inspections

- `pwd && rg --files -g 'AGENTS.md' -g 'README*' -g 'kinetics.md' -g 'branch.py' -g 'task.md' | head -100`
- `ls -la PC-1353`
- `ls -la PC-1353/.private/runs/series`
- Checked the working directory and its parents for project instructions.
- `cat datasets/physics-commons-git/tasks/PC-001353/environment/task/task.md`
- `cat PC-1353/README.md PC-1353/kinetics.md`
- `cat PC-1353/src/branch.py`
- `rg --files --hidden PC-1353/results PC-1353/src PC-1353/.private/runs/series/offsite-135320 PC-1353/.cache`
- `cat PC-1353/results/branch-pilot-filtered.csv PC-1353/results/branch-open-pilot PC-1353/results/branch-smoke-final`
- `cat PC-1353/.private/runs/series/offsite-135320/T1/complete.json PC-1353/.private/runs/series/offsite-135320/spec.json PC-1353/.private/runs/series/lattice-135320/T1/complete.json`
- `rg -n 'branch|isolated|frozen' PC-1353/log.md PC-1353/issue.md`
- `cat PC-1353/results/series-summary/primary_summary.csv PC-1353/results/series-summary-offsite/primary_summary.csv`
- `sed -n '1,260p' PC-1353/src/branch.cpp`
- `ls -lh PC-1353/.private/runs/pilot-off/T1/branches/*/complete.json PC-1353/.private/runs/pilot-lat/T1/branches/*/complete.json PC-1353/.cache/branch.so`
- `cat PC-1353/.private/runs/pilot-off/T1/branches/isolated-16x144/complete.json PC-1353/.private/runs/pilot-lat/T1/branches/isolated-16x144/complete.json`
- `cat PC-1353/.private/runs/series/offsite-135320/T0/complete.json PC-1353/.private/runs/series/lattice-135320/T0/complete.json`
- `cat PC-1353/src/history.py PC-1353/src/topology.py`
- `sha256sum PC-1353/src/mc.cpp PC-1353/src/branch.cpp PC-1353/src/mesh.hpp PC-1353/src/branch.py PC-1353/.cache/branch.so`
- `df -h PC-1353` and `nproc && uptime`
- `mkdir -p PC-1353/branch_study`
- `sed -n '1,260p' PC-1353/src/simulate.py`
- `cat PC-1353/src/disorder.py`
- `ls -lh PC-1353/.private/runs/pilot-off/T1/branches/isolated-16x144/positions.npy PC-1353/.private/runs/pilot-lat/T1/branches/isolated-16x144/positions.npy`
- `git -C PC-1353 status --short` was run as a read-only inspection in error despite the instruction to avoid git operations. No git mutation was performed.
- `cp PC-1353/src/branch.cpp PC-1353/branch_study/branch_sparse.cpp`, followed by the source patch described above.
- `find PC-1353/.private/runs/series -path '*/T0/triangulation.npz' | wc -l` returned 30.
- `g++ -std=c++17 -O3 -fno-math-errno -ffp-contract=off -fPIC -shared -Wall -Wextra PC-1353/branch_study/branch_sparse.cpp -o PC-1353/branch_study/branch_sparse.so` succeeded.
- `cat PC-1353/src/joint.py | head -80`
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/run.py baseline --workers 4` launched the independent baseline verification.
- Baseline verification completed successfully for all 30 maps, with every near, far and excess result agreeing with the saved primary rows within absolute tolerance 1e-8. Equal-weight means for offsite were 1.607552425, 1.633810735, -0.026258310, and for lattice 1.416091121, 1.627369537, -0.211278416. These values use the original dense time-origin grid, unlike the intervention study's four selected blocks. Individual results and source trajectory digests are in `baseline_check.json`.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/run.py pilot --workers 2` launched the two-placement pilot validation for open, fixed isolated count, and frozen graph modes.
- Pilot validation passed for both placements. All 576 selected open frames matched the original source frames exactly per placement. For each filtered mode, all 576 selected frames matched the saved full 16-block filtered pilot bit for bit, and the full-grid near and far pilot MSDs matched the reported values within 1e-9. Graph checks numbered 576 for each open branch and 12 for each filtered branch. The four-block pilot results are in `pilot/` and are excluded from the independent sample.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/run.py series --workers 4` launched open, fixed-I and frozen continuations for the 30 independent layouts.
- Throughput of approximately 20 seconds per placement for all three modes made it feasible to complete all 16 lag windows within the allotted time. Before calculating the complete sample summaries, added a `--remaining` switch to select the other 12 blocks, 1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14, using the same source RNG replay and a separate output directory. The initial four-block calculation is retained for comparison. This expansion was made after viewing partial per-map output and should be understood as exploratory.
- `sed -n '1,250p' PC-1353/src/mc.py` verified that matched seeds use the same assigned lattice sites and differ in the displacement of the pinned anchors.
- `cat PC-1353/.private/runs/pilot-off/T1/branches/isolated-16x144/complete.json`
- `ps -u "$USER" -o pid,pcpu,pmem,etime,stat,args` checked running processes.
- The initial four-block calculation completed for all 30 layouts and all three modes. Initial results are in `series/`, `series_rows.csv`, and `summary.csv`. All open coordinate and cached-graph audits and all filtered endpoint/diagnostic graph and independent energy audits passed.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/run.py pilot --workers 2 --remaining` launched the additional pilot validation.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B PC-1353/branch_study/summarize.py` produced the exploratory four-block summary, using 20,000 bootstrap samples and seed 135350, alongside t intervals with 14 degrees of freedom.
- `python3 -c 'import sys,numpy,scipy; print(sys.version); print("numpy",numpy.__version__); print("scipy",scipy.__version__)'` gave Python 3.10.15, NumPy 2.0.1, and SciPy 1.14.1. `g++ --version` reported Ubuntu 10.5.0.
- The 12 additional pilot blocks passed for both placements. Each 1,728-frame open continuation matched the source exactly and every filtered frame matched the corresponding stored full 16-block pilot. There were 1,728 open cached-graph checks and 36 Qhull checks per filtered branch.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/run.py series --workers 4 --remaining` launched the remaining 12 blocks for the 30 independent layouts.
- `rg -n -A90 'Census census|Census\\b|isolated' PC-1353/src/mesh.hpp` inspected the isolated-component count and kinetic veto predicate.
- `du -sh PC-1353/branch_study` and `find PC-1353/branch_study/series_remaining -name complete.json | wc -l` monitored output size and progress.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B PC-1353/branch_study/verify.py --pilot-only` checked that the four-block and 12-block particle-weighted sums combine to reproduce all 16 published pilot near and far MSDs within absolute error 4.44e-10.

Early diagnostic from the initial four blocks, before the remaining blocks finished. The mean paired offsite-versus-lattice interaction for fixed isolated-component count was -0.04463 with t95 [-0.09973, 0.01047]. The corresponding frozen-graph interaction was +0.14474 with t95 [0.08129, 0.20819]. These exploratory numbers are superseded by the complete 16-block estimates when available. The sparse open offsite near-minus-far MSD was -0.06729 with t95 [-0.14731, 0.01272], so this sample does not establish an absolute positive near-pin excess.

The additional 12-block calculation completed for all 30 layouts and all three modes. Together with the initial 4-block calculation this covers 16 non-overlapping 16τ segments for every realization. All open frames, reconstructed graphs, filtered diagnostic graphs, component-count constraints and energy checks passed. The 180 stored branch records cover 30 maps, three modes and two block subsets.

- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B PC-1353/branch_study/summarize.py --full` combined the two block subsets by particle–segment sums and counts. It generated `summary_full.csv` and `series_rows_full.csv`.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 15 python3 -B PC-1353/branch_study/verify.py` independently reread all 180 saved branches, verified their file digests, endpoint MSDs, event and veto accounting, and endpoint energy changes. The maximum energy error was 7.84e-11. See `verification.json`.
- `cat PC-1353/branch_study/summary_full.csv`
- `sha256sum PC-1353/branch_study/branch_sparse.cpp PC-1353/branch_study/branch_sparse.so PC-1353/branch_study/run.py PC-1353/branch_study/summarize.py PC-1353/branch_study/verify.py` recorded the final sources and binary. Their respective hashes are 327ba7cb4090065d0e0f600f92a6b7a9084eb103711a1b6e8d7a6c09a390a229, fc6c2f34107eb978f939e47608d399ce77327514f04b00d54c15f112afbee50e, 553a8f1226f1bd2d14ccd4323827111d17cfab4788457ef2ddd569ec1ccbf0d1, 67a55aabe8f309b302a7c850574c45d682c6c04be7f082dfc25ed56306ba2fe3, and 244b33b0b02216df533b9e5653fae011fb623ebfc756ba05f14406b20ef38a58.
- `du -sh PC-1353/branch_study` reported 104 MB before this final documentation update.
- `env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B PC-1353/branch_study/summarize.py > PC-1353/branch_study/summary_four.log` regenerated the four-block tables with the final summary script.

The final results, equations, tabulation and reproduction instructions are in `results.md`. The full-grid paired offsite-versus-lattice differences of open minus restricted near-minus-far MSD are +0.01777, t95 [-0.01253, 0.04807] for fixed isolated count and +0.16781, t95 [0.09847, 0.23714] for frozen connectivity. The fixed-count estimate has substantial origin sensitivity, the broad frozen graph restriction affects paths beyond isolated 5–7 components, and neither result determines the cause of the experimental solid-phase excess.

## 2026-12-31 14:37–14:38 UTC · Clean offline review

Used `git checkout-index --all --prefix=ABSOLUTE_TEMP_DIRECTORY/` to populate an empty private directory (445 files). With the same Python and thread limits, `python3 -B src/review_pairs.py` produced byte-identical check_output.txt (6,022 bytes, SHA-256 d935043670c26fda09a7ccab1bdd7e2f06d23982c9bfd07ad8da6b7fcc8deaa2). `python3 -B src/check_event_aggregates.py` reproduced the saved aggregate.json and proportions.csv byte for byte from the tracked events. Independently compiled src/mc.cpp, src/branch.cpp and branch_study/branch_sparse.cpp in that copy with `g++ -std=c++17 -O3 -fno-math-errno -ffp-contract=off -fPIC -shared -Wall -Wextra SOURCE -o OUTPUT.so`. All three builds passed. The clean-copy test uses the tracked block and event data. Full simulation and direct endpoint checks above used the private production caches. Verified local document links, all official issue labels and `git -c core.whitespace=cr-at-eol diff --cached --check`.

## 2026-12-31 14:46 UTC · Submission search and public materials

Rechecked both spellings of the problem number in GitHub issues across all states. The official short index returned 10,426 accepted results. The exact issue and accepted-result matches were both empty. The adjacent result had no edges or thread membership in the refreshed graph. [Pre-submission queries, timestamps and hashes](prior_work_20261231.json) include both searches. The public snapshot preserves the scientific work log, including failed runs and exploratory analyses. Local interpreter paths are rendered as python3, project paths are relative and session identifiers are omitted. Historical commit IDs in this log refer to the local research repository. Session exports, downloads and caches are kept locally. The [README](README.md) gives the portable commands.
