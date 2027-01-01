# PC-1910 — Distinguishing extrapolation from interpolation in crystal energy prediction

## 2026-12-29T16:23:51+00:00 · Local project initialization

The coordinating session read the [official participation rules](https://openrsi.foundation/openrsi-physics/join.txt) and fetched the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-001910/). The official search export lists expert review and 0 direct accepted results. The coordinating session checked the contributions list and research graph. The downloaded export files matched the SHA-256 values in the 7,759-result manifest. These are time-specific observations.

The following read-only requests reproduce the initial checks. The coordinating session batched them with curl -fsSL --parallel --parallel-max 6 --max-time 80 --retry 2, caching each response separately. The shared cache is local and excluded from this repository.

~~~sh
curl -fsSL 'https://openrsi.foundation/openrsi-physics/join.txt'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/commons/p/PC-001910/'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons/p/95.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons_contributions.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/records/index.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/records/graph.json'
curl -fsSL 'https://openrsi.foundation/openrsi-physics/data/commons/export/manifest.json'
curl -fsSL 'https://api.github.com/search/issues?per_page=100&q=repo%3AOpenRSI-Foundation%2Fphysics-commons%20is%3Aissue%20%22PC-1335%22%20OR%20%22PC-6824%22%20OR%20%22PC-1910%22'
~~~

The all-state GitHub query returned 8 hits across three labels, including incidental number matches. Exact-title matches for this problem follow.

- https://github.com/OpenRSI-Foundation/physics-commons/issues/13890 — [PC-1910] Solution: Matched formula tests of crystal error at low site coverage
- https://github.com/OpenRSI-Foundation/physics-commons/issues/4734 — [Challenge] PC-1910: Crystal formation energies do not identify site-level errors by environment coverage

Initial stage only. Reproduce relevant baselines before attempting improvements. Keep the research and issue draft local.

## 2026-12-29T16:26:49Z–16:39:55Z · Source and priority screen, untouched baseline

All times below use UTC (local date 2026-12-30, UTC+08). All commands use the PC-1910 repository root. Started at cf08ca3. Local read-only copies under ../research/cache were used first. Refetched join.txt, the canonical problem page, its [JSON shard](https://openrsi.foundation/openrsi-physics/data/commons/p/95.json) and [solution form](https://github.com/OpenRSI-Foundation/physics-commons/blob/main/.github/ISSUE_TEMPLATE/submit-solution.yml) via curl -q -sSL. The first sandbox curl returned DNS error 6. Subsequent public GETs used the network-enabled command runner. Page, rules and form matched the initial copies byte-for-byte. The refreshed problem record matches the initial one. Verification is expert, no checker or files field. Two public HF directory probes for OpenPhysics-Bench/physics-commons-tasks/tree/main/tasks/PC-001910 timed out. No access request or terms acceptance. The [old wording](https://github.com/OpenRSI-Foundation/openrsi-physics/blob/eff23399c00cbb49733b55f87e30d6e9224d9e7c/data/commons/p/95.json) was recovered via the GitHub contents API after raw host timeouts.

Search commands (same prefix for each argument line)

~~~sh
python3 ../research/cache/find.py --site ../research/cache --show PC-1910
# --cites PC-1910 | arXiv:2406.06489 | 10.1038/s41586-023-06735-9 | 10.1038/s43246-024-00731-w | '#13890' | '#4734'
# -n 5 --kind result crystal formation energy out of distribution graph neural networks local environments
# -n 5 --kind result GNoME JARVIS polymorph crystal energy interpolation
# -n 5 --kind problem reduced formula holdout graph neural network extrapolation crystals
# --show PC-6824, PC-6825, PC-1908, PC-1909, PC-1911, PCR-7399 (one at a time)
~~~

The keyword index had many broad matches. Also searched accepted.json (7,703 solutions), index.json (3,431 problems), graph.json (899 threads) and results.json by exact label, topical strings and problem index. No PC-1910 accepted row, record or thread in that snapshot. Graph thread n values are indices, so searching those as issue numbers gave a spurious match for 7399. The 7,759-result local export returned only problem hits for the source citations. Missing local shards 55 and 365 were fetched into .cache/ref. PC-6824 and PC-6825 hold out elements. PC-1908/9 and PC-7309 address stability or relaxation. PC-1112 concerns synthesizability. Read [PCR-7399](https://openrsi.foundation/openrsi-physics/commons/r/PCR-7399/) and the [pinned README](https://github.com/xiaohuang-6/pc-1112-crystal-synthesizability/tree/e740e1d755b159fea675546efea1234f2fb9576e) for its different nucleation problem. A contributions refresh timed out mid-response at 10,335,735 bytes. Incomplete responses are excluded.

All-state GitHub Search API with repo:OpenRSI-Foundation/physics-commons is:issue and ["PC-1910"](https://github.com/OpenRSI-Foundation/physics-commons/issues?q=%22PC-1910%22) returned six hits, two relevant. Also searched the padded id OR PC-6824 OR PC-6825 OR JARVIS-DFT OR GNoME, and "formation energy" AND "crystal". Read the relevant issues and baseline comments. [#13898](https://github.com/OpenRSI-Foundation/physics-commons/issues/13898) tests elemental holdouts. [#11638](https://github.com/OpenRSI-Foundation/physics-commons/issues/11638) discusses synthesizability. [#4734](https://github.com/OpenRSI-Foundation/physics-commons/issues/4734) was upheld Dec 22, live Dec 24. Antisymmetric transfer preserves the total while reversing local residual assignments. We use whole structures only. [#13890](https://github.com/OpenRSI-Foundation/physics-commons/issues/13890) was open with intake acknowledgment only. Read all five [pinned materials](https://github.com/QingyunQian/OpenProblemHunter/tree/ec833355b999802746dd0a14da7a9ca25314a3e7/problems/materials/PC-001910-matched-coverage). All five Git blob IDs matched the pinned contents response after correcting a local command containing an invalid literal NUL. SHA-256 checks in scripts/baseline.py.

Read [Li et al., arXiv v1](https://arxiv.org/pdf/2406.06489) from the PDF via pdftotext -layout, especially Fig. 5d,e, discussion, methods and availability. The ≥5 generalization curves concern ALIGNN on MP and OQMD. The authors use crystal representation overlap and discuss interpolation. Their Zenodo 8200972 metadata returned HTTP 403 and a DataCite lookup returned 404. Both Nature pages and the GNoME publisher PDF request returned an unavailable page. Read [Merchant et al., full text](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10700131/fullTextXML) through Europe PMC, especially composition-based hashing, modelling and scaling figure methods. They use disjoint formula hashes, and Fig. 1e tests AIRSS relaxations. The [public GNoME repository](https://github.com/google-deepmind/materials_discovery) describes a near-hull release. No claim of reproducing their full internal training runs. [NIST](https://www.nist.gov/publications/joint-automated-repository-various-integrated-simulations-jarvis-data-driven-materials) describes JARVIS. The [JARVIS loader](https://jarvis-tools.readthedocs.io/en/develop/_modules/jarvis/db/figshare.html) identifies [file 38521619](https://ndownloader.figshare.com/files/38521619), 40,811,489 bytes, member jdft_3d-12-12-2022.json (208,929,736 bytes).

### Original calculation, 16:32:40Z–16:35:16Z

CPU only, nice 12, 1 BLAS thread, 40 CPU affinity, pre-run load 34.85 and 25,721,184 KiB available. CPython 3.10.15 with PYTHONNOUSERSITE=1, NumPy 2.0.1, SciPy 1.14.1. Executed the inspected original verify.py unchanged using the already downloaded file. The pinned SHA-256, 75,993 rows, functional and Cartesian-coordinate assertions passed. Seeds 93254 (permutation), 5963 (species vectors and network), 72 (4,000 paired formula draws). Fixed 4 Å radial messages and 256 random tanh features, centered ridge 0.015. Development 2,500 sites' parent structures after the 55,000 prefix, q=.75. Binary and quarter bins, strict 0.10 eV/atom success. Wall 155.94 s, maximum RSS 1,874,924 KiB. Commands equivalent to

~~~sh
export PYTHONNOUSERSITE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JARVIS_DATA_DIR=.cache/data TMPDIR="$PWD/.cache" XDG_CACHE_HOME="$PWD/.cache" CUDA_VISIBLE_DEVICES=''
nice -n 12 /usr/bin/time -v -o private-cache/13890-resource.txt python3 -B -u .cache/13890/verify.py > evidence/baseline/13890-run.txt
diff -u .cache/13890/check.txt evidence/baseline/13890-run.txt
python3 scripts/baseline.py --fetch --compare evidence/baseline/13890-run.txt > evidence/baseline/13890-diff.txt
~~~

Only the threshold differed, 0.48013882282362513 versus 0.4801388228236245 (absolute 6.10623e-16). All other 20 lines were byte-identical including 12 matched contrasts, all quantiles, counts, five-decimal MAEs, four-decimal success proportions and five-decimal paired bootstrap summaries. Among 463 structures and 157 formulas, high-bin successes were 2/19 at 20k and 2/18 at 55k. Five formulas crossed both times, with zero successes in both bins at both sizes. See evidence/baseline/13890-run.txt for every printed number. This replicates #13890 and establishes the starting point.

Read the official trace guide and converter from ../research/cache. scripts/record_tools.py appends original timestamped calls/results for the active session to ignored, permission-restricted private-cache/trace. No prompt or private reasoning is exported. Later public excerpts require further redaction and review. The tool log includes discovery, failed requests and corrections. An independent static review was assigned to prior_audit.

## 2026-12-29T16:41:00Z–16:49:19Z · Geometry-only survey and prospective choices

Committed prior recovery as 7b126cb, including the independent static memo. The prior audit predicts disjoint success formula sets at the two sizes and nine persistently high rows on common binary support. Their own tool events were archived at private-cache/trace/prior_audit.jsonl. Recovered the full official contributions response (33,010,223 bytes, 7,761 solutions, zero on PC-1910). The separately refreshed export manifest counts 7,759 and is evidently from a different update. Rechecked the preprint/journal relationship via [OpenAlex](https://api.openalex.org/works/https://doi.org/10.1038/s43246-024-00731-w).

Commands use the same isolated CPU environment as above. Two short schema probes failed due to shell quoting and were corrected. A stale metadata path, a task-specific Matbench page and an MP methodology page returned 404. The first raw matminer request timed out, the GitHub metadata API succeeded, and a later history lookup was rate limited. The public [matminer dataset metadata](https://api.github.com/repos/hackingmaterials/matminer/contents/src/matminer/datasets/dataset_metadata.json) (Git blob adf353223dbb9f9cc833ca67a08592b46033deb5) and the [benchmark dataset table](https://hackingmaterials.lbl.gov/automatminer/datasets.html) give the MP archive, count, filters and units. SHA-256 dedcb1d4ba2e3e50dbdd45ba5bc647a00e9c2bcf8f8bf556dc8e92caa39eb21f matched the 166,734,239-byte download. Checked structure/e_form schema only. [JARVIS form_enp](https://github.com/usnistgov/jarvis/blob/master/jarvis/analysis/thermodynamics/energetics.py) uses a cell total, elemental chemical potentials and rounding. The [unary table](https://github.com/usnistgov/jarvis/blob/48d2921e423626a63e544a4d51889bc5bf5b9a95/jarvis/analysis/thermodynamics/unary.json) history points to 2021-05-17. The [GNoME data guide](https://github.com/google-deepmind/materials_discovery/blob/main/DATASET.md) recovered through the API documents a near-hull subset and MP-based elemental references. Downloaded its public summary to check repeated formula support. The Figshare metadata hostname failed DNS, although the original data download succeeded.

~~~sh
nice -n 15 python3 -B -u scripts/structures.py > evidence/baseline/geometry-survey.txt
~~~

75,993 distinct JIDs, 785,620 sites, all 89 elements already present at 20,000 for each split. The ≥5 test has 463 rows and 157 formulas. The exactly-four test has 4,064 rows and 1,238 formulas. For the actual development set (after 55,000), train/dev formula overlaps are 1,036 and 1,054 respectively with the 55,000-fit. The displayed next-2500 survey after 20,000 is a diagnostic only. Neither test overlaps training. No additional predictor scored yet. Locked the prospective tasks, model settings, subgroup thresholds, persistent comparisons and diagnostics in protocol.md.

## 2026-12-29T16:50:15Z–17:00:44Z · Protocol 4786cbe, site reconstruction, local V6 package

The coordinating session identified the local official package. At 16:57:27Z read its complete five-file tree under ../datasets/physics-commons-git/tasks/PC-001910/ with rg --files --hidden, cat and sha256sum. environment/task/task.md and instruction.md both hash to 323d75a181d143247bc1ca04170305a48f302acaea5fd5a44ab81c1cfe6dde21. The exact problem paragraph, all source URLs and the settled paragraph matched live shard 95 by string checks. tests/README.md SHA-256 8e0e3119e8ae97c9508199e36399e466763c616371a1ea5befd134ef3a1c268a, task.toml v1.0.0, verification_type V6 and has_checker=false. environment/Dockerfile describes a common checker image. The task includes no evaluator, input archive or additional analysis restriction. Expert review requires a complete derivation, source relation, data and reproduction steps. The earlier timed-out HF probes are superseded by this local read.

The pinned public unary file raw link timed out. Used the matching GitHub API blob 9292342f9d6aee11c51b890e3f225aa655900c9f (SHA-256 c1072ce55297a814774e8d151cf5160b38eb88f13930be29917d2e95f1ecc583). The GNoME [summary CSV](https://storage.googleapis.com/gdm_materials_discovery/gnome_data/stable_materials_summary.csv) and [reference file](https://storage.googleapis.com/gdm_materials_discovery/gnome_data/elemental_references.json) were fetched for support screening, with no use of their energy columns so far. GCS generation 1733766213874196 and 1733766212055966 respectively.

All timed jobs below used nice -n 15, /usr/bin/time -f 'elapsed_s %e user_s %U sys_s %S maxrss_kib %M exit %x', the one-thread environment above and Python flags -B -u. The memory and CPU checks preceded launches. Load ranged from roughly 28 to 42 on 40 CPUs with about 21–25 GB available. At most two single-thread numerical runs active. No GPU. File hashes and unedited per-run output are retained locally.

~~~sh
python scripts/structures.py M > evidence/baseline/mp-geometry-survey.txt
python scripts/graphs.py J > evidence/baseline/graph-j.txt
python scripts/graphs.py M > evidence/baseline/graph-m.txt
python scripts/coverage_sites.py J > evidence/coverage/J.txt
python scripts/fit_inputs.py J > evidence/fits/frozen-J.txt
python scripts/learn.py J > evidence/fits/learn-J.txt
python scripts/coverage_sites.py M > evidence/coverage/M.txt
~~~

Streamed Matbench JSON in bounded chunks, verifying ordering, unit occupancies and the 132,752 rows. M5 has 3,265 crystals in 976 repeated formulas. M4 has 14,420 crystals in 4,111 repeated formulas. All 84 species occur in each train prefix. Independent graph construction used sparse within-cell element indexing and counted 13,747,584 J and 69,478,840 M directed edges. Wall/RSS 108.56s/1,374,716 KiB and 303.17s/1,076,104 KiB respectively. Stored graph matrices in .cache/features, including no labels.

J coverage ran in 44.76s, max RSS 320,964 KiB. J5 threshold 0.4801388228236252, minimum test threshold margin 8.5156e−6 over sizes, 11/13 matched formulas and 5 common. Directly recovered 11 LL, 3 HL and 9 HH rows. J4 threshold 0.5355970578418743, 134/133 matched formulas and 82 common, 371 LL, 49 HL and 300 HH. Full row counts and numerators in evidence/coverage, exact nearest witnesses and site distances in .cache/features. The new frozen fits took 135.36s and peaked at 1,509,920 KiB. Relative normal-equation residuals below 8e−16. Their predictions are saved with row indices, prior to scoring. Started J trainable runs at 16:59:48Z and M coverage at 17:00:44Z.

## 2026-12-29T17:02:29Z–17:06:11Z · Blind review before any new scoring

The independent protocol reviewer read the locked plan and implementation without access to the results. See evidence/baseline/protocol-review.md for the exact interval normalization counterexample, composition-only gap certificate, checks and commands. Removed the private absolute working path from the memo. The agent saved its own original tool events in private-cache/trace. The reviewer identified a possible misidentification of moved checkpoints in the optional resume branch. Initial fits run from scratch. Bind identity to model, task, training size and seed and verify by weight replay before any reuse. Logged clarifications as A1 in protocol.md. M5 geometry-only output is now available. Among 3,265 test rows the two binary supports contain 116 and 152 formulas. Common support has 50 formulas, with 87 LL, 27 HL and 67 HH rows. No new test error has been computed.

## 2026-12-29T17:07:24Z–17:16:46Z · All four geometry panels and GNoME support screen

M coverage finished in 740.21s (1,182,284 KiB peak). At q=.75 the M5 threshold was 0.3334180525505748. M4 threshold 0.3298791778352607, 629/781 supported formulas and 335 common, 1,030 LL, 395 HL and 1,672 HH. All test-site threshold margins exceeded 1.38e−7. Zero test ties and zero missing centers in all tasks. The J5 trainable graph completed all seeds. The composition control and other fits were still running when B was specified.

~~~sh
python scripts/gnome_support.py > evidence/baseline/gnome-survey.txt
python scripts/fit_inputs.py M > evidence/fits/frozen-M.txt
~~~

The GNoME summary inventory (17.91s, max RSS 403,460 KiB) checked MaterialId uniqueness, the exact integer Composition field, consistency with NSites and reduction by gcd. All 554,054 compositions were distinct after reduction, including 177,392 five-species and 4,792 six-species rows. **No within-formula bin contrast is identified from this public release alone**, at any bin choices or sizes. This finding concerns the pinned public file only. The MP frozen computations started at 17:15:50Z.

Wrote scripts/contrasts.py, gaps.py and score.py for the locked comparisons, controlling access to held-out errors by a prediction and coverage manifest per task. Queried the updated accepted records for JARVIS-DFT, GNoME, crystal formation energy, atomic environment, environment coverage and Lipschitz extensions. The only matches were unrelated uses of Lipschitz extension. A public search command timed out in automatic review before execution. A smaller read-only Crossref query succeeded and identified 10.1039/C6CP00415F as a structural-matching lead. The conditional perturbation analysis B was specified before computing new errors.

## 2026-12-29T17:19:27Z · J5 prediction lock

Independent J5 graph and composition-control runs completed all 12 fits (3 seeds × 2 sizes × 2 model types) on CPU. No test labels entered these training runs. The two frozen fits were already saved. Command python scripts/score.py J5 --lock checked all 463 indices and the exact arithmetic ensemble of each triple of saved predictions. The largest within-formula spread in a composition seed was 2.38419e−7 eV/atom, and 7.94729e−8 in the ensemble. SHA-256 hashes for the seven files are in evidence/estimates/J5-lock.json. MP and J4 are still running with the previously locked choices. Screens at 17:18 UTC returned 55 GitHub hits for the combined quoted crystal-energy terms and problem labels, including the same two direct issues. A publisher response for 10.1039/C6CP00415F was blocked (403). OpenAlex provided a public arXiv link for the paper and for work on relative transport.

## 2026-12-29T17:20:44Z–17:26:57Z · First prospective scores and literature check

~~~sh
python scripts/score.py J5 > evidence/fits/score-J5.txt
python scripts/learn.py M > evidence/fits/learn-M.txt
~~~

After lock 8dc653a, the J5 join and independent interval subdivision checks passed (14.69s, 1,347,676 KiB). A direct parse against .cache/13890/check.txt matched every displayed count, MAE, success proportion, paired difference and bootstrap limit in the 12 supported frozen comparisons from the separate sparse implementation. The J5 graph ensemble had 14/19 and 14/18 high-bin hits and MAEs .0783848102 and .0759567045. Composition-only gave 11/19 and 10/18. On fixed HH rows the graph had 4/9 and 6/9, with 3/9 successful twice. Composition-only also had 3/9 twice. The individual graph seeds gave 2, 3, and 6 double hits. At .10, none of the large-gap pairs in these J5 binary comparisons were simultaneous graph hits. These are small matched supports. Wrote scripts/check_scores.py for independent raw-target aggregation and direct, uncoalesced, float64 network evaluation. Its results are pending. M frozen fits finished in 279.14s at 1,239,160 KiB, relative normal equation residuals below 2.34e−15. Started fresh MP neural fits at 17:21:37 UTC.

Downloaded and opened the following PDFs with curl and pdftotext -layout. A malformed shell search pattern containing an unmatched brace failed before a corrected search. [De et al., arXiv:1601.04077v2](https://arxiv.org/pdf/1601.04077) discuss atom matching and least-common-multiple replication (II.B, II.D). [Bubenik and Elchesen, arXiv:2411.05678v3](https://arxiv.org/pdf/2411.05678) give exactly the relative distance cost (6.1), single-measure radius (Lemma 6.15) and duality (Theorem 7.6) relevant to B. [Che, arXiv:2406.17674v2](https://arxiv.org/pdf/2406.17674) gives a general metric-pair partial transport framework. [Podryabinkin and Shapeev, arXiv:1611.09346v3](https://arxiv.org/pdf/1611.09346) introduce D-optimal query strategies, including neighborhood selection. Our theoretical application must attribute the known matching and duality results. An independent blind theory review was assigned.

## 2026-12-29T17:28:38Z–17:29:33Z · Endpoint geometry and follow-up C

The independent analysis in evidence/baseline/bound-review.md attributes known transport results, derives element-wise tail bounds, nesting checks, joint feasibility and two finite periodic counterexamples, and records its reading and tool trail. Inspected all four coverage CSVs using integer comparisons. LL × HH pairs number 21, 162, 5,341 and 97,734 in J5, M5, J4 and M4. Maximum LCM atom counts are 24, 192, 84 and 336. A single M4 formula supplies 75,166 pairs, illustrating why pair counts cannot replace crystal counts and why equal-formula checks matter. The C protocol, added after J5 and before J4, M5 or M4 scoring, fixes a within-formula reassignment control, matched ridge estimators on initial and trained hidden maps, and formula influence diagnostics. It keeps J5 exploratory for C. All three subagent tool streams have been preserved separately, together with the main tool stream.

## 2026-12-29T17:29:42Z–17:35:29Z · JARVIS training complete, J4 locked

The one-thread J trainable job finished its full 24 fits in 2,120.05s wall, max RSS 1,572,740 KiB, exit 0. CPU PyTorch 2.6.0+cu124, one intra-op and one inter-op thread, deterministic algorithms. Every final model was saved under .cache/models with its row predictions. python scripts/score.py J4 --lock validated all 4,064 rows, both sizes, all ensembles and exact zero within-formula composition spread, and wrote evidence/estimates/J4-lock.json. The new score check uses the source-data totals, fractional stoichiometry, and float64 uncoalesced inference from each saved network. Further implementation in progress includes scripts/references.py (JARVIS elemental bookkeeping), scripts/relative_cost.py (assignment primal/dual checks), scripts/reassign.py (formula reassignment and influence), scripts/sources.py (raw source digests), and bounds.md.

## 2026-12-29T17:36:03Z–17:40:56Z · Independent J checks and failed cell-total interpretation

~~~sh
python scripts/check_scores.py J5 --weights > evidence/audit/check-J5.txt
python scripts/score.py J4 > evidence/fits/score-J4.txt
python scripts/check_scores.py J4 --weights > evidence/audit/check-J4.txt
python scripts/references.py > evidence/audit/jarvis-references.txt
python scripts/reassign.py J5 J4 > evidence/audit/reassign-J.txt
python scripts/relative_cost.py J5 M5 J4 M4 > evidence/geometry/assignments.txt
~~~

The two independent checks passed on 126 J5 and 162 J4 table rows (maximum MAE difference from totals 1.28e−16 and 2.22e−16). Full-site float64 replay of all 24 networks differed by at most 8.75e−7 eV/atom from the archived float32 forecasts. For J5, three graph HH persistent successes span two formulas, with two also persistent for the composition predictor. The original frozen successes come from disjoint formulas and all four matched high successes are in Q2. On J4, 207/300 HH rows succeeded at both sizes for the graph (60 formulas), 125/300 for composition and 49/300 frozen. With the same within-formula reassignment at both sizes the expected graph HH persistent counts are 3.5 for J5 and 207.96663 for J4. This comparison uses the full LL and HH sets, conditioning on the matched formula. Counts alone give limited evidence for resolution of structural differences.

The first JARVIS reference audit **failed**. It divided optb88vdw_total_energy by the number of atoms before subtracting the reference. This interpretation has median discrepancy 2.66436 eV/atom. Although form_enp takes a total, the public archive field looks normalized already. A direct first-12-record check against formation_energy_peratom plus the public mean unary energy gave a ratio approximately 1 on 11 records, including an N=32 row. One record (JVASP-28634) differed substantially. Retain this output as evidence of the failed interpretation and investigate both conventions, including the discordant records. Original supervised fits and scoring use only formation_energy_peratom and do not use this auxiliary field.

## 2026-12-29T17:42:09Z–17:45:25Z · Field provenance and M5 lock

Public JARVIS XML records [90856](https://www.ctcms.nist.gov/~knc6/static/JARVIS-DFT/JVASP-90856.xml), [28634](https://www.ctcms.nist.gov/~knc6/static/JARVIS-DFT/JVASP-28634.xml), [103835](https://www.ctcms.nist.gov/~knc6/static/JARVIS-DFT/JVASP-103835.xml), [44786](https://www.ctcms.nist.gov/~knc6/static/JARVIS-DFT/JVASP-44786.xml) and [147142](https://www.ctcms.nist.gov/~knc6/static/JARVIS-DFT/JVASP-147142.xml) were retrieved and parsed via xml.etree.ElementTree. [NIST XML display schema](https://www.ctcms.nist.gov/~knc6/static/JARVIS-DFT/jarvisdft.xsl) lines 707–708 and 728–729 explicitly describe formation_energy and relaxed_energy as eV/atom. The [exporter](https://github.com/usnistgov/jarvis/blob/master/jarvis/db/vasp_to_xml.py), Git blob 0d06beb76083d20b7a00a2758ed254e8a1b1c7f7, lines 1079–1086, stores final_energy / num_atoms rounded to five decimal places. The current exporter was opened through its contents API after a raw timeout and 404 responses for two docs paths. The Figshare metadata endpoint returned 403. The [release metadata](https://pypi.org/pypi/jarvis-tools/json) identify a contemporaneous wheel, being checked separately. Adapted the auxiliary audit to compare both conventions.

At 17:44:40Z the MP five-plus predictors finished all seeds. python scripts/score.py M5 --lock checked the 3,265-row alignment and ensemble means. Maximum composition-only within-formula range was 2.38419e−7, or 7.94729e−8 for the ensemble. Locked before any MP scoring.

## 2026-12-29T17:47:12Z–17:49:07Z · Relative-cost checks and consistent-reference plan

The assignment run checked 21 + 162 + 5,341 + 97,734 LL × HH pairs on four tasks, including two sizes and the direct cost, and passed every nested, radius, species-tail and dual consistency test. Wall 400.33s, 1,177,284 KiB peak. Maximum dual defect 1.34e−15 or smaller in all normalized block checks. Output and formula-level tables in evidence/geometry. python scripts/sources.py --offline verified all four source hashes. After correcting a shell quote error in an inspection command, the [PyPI jarvis-tools 2022.12.11 wheel](https://files.pythonhosted.org/packages/da/7c/3299cc533cecb556b206bea0129e2078838b60da88e5a13ffcc9f50d2c7b/jarvis_tools-2022.12.11-py2.py3-none-any.whl) (SHA-256 a72c44d1754b66fe3d7131c06ecd44a5a14e89125403cfa429611fad2570eec4, archived privately without installation) confirmed the same public unary file, form_enp at energetics.py:51–72, and the per-atom export at vasp_to_xml.py:1079–1086.

~~~sh
python scripts/references.py > evidence/audit/jarvis-reference-conventions.txt
python scripts/score.py M5 > evidence/fits/score-M5.txt
python scripts/check_scores.py M5 --weights > evidence/audit/check-M5.txt
python scripts/reassign.py M5 > evidence/audit/reassign-M5.txt
~~~

The corrected reference interpretation has median discrepancy 3.70e−6 eV/atom. Even so, 13,000 rows exceed 1.01e−5, 2,032 exceed .01 and 929 exceed .10. The most discrepant unary medians include W (.55654), Pu (.48717) and Np (.40213). Matched J5 maximum differences are .00351806 and .00210085. J4 maxima .00968824 and .00483722. At least one within-formula J5 span reaches .14197. Added a full standardized-reference replication U under protocol A1, with a same-convergence-settings and a cross-source overlap check. These are additional controls motivated by the audit. MP A scoring had just produced files when U was written. Its performance numbers had not been read. The independently reviewed conditional bounds and the first English issue draft are now included.

## 2026-12-29T17:49:08Z–17:54:33Z · MP five-plus replication and an independent GNoME count

After lock 20c4e97, MP scoring, full-site weight replay and reassignment finished successfully in 34.48, 120.01 and 33.08 s. The independent score computation in evidence/audit/check-M5.txt verified all 162 rows of the bin table (max absolute MAE difference 1.67e−16) and both tolerances for persistent successes. Fully expanded float64 network replay differed by at most 2.494e−6 eV/atom from the actual float32 predictions. The 3,265 repeated-formula rows represent 976 formulas. In the high group the graph attained 105/222 and 195/254 below .10, with MAEs .13700945 and .09196700 on 116 and 152 supported formulas, respectively. On 50 common formulas there were 87 LL, 27 HL and 67 HH. Graph persistent counts were 58 LL and 32 HH (20 HH formulas). On HH there were 24 composition successes, 19 shared with graph, and 35 frozen successes. Reassigning both forecasts together within LL ∪ HH of each formula gives mean 33.38961, SD 1.63878, range 28–41 and 20 individually inevitable graph successes. The fixed graph high-minus-low equal-formula MAE differences were .087999 and .077980 eV/atom. Of 19 fixed pairs at least .20 apart, none met .10 on both members at both sizes. Integrated results on 349 eligible formulas gave a change of −.010832 [−.018149, −.003352]. Results are conditional on this release and particular split.

Ran python scripts/check_gnome.py > evidence/audit/gnome-fractions.txt (32.48 s, 124,708 KiB). The second parser uses the provided site counts to create exact fractional vectors independently of the previous integer reduction, and also counts native strings. All three methods found 554,054 distinct compositions in 554,054 records, including 182,184 with ≥5 species. Hence this specific stable summary supports zero same-formula cross-bin comparisons for any coverage rule. Checked the coordinating session's local task package again. The expert-review instruction agrees with the previously recorded V6 classification. Updated private timestamped tool archive via python3 scripts/record_tools.py.

## 2026-12-29T17:54:51Z–18:02:20Z · Conditional scales, U prefixes and a new independent diagnostic

~~~sh
python scripts/uniform.py > evidence/audit/uniform-training.txt
python scripts/scales.py J5 J4 M5 > evidence/geometry/scales-J-M5.txt
python scripts/basis.py J5 J4 M5 > evidence/fits/basis-J-M5.txt
~~~

The uniform target build validated split identities and used the atom list and a compensated sum of public references for just the training rows (29.92 s, 1,483,312 KiB). In U5, 237/20,000 and 672/55,000 labels shift by more than .10 eV/atom. For U4 these counts are 281 and 701. Prefix digests are in the output. Implemented geometry sharing J↔U, explicit reference-file hashes, checks for stale prefix shape and invalid values, and independent Decimal-based target recomputation for U. The original resume option compared an input digest but lacked an explicit seed/size tag. All A fits are fresh with no resume. After the last MP model family's input digest was printed, extended the checkpoint digest with the full task/size/model/seed tag, versions and source code, and made resume replay the saved network. Earlier weights remain available for prediction verification. Earlier checkpoints are incompatible with the revised optional resume. The actual training and inference operations are identical.

The first B residual calculation passed (70.28 s, 1,384,420 KiB). Across fixed LL × HH pairs the graph median of per-formula mean |residual gap|/W went from .25109 to .17585 on J5, .06203 to .06140 on J4 and .17324 to .13463 on M5. The maximum increased on J4 (1.47757 to 1.57173), despite a smaller mean gap. See bounds.md for the precise hypothesis, units and sharp two-row slack version. C's matched readouts are in progress. The first attempt to set a convenience commit wrapper failed its own input guard. The guard was corrected before git add. One JS template escape error was corrected before writing the bounds addendum. No run or file changed in those failed calls.

At 17:59 UTC opened the coordinating session's ../research/verification/PC-1910/{within_bin.py,within_bin.csv,log.md} read-only, verified the reported SHA-256 values a0303a55f51edc65bcb50a01ca1ec204029e32f9253edccaeabca384016ee08e and 354c550a9bbf721727d131ec952273cbb111d80fbcbe924b09ac2ee8aadbdf1c for the first two, and inspected the algorithm and reported tables. This audit's native outcomes are known before our independent implementation. It reports two-size extreme ordering 12/41 graph versus 27/41 frozen in J4 HH and sensitivity to span. Follow-up D records the exploratory status. Confirmed in the contemporaneous PyPI wheel that energetics.py:72 rounds the per-atom formation field to five decimals and vasp_to_xml.py:1086 rounds the relaxed field to five. A plain extracted exporter path probe missed because the file is inside the wheel. Two process-list probes returned no matches across command sessions. Tool-session IDs and output growth track our own jobs instead. The later storage and rounding check must verify each actual input. All checks use the same local working directory and no submissions.

## 2026-12-30T03:20:41Z · Model switch and resumed checkpoint audit

The primary research session resumed after a model interruption under GPT-6.1 Terra with ultra reasoning. Earlier GPT-6.3 Astra persistent results, commands and tool archive remain intact. At resume, HEAD was 771b968, with the post-MP results and GNoME count committed. No training, scoring, or audit process was running. Uncommitted files are the U-prefix builder, B/C outputs and code changes, and the last M4 fits. The next checkpoints will preserve these files before further modifications. Three independent Terra ultra audits were started for the coordinating within-bin diagnostic, the U target path, and delivery documents. All work remains local to PC-1910.


## 2026-12-30T03:20:41Z–03:26:xxZ · Terra resumed M4 verification

After the model switch, no process from the interrupted M4 fit was running. The saved M4 graph and composition files were complete for both prefixes and all three seeds. A first M4 lock command was intentionally retried after a shell invocation error: placing environment assignments directly after /usr/bin/time produced exit 127 before Python started and wrote no result. The corrected command used env assignments and passed.

The M4 lock, full score, raw-target/float64 weight check and reassignment all passed. The independent checker reported maximum bin MAE discrepancy 3.89e-16, zero composition structural spread, and full-site replay within its existing tolerance. On the 5+ secondary panel the graph reached 2,128/2,433 and 2,201/2,491 high-bin rows below .10 eV/atom, with MAE .05404915 and .04999276. On the fixed 335-formula support it reached 1,495/1,672 and 1,566/1,672. The same rows succeeded at both sizes for 1,471/1,672 graph rows, 1,267 composition rows and 691 frozen rows. The graph fixed high-minus-low MAE was −.01576865 and −.00815709 eV/atom under pooled crystal means. The all-cutoff exposure diagnostic used 1,624 formulas and 228,237 positive pairs, with graph change +.00068013 [−.00267430,.00409835]. Reassignment of persistent graph high rows has expected 1,467.15 at 20k, 1,535.73 at 55k and 1,437.49 jointly, with 238, 276 and 238 individually inevitable counts in the respective summaries. The fixed residual-gap lower-scale diagnostic produced graph median per-formula K .08802 and .07503, with pair maxima 3.05870 and 3.00740.

Commands and output files are evidence/fits/score-M4-lock.txt, evidence/fits/score-M4.txt, evidence/audit/check-M4.txt, evidence/audit/reassign-M4.txt, evidence/geometry/scales-M4.txt and the corresponding private-cache/*.time files. The corrected M4 results were committed at the next local checkpoint.


## 2026-12-30T04:15:47Z–12:16:22Z · Review audit and interrupted U training

Read the refreshed local cache check-20261230T033126Z. The second #13890 comment is dated 2026-12-30T02:23:59Z and asks for a <=4-element held-out MAE, a composition-only control and coverage-quantile sensitivity. Saved exact issue and discussion bodies with source SHA-256 values in evidence/audit/review-13890-thread.{md,json}. The independent scripts/review_13890.py run used native JARVIS labels and locked predictions only. It reproduced the reviewer central-element-fraction ridge at 5/19 and 4/18 with MAE .26036963 and .30305120. Those values are attributed to the reviewer's requested control. Full J4 test MAE is .09195973/.07164540 for the graph ensemble at 20k/55k, .13563186/.10967299 for the trainable composition control, and .31417702/.31280244 for the frozen ridge. The Li et al. Table I JARVIS random-split values are retained as a non-identical descriptive reference. The q=.5,.6,.7,.75,.8,.9 scan shows the original frozen ridge has zero 20k high-bin successes away from q=.75, while graph and composition results vary with sparse support from 1 to 11 formulas. The complete tables and interpretation are in evidence/audit/review-13890-analysis.md, review-13890-full-mae.csv and review-13890-thresholds.csv. The initial CSV writer used a literal backslash-n terminator, producing one unreadable row. This was corrected and the outputs rerun. The failed output remains in the tool trace and did not enter Git.

The Terra within-bin audit independently replayed the coordinating script byte-for-byte. It verified native arithmetic, strict ordering tests, permutation weights and all 118 complete-permutation assertions. It found a five-decimal rounding envelope ambiguity for J4-HH C5CdH6O4, J4-LL B2H8KNa and J5-HH C6CuFeK2N6, plus a J5 C6 tied high endpoint. The relaxed per-atom field is valid for difference diagnostics. J4 aggregate flags are unchanged, while the sparse J5 HH frozen extreme result changes from 2/3 to 1/3 under relaxed gaps. Details are in evidence/audit/within-bin-review-terra.md.

The Terra U audit verified the wheel, archive and unary hashes, per-atom unit convention, target hashes, row split and Decimal arithmetic. It found the four frozen U CSVs valid but still unlocked. U graph/composition training then started from scratch. A user steering message interrupted the process at U5-55000 graph seed1910 epoch 40. U5-20000 graph had already saved its CSV and all three model archives. No U5-55000 prediction or any U composition/M4 output was written by that interrupted process. The zero-byte private-cache/learn-u.time reflects the interruption. The next run will use --resume, which now verifies task, prefix, model, seed, software versions and saved-weight replay before accepting a checkpoint.


## 2026-12-30T04:21:52Z–05:01:02Z · Unified-reference U completion, C extension and official refresh

The interrupted U run was resumed with --resume. Existing U5-20000 graph checkpoints were accepted only after task/size/model/seed/version digest and saved-weight replay. The resumed run completed all missing U5/U4 graph and composition fits in 1,368.48 s, one CPU thread, max RSS 1,640,584 KiB. U5/U4 locks, full scores, independent expanded float64 checks and same-formula reassignment all passed. U5 fixed q=.75 high graph hits were 13/19 and 13/18, composition 11/19 and 11/18, frozen 2/19 and 2/18. Persistent HH rows were 2 graph, 3 composition and 0 frozen. U4 fixed high graph hits were 319/428 and 331/400 on the binary panels, with 212/300 persistent HH rows, composition 122/300 and frozen 53/300. U4 high graph MAE was .08579888 and .06570148, and U5 .07939062 and .07989432. The complete outputs are score-U5.txt, score-U4.txt, check-U5.txt, check-U4.txt, reassign-U5.txt, reassign-U4.txt and evidence/results/U{4,5}.

scripts/compare_references.py independently compared native and U predictions. Native-to-U target median absolute shifts were 8.2687e-6 eV/atom for J5 and 5.2397e-6 for J4. J5 had 38/463 and J4 95/4064 shifts above .1 eV/atom. At J5 q=.75 the graph high MAE changed .07838481→.07939062 at 20k and .07595670→.07989432 at 55k. At J4 full-test graph MAE changed .09195973→.09171410 and .07164540→.07131060. Prediction shifts were also measured because retraining changes the model, so these comparisons combine target convention and refitting effects. The U convention uses the same published relaxed per-atom field and unary table, not a new DFT calculation.

Protocol C was extended to M4. scripts/basis.py M4 produced initial and trained hidden-map readouts with replay discrepancies below 1.84e-6. The first score_basis attempt failed because gaps.py assumes graph/composition/frozen columns. That failure did not alter files. A corrected scripts/score_basis.py scored only initial/trained columns. On fixed M4 support, trained readout MAE was .0589723/.0395766 for high rows at 20k/55k, versus .2316862/.2434198 for the initial basis. Persistent HH strict hits were 1,388/1,672 trained versus 872/1,672 initial. This is a conditional common-readout control, not a causal ablation.

At 2026-12-30T04:33–04:35Z, the official refresh was attempted in the sandbox and failed DNS resolution. The same read-only GETs were retried with the approved network runner. join.txt, the frontend root, the data JSON shard, GitHub issues 13890, 13898, 4734, their comments, and the full-state PC-1910 search were saved under .cache/official-refresh-*. The direct /commons/p/PC-1910/ path returned 404, while the root/hash frontend and data JSON were available. Fresh GitHub state is issue 13890 open, updated 2026-12-30T02:24:01Z, labels type:solution/no-checker/needs-changes, with two comments. Issue 4734 is closed and challenge-upheld. These GETs were read-only and remained local.

The Terra document audit is in evidence/audit/docs-review-terra.md. It confirms the V6 expert-review task package, has_checker=false and the remaining README/issue gaps. The within-bin Terra report was updated after the earlier commit and must be committed at the next checkpoint.

## 2026-12-31 15:25–15:42 UTC · Accepted revision and paired-gap extension

Resumed the local PC-1910 research under Codex. Read `../research/cache/join.txt`, the local official `PC-001910/environment/task/task.md`, the refreshed `round3-20261231` issue, comments, results, graph and index, and the prior locked J/U/M research. The local rules require preserving the session and an optional Discord invitation. No new network request, posting, push, or third-party contact was made in this session. Copied the parent session's read-only refresh summary and current issue/comment bodies into `evidence/audit/prior-1910-20261231.json`, `issue-13890-20261231.json` and `comments-13890-20261231.json`. Their SHA-256 values are `a8f4c51e8c28ba94e07306fba58bdea54ac2f09518e0eed965de3a0597abf962`, `f9d5af76212a6e137c5bca71a79c8bd2f7a871aba503d3c49bf4b4e543d44841` and `db3d9db220bc5665d713a0ef9e85bcd70de6bf7f426d746da5cc05de6bae56e5`. The latter two match the refreshed index. GitHub issue #13890 was accepted December 31 and now points to revision b2a907b738a1666e82d9cc463326ff950268c8d9. It reports an end-to-end site network with held-out at-most-four-element MAE 0.09009 and 0.05488, and paired high-minus-low intervals [−0.11416, 0.00678] and [−0.06256, 0.01429]. Its revised source files were not present in the local refresh or prior local caches. Consequently no replay of that revision was claimed. The older ec833355 version's 12-row printed-digit reproduction remains in `evidence/baseline/13890-diff.txt`.

Read-only investigation used `cat`, `ls`, `find`, `rg`, `git status`, `git log` and small Python CSV/JSON readers on `PC-1910/`, `research/submission-refresh/round3-20261231/`, `research/verification/PC-1910/`, and `datasets/physics-commons-git/tasks/PC-001910/`. An initial broad `rg --files` printed a truncated result and `git status` at the workspace root failed because only the PC-1910 directory is a Git repository. A compound listing also stopped at an absent `submission/` directory. No data was changed by those probes. A later system `python3` probe for NumPy failed because that interpreter has no NumPy; the standalone final check intentionally needs only the standard library. A first `apply_patch` attempt to delete and recreate README in one patch failed with `multiple operations target`; the subsequent document write succeeded.

The primary U5 and M5 model predictions, coverage and data splits were already computed and locked in earlier sessions. The present exploratory extension keeps those inputs and their sizes unchanged. Source extraction and label hashes were created with the following commands, with single-thread environment variables and CUDA disabled. The initial invocation used `--write`, while the source audit later omitted it and required byte identity.

```sh
cd PC-1910
export PYTHONNOUSERSITE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=''
/path/to/swift/python -B -u scripts/export_pair_labels.py --write
python3 -c 'import hashlib,json,pathlib; p=pathlib.Path("evidence/pairwise"); names=("labels-J5.csv","labels-M5.csv"); (p/"label-hashes.json").write_text(json.dumps({n:hashlib.sha256((p/n).read_bytes()).hexdigest() for n in names},indent=2)+"\n")'
/path/to/swift/python -B -u scripts/pairwise_validation.py --write
/path/to/swift/python -B -u scripts/independent_pair_check.py
/path/to/swift/python -B -u scripts/overlap_sensitivity.py
/path/to/swift/python -B -u scripts/export_pair_labels.py > evidence/pairwise/source-audit.txt
PYTHON=/path/to/swift/python sh scripts/check_pairwise.sh > check_output.txt
sh scripts/check_pairwise.sh > evidence/pairwise/check-system-python.txt
```

`/path/to/swift/python` represents the user's configured swift Python, version 3.10.15. System Python 3.10.12 also passed the standard-library replay, and its output differs from `check_output.txt` only in the printed version. `export_pair_labels.py` verified the original archive hashes and reconstructed the 463 JARVIS and 3,265 MP test labels, IDs, formulas and atom counts. U5 values are derived from the archived per-atom relaxed field and the fixed unary references. See `evidence/pairwise/source-audit.txt` for its complete output. The small label SHA-256 values are `622f97fad7295fd97e62e5119b130e6ffd74d03847a66e51ea9d72d4d0258ed1` (J5) and `9894d4702bfa610e99f0189b6105855137a792d255d2b26fa5e69f367a558e9f` (M5).

The first result files were preserved as `per-formula-exploratory-v1.csv` and `summary-exploratory-v1.csv` when adding fixed-bin whole-crystal and difference-in-differences outputs. The final `pairwise_validation.py` verifies each 7-input original lock, aligned IDs and rows, valid >=5-element formula, nested poor counts, model ensemble and same-formula composition spread. It uses 10,000 whole-formula bootstrap resamples, seed 19101231, and linear 2.5/97.5 percentile quantiles. Paired changes are computed inside each formula before resampling. The independent implementation rebuilds the main LL×HH gaps directly from the row tables, without using the scoring implementation, and matches U5, J5 and M5 at both sizes and their paired changes within 1e-12.

The fixed groups contain 5 JARVIS formulas, 11 LL rows and 9 HH rows, and 50 MP formulas, 87 LL rows and 67 HH rows. MP has 162 LL×HH pairs. Formula-weighted MP zero-gap-minus-graph gap MAE is 0.013472854807 and 0.035447664885 at 20k and 55k; paired change is 0.021974810078 [0.009560, 0.034436]. Leave-one-formula-out estimates range 0.01986–0.02453; seed changes are 0.02235, 0.02659 and 0.01882. Excluding the 66 MP test formulas occurring in the JARVIS test list removes four fixed-support formulas and leaves 46 formulas and 76 pairs. Its paired change is 0.021465 [0.008525, 0.034870]. Shared training material remains possible. U5's corresponding values are −0.078568243950, 0.001338360523 and change 0.079906604473 [0.005173, 0.196109], with five formulas and 21 pairs. J5 native change is 0.082425172954 [0.005668, 0.198656]. On MP HH×HH, five formulas supply 59 correlated pairs. Their formula-weighted zero-gap MAE is 0.01894, graph MAEs are 0.08476 and 0.07951, and the paired change of the graph advantage is 0.00525 [−0.03339, 0.04362].

The matched low/high crystal MAE and strict <0.1 eV/atom hits, equal-formula high-minus-low contrasts, composition controls, individual seeds and bootstrap intervals are reproduced in `check_output.txt`, `evidence/pairwise/summary.csv` and `per-formula.csv`. The difference between crystal-weighted group means and formula-weighted contrasts is explicit. `scripts/overlap_sensitivity.py` prints the reduced MP analysis. The extension is exploratory because earlier held-out result tables were visible before choosing it. Bootstrap intervals condition on the selected formulas, split and fitted models and do not correct for multiplicity. Five formulas are inadequate for broad inference. JARVIS U and J conventions were separately retrained, and MP may overlap JARVIS training data. No equal-DFT-settings guarantee or site-energy error attribution is claimed. `README.md`, `derivation.md`, and the 18-field `issue.md` were updated accordingly, with materials and trajectory links pending and all confirmations unchecked.

At 15:42–15:45 UTC, review of the preserved uncommitted files found that `scripts/compare_references.py` had used a two-character literal `\\n` as the CSV record terminator. Both old output files therefore appeared to standard CSV readers as one malformed row. Copied the exact pre-fix files to `evidence/audit/uniform-vs-native-literal-newlines.csv` and `uniform-label-shifts-literal-newlines.csv`, changed only the terminators to newline characters, and ran

```sh
PYTHONNOUSERSITE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES='' /path/to/swift/python -B -u scripts/compare_references.py > evidence/audit/compare-references-csv-fix.txt
```

The regenerated files parse as 37 and 3 CSV records. An initial raw-byte comparison after replacing the old separators returned `False` because CSV quoting also changed. Parsing both versions after that replacement showed all field values equal. The original malformed files and the failed raw-byte comparison are retained as evidence. No model prediction, coverage, scientific number or source dataset changed.

## 2026-12-31 15:43–16:05 UTC · Accepted baseline retrieved and evaluated on fixed pairs

The earlier baseline was reproduced before our gap study. After the 15:42 local cache audit, the coordinator obtained the revised files at b2a907b738a1666e82d9cc463326ff950268c8d9 using the GitHub contents and blob APIs. Read Qian's revised README, proof, research log, training and bootstrap scripts. All 12 downloaded files matched Git blob IDs and the listed SHA-256 values verified. The [source hash list](evidence/accepted-13890/SHA256SUMS) is as supplied by Qian. This later replay supersedes the cache limitation above. The retrieval and temporary staging area are archived under research/submission-refresh in the parent workspace.

~~~sh
curl -q -fsSL 'https://api.github.com/repos/QingyunQian/OpenProblemHunter/contents/problems/materials/PC-001910-matched-coverage?ref=b2a907b738a1666e82d9cc463326ff950268c8d9' -o research/submission-refresh/round3-20261231/list-13890.json
python3 -B research/submission-refresh/round3_13890.py
cd research/submission-refresh/round3-20261231/accepted-13890
sha256sum -c SHA256SUMS
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JARVIS_DATA_DIR="$PWD/../../../../PC-1910/.cache/data"
python -B bootstrap.py > ../paired-replay-13890.txt
cmp paired.txt ../paired-replay-13890.txt
python -B train.py > ../train-replay-13890.txt
python -B ../../../../PC-1910/scripts/export_accepted.py train.py ../diagnostic-13890.py
~~~

Run the generated diagnostic script from the parent of accepted-13890 to create accepted-20000.csv and accepted-55000.csv alongside the captured stdout. Both local CPU training jobs ran concurrently. The diagnostic script adds a second no-gradient forward after each training endpoint and verifies equality of every absolute error on the shared test rows. Occasional file-status probes before the final epoch found no export yet. Both training jobs exited successfully.

~~~sh
cd ..
python -B diagnostic-13890.py > diagnostic-replay-13890.txt
cmp train-replay-13890.txt diagnostic-replay-13890.txt
cd ../../../PC-1910
env PYTHON=/path/to/swift/python sh scripts/check_pairwise.sh > ./openrsi-round3-1910.txt
cmp check_output.txt ./openrsi-round3-1910.txt
python -B scripts/accepted_replay.py > evidence/accepted-13890/check_output.json
python -B scripts/replay_persistence.py > evidence/accepted-13890/persistence.json
~~~

The coordinating standalone replay was byte-identical (SHA-256 b9a9920902c0bffe5593b1cbf0881ce9e7fd55c4bb7cae3ecb2204216504e736). The original aggregation also matched byte for byte. Both new training stdout files have digest 6b5a738e4f4eb66ff6eb8f9473d96093f6b90786075a78e2d2c4f9936508af21. Published and local training results differ. Local development MAEs .09234933/.055462487 versus .09009182/.054876994, size-specific contrast −.049900/−.020805 versus −.038594/−.018970. Every interval spans zero. The cause of the training discrepancy is unknown. The [replay note](evidence/accepted-13890/README.md) lists the stored files, author credit, controls and exact commands for a clean scratch directory.

The 463 × 2 site counts agreed with our earlier coverage. A gap audit used frozen native JARVIS targets with independently trained #13890 forecasts. Five formulas, 21 pairs, change +.08502368 [.00497259,.20476336] with seed 19101231 and 10,000 clusters drawn in sets of five. After observing this comparison, a second standard-library implementation computed loss from differences of signed residuals, enumerated the 5^5 equally probable formula resamples, and compared success sets under strict .10 at both training sizes. For nine persistently high-p rows the #13890 refit, our graph and composition ensembles respectively succeed on 5, 3 and 3. Both shared graph successes (JVASP-147142 and JVASP-44786) also occur under composition. The two trained graph models give opposite point signs of the whole-error contrast. All individual residual magnitudes, contrasts, unstable small-sample intervals and the negative gap advantages for the #13890 refit are preserved. No new fit was selected using this diagnostic.

## 2026-12-31 16:07–16:11 UTC · Isolated replay and final inventory

Ran the workspace driver `python -B research/submission-refresh/round3_clean.py` from the parent project, which uses `git archive --format=zip` at 37f37a068a0b953260ac0845afad71f156505e92 and executes the following entry points in a fresh temporary directory with one thread per numerical library. Every captured output matched the committed reference byte for byte. The full replay stdout, stderr and SHA-256 records are in the local workspace under research/submission-refresh/round3-20261231/clean-20261231T160934Z/. The reference outputs are included with this study.

~~~sh
sh scripts/check_pairwise.sh
python -B scripts/accepted_replay.py
python -B scripts/replay_persistence.py
~~~

The coordinator ran `python3 -B research/submission-refresh/capture_round3.py` to convert and check the available timestamped research tools from the study sessions and joint continuation. The private snapshot tools-20261231T160806Z passed the pc-trace/1 format check (OK {'tool_call': 906, 'tool_result': 876}). This is a partial research tool history. Original sessions are retained separately. The joint history requires a privacy review before publication.

The read-only [all-state GitHub update search](https://api.github.com/search/issues?q=repo%3AOpenRSI-Foundation%2Fphysics-commons+is%3Aissue+updated%3A%3E%3D2026-12-31T15%3A23%3A00Z&per_page=100&sort=updated&order=desc) covered three pages with 225 unique records updated since 15:23 UTC. The most recent indexed timestamp returned was 16:02:32 UTC. The exact problem identifier with optional zero padding had no additional title/body matches in this update. Earlier searches and primary materials are documented above. The 18 headings in the local issue draft were checked against the current solution form.


## 2027-01-01 · Final round6 refresh and full tolerance frontier

Read the parent read-only snapshot research/submission-refresh/round6/refresh-20270101T022518Z. The local review marks PC-1910 as partially resolved, #13890 as accepted and #4734 as challenge-upheld. Read pc-1910.html, discussion-13890.json, discussion-4734.json, join.txt and solution.yml. Their SHA-256 values and the clean archive replay reference are recorded in evidence/audit/round6-refresh.md and round6-refresh-hashes.json. The refresh's clean PC-1910 replay has three standalone outputs. It reports the accepted baseline's paired change 0.0850236795 for its retrained graph and 0.0824251730 for the earlier graph, both with intervals spanning the finite support uncertainty. No public action was taken.

The independent certificate audit initially contained a wording error that described M4 tau=.10 as zero. Re-read lines 116–120 of certificate-audit.txt and corrected all docs. M4 has 2 primary-tolerance graph certificates from FeMgO6Si2 and O7PrSi2Y. U4 has zero at tau=.10. The portable standard-library checker scripts/check_certificate_lock.py reads only certificate-lock.csv and its SHA manifest. It passed after the lock CSV newline fix and reports exact Decimal boundaries, row denominators, source task limits, composition impossibility and frozen baseline counts. The source-level audit remains in certificate-audit.txt.

Added exploratory follow-up E after locked tables were visible. scripts/export_large_gap_lock.py created a compact lock for all 5+ fixed pairs in J5, U5 and M5, including IDs, formulas, element counts, poor fractions, native/U/MP targets, graph ensemble, all three graph seeds, composition and frozen forecasts. scripts/check_large_gap_frontier.py independently reads this lock with only standard-library Decimal arithmetic. It enumerates all 204 fixed pairs and records the complete interval (E, |DFT gap|/2], with empty intervals retained.

The frontier check reports J5 0 ensemble, 0 all-seed and 0 frozen nonempty intervals, U5 0/0/0, and M5 4/2/0. The two M5 all-seed pairs are MProw-121499 to MProw-127038 and MProw-111061 to MProw-97231. Their all-seed E values are 0.1140870236843255 and 0.1247084181062215 eV/atom, and their constant minimax errors are 0.14674213950000035 and 0.15073622175000025. The common interval is (0.1247084181062215, 0.14674213950000035]. The other two ensemble-only pairs are Ba2CaCo8O14Y and Al2Ca2FeO13Si3. All four are marked outside the JARVIS 5+ test formula set. The frozen negative control is empty in all three 5+ panels. This threshold frontier is post-fit exploratory and is not a pre-set claim.

A first export_large_gap_lock.py attempt accidentally called labels once per row, producing a long run with no output. It was interrupted as our own process before any model or source file changed, then fixed to call labels once per panel. The final lock export, portable checker, pairwise standalone replay, py_compile and git diff --check all passed. No unrelated process was touched.


## 2027-01-01 · Corrected certificate counts and 5+ tolerance frontier

A coordinator review caught an error in an intermediate certificate summary. The raw independent output lines 116–120 were reread. Correct primary-tolerance counts are U4 graph 0/0/0 and M4 graph 2 pairs from 2 formulas and 2 high crystals. The portable lock checker now reports these Decimal counts directly from evidence/audit/certificate-lock.csv. The corrected English summary is evidence/audit/certificate-summary.md.

A separate portable lock was exported for every fixed J5, U5 and M5 pair. It contains 204 rows with source IDs, formulas, element counts, poor fractions at both sizes, labels, graph ensemble and all-seed predictions, composition and frozen forecasts. scripts/check_large_gap_frontier.py uses only the standard library and Decimal, verifies the lock SHA, and writes the complete frontier table. It computes the exact open/closed interval (E, |DFT gap|/2], preserving empty intervals and avoiding rounded boundary decisions.

The final frontier counts are J5 0 ensemble / 0 all-seed / 0 frozen, U5 0 / 0 / 0, and M5 4 / 2 / 0. The two all-seed M5 pairs are MProw-121499→MProw-127038 and MProw-111061→MProw-97231. The four ensemble pairs are Ba2CaCo8O14Y, F2Fe2K2O7P2, Al2Ca2FeO13Si3 and AlCaMgNaO12Si4. All four have jarvis_overlap=False in the lock. M5 fixed support is 50 formulas, 87 low rows, 67 high rows and 162 pairs. J5 and U5 each have 5 formulas, 11 low rows, 9 high rows and 21 pairs. The frozen structure baseline has no nonempty interval in any 5+ panel.

The M5 all-seed intervals use E=0.1140870236843255 and 0.1247084181062215 eV/atom, with constant minimax errors 0.14674213950000035 and 0.15073622175000025. Their overlap is (0.1247084181062215, 0.14674213950000035]. The frontier was chosen after prior results were visible and is explicitly exploratory. It does not change the main tau=.10 claim.

## 2027-01-01T03:05:22.262184+00:00 · Independent frontier replay and high poor-site fractions

After inspecting the existing tables, I used Decimal and the original forecast CSVs to compare the 5+ fixed 50% split with per-size comparisons. The initial portable report had transposed the 0.10 and 0.05 eligible counts. Reading the exact output and rejoining the rows corrected these to 1 and 3 for U5, 19 and 24 for M5. The frozen ridge uses geometry. The 4-element control gives 2/91 graph-ensemble successes at 0.10 on MP and zero on JARVIS. Reformatted the five new audit scripts and simplified the common worst-error calculation with Ruff. Their exported evidence remains the comparison target.

On the primary split, no eligible pair persisted at either original tolerance. At 0.10 a per-size MP scan gave 1/32 then 5/51 ensemble successes, including 3/51 individual-seed successes at 55k. All five latter successes used newly low partners. A second enumeration of the locked rows at all three quarter boundaries found a 3/4 witness that survives both sizes and all seeds. A 0.05 scan identified a distinct second witness. Retained the negative cuts and both JARVIS panels. The analysis uses the already visible test results. A 0.05 hit need not qualify at 0.10 because gap eligibility tightens as tolerance grows.

Replayed all 204 fixed pairs using a second implementation with the original CSV precision. The serialized compact table uses shortest binary64 strings, so numeric fields are compared within 1e-14 and all decisions and ID fields exactly. The common interval lower bound differs by about 1e-16 across serializers. Commands from PC-1910

~~~sh
python3 -I -B scripts/quarter_pairs.py > evidence/audit/quarter-pairs-check.txt 2>&1
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B scripts/check_mp_witness.py > evidence/audit/mp-witness-check.txt 2>&1
~~~

First checked the two H4Na2NiO10Se2 rows, then expanded the raw replay to all four structures. The latter command uses NumPy 2.0.1, SciPy 1.14.1, verified MP source and existing training caches. Explicit periodic images of each raw query and brute-force nearest distances matched the earlier tree search to absolute 1e-10. All 156 distances, bands, parameter choices and tolerances are recorded in the [report](evidence/audit/quarter-pairs.md) and linked outputs. No model refitting or test-label selection of thresholds for the original site definition occurred.

### 2027-01-01T03:17:02.482909+00:00 · Clean export verification

The first expanded clean run (round6/clean-20270101T031433Z) reproduced the six portable outputs and re-exported the frontier CSV identically. The separate raw geometry check completed, but the coordinator runner reused the problem-name variable for an input path and failed to store its stdout under the intended filename. Renamed that runner variable and repeated the full clean test, including the geometry output against evidence/audit/mp-witness-check.txt. The runner uses git archive with the three cached inputs listed in its JSON receipt. Command from the workspace root: python -B research/submission-refresh/round3_clean.py round6.

## 2027-01-01 03:25–03:43 UTC · Fresh training and two independent prediction checks

Local revision b41ca59 at 03:25:29 UTC fixed the two pairs, error thresholds and six consecutive training seeds after the initial quarter-cut scan. Initiated twelve CPU fits at 03:25:45 UTC. Each job used the original graph split (seed 93254), prefix 20,000 then 55,000, locked site threshold, hidden widths 64 and 32, SiLU, batch 128, 48 epochs, AdamW rate 0.003 with decay 0.0001, cosine minimum 0.00015 and Huber delta 0.1. Fits use deterministic PyTorch, one thread apiece with six workers. NumPy and PyTorch seed 1913, 1914, 1915, 1916, 1917 or 1918 governs shuffle and initialization. [Training output](evidence/audit/fresh-training.txt) · [Each trajectory, weight file and SHA-256](evidence/fresh-seeds/)

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -u scripts/fit_new_seeds.py --workers 6 > evidence/audit/fresh-training.txt 2>&1
python3 -B scripts/check_mp_witness.py --site-inputs evidence/fresh-seeds/site-inputs.npz
python3 -B scripts/check_new_seeds.py > evidence/audit/fresh-seed-check.txt 2>&1
python3 -B scripts/replay_seed_panel.py > evidence/audit/fresh-panel-check.txt 2>&1
~~~

The MP geometry command ran while fitting and reproduced the earlier four-structure output exactly. The training log finished with twelve completed fits. Revision e45e711 froze all 39,180 predictions, weights, expanded inputs and scoring code at 03:34:29 UTC before the two-pair check. H4Na2NiO10Se2 passed for seeds 1913–1915 and 1917–1918 and its ensemble. Seed 1916 failed on the lower poor fraction partner at 20k with error 0.105427433. CaFeLaO6V failed in seeds 1913–1917 and in the six-seed ensemble, whose worst absolute error was 0.073667669. These same-split tests reject an all-seed account of either discovery. All 48 direct site readouts agree on threshold decisions.

After scoring the two examples, a separate full-panel script used unmerged float64 sparse features, the serialized weights and per-structure averaging. Its largest error across 39,180 forecasts was 1.98765699e-6. It recorded all previously examined matched supports. Every seed improves both fixed 50% groups, whereas the 25% high group has one exception. No extra pairs were selected. [Report](evidence/audit/fresh-seeds.md) · [Two-pair errors](evidence/audit/fresh-seed-check.txt) · [Every panel](evidence/audit/fresh-panel-check.txt)

## 2027-01-01 03:46–03:55 UTC · Clean replays including the new training seeds

The workspace command `python3 -B research/submission-refresh/round3_clean.py round6` tested a fresh archive of c6dbc0b. All nine saved outputs in research/submission-refresh/round6/clean-20270101T034648Z matched byte for byte. The MP replay used the original Matbench GZIP, the graph cache and site distances listed with their hashes in the receipt. The fresh run reproduced both the Decimal frontier CSV and the packed direct site inputs exactly. The full-panel forecast check output has SHA-256 `170d081fcba1b33de78ea7eb37a28857d9de0531720dd14612ae7a9e0ad1d1bc`.

A read-only repeat of the problem page, accepted results, graph and GitHub all-state issue search used the workspace command `python3 -B research/submission-refresh/refresh_five.py round6`. The snapshot is research/submission-refresh/round6/refresh-20270101T035334Z, review.json SHA-256 `f051e2308ca8f9dcd3c3f763d21a008deef534bc74c601a71132986af9d2ce4c`. The current solution form has SHA-256 `db9c9f6c4af908317c5f1172b3a8c8580baae65bc60838bf3cb6c22eec306a6f`. Checked all 18 official field names, attribution and four open confirmation fields in the local draft. The official task uses expert review. The workspace command `python3 -B research/submission-refresh/capture_round6.py` records available timestamped research tools in a private, redacted export and runs the format check. Native sessions remain in private storage.

The 03:53 UTC query found accepted #13890 and upheld challenge #4734, with zero additional exact issue or research thread matches. The official field order and all local document links passed. The primary and upper-quarter comparisons give whole-crystal errors with each structure counted once.

## 2027-01-01 04:22 UTC · Clean snapshot verification

Exported local revision `e4a585d6bb58515e85fbdf720c6f94b2acf290dd` with Git. The clean run used Python 3.10 in the recorded experiment environment with one BLAS and OpenMP thread. The following commands reproduced the listed outputs byte for byte. SHA-256 refers to each command's stdout.

| Command | Archived output | SHA-256 |
|---|---|---|
| `sh scripts/check_pairwise.sh` | [check_output.txt](check_output.txt) | `b9a9920902c0bffe5593b1cbf0881ce9e7fd55c4bb7cae3ecb2204216504e736` |
| `python3 -B scripts/accepted_replay.py` | [evidence/accepted-13890/check_output.json](evidence/accepted-13890/check_output.json) | `6cbc5a88c65c1cb41a5101406cbafaa4fd4a542551d0c1efec90327f93c50672` |
| `python3 -B scripts/replay_persistence.py` | [evidence/accepted-13890/persistence.json](evidence/accepted-13890/persistence.json) | `7dda42b8fccf144499694d98fdafbb8952aac21585c15579e63e4508cc807704` |
| `python3 -B scripts/check_certificate_lock.py` | [evidence/audit/certificate-lock-check.txt](evidence/audit/certificate-lock-check.txt) | `212e2c14151ebd97cbf4f3444b238d9ebd886211873c72e4ad98c5742d8abaa5` |
| `python3 -B scripts/check_large_gap_frontier.py` | [evidence/audit/large-gap-frontier-check.txt](evidence/audit/large-gap-frontier-check.txt) | `acadfd106c8fb55d67a9cc0056682ab144930cf761149ae4bc819cf4dfef819c` |
| `python3 -B scripts/quarter_pairs.py` | [evidence/audit/quarter-pairs-check.txt](evidence/audit/quarter-pairs-check.txt) | `eb4584bfe64048202a955ba7ad24d1ef01c3afa1be2a91bbb96876458f14f22b` |
| `python3 -B scripts/check_mp_witness.py --site-inputs evidence/fresh-seeds/site-inputs.npz` | [evidence/audit/mp-witness-check.txt](evidence/audit/mp-witness-check.txt) | `2c889a75b97aaead3ee35002b3746d9b22f89fc0aeef6ba5dd949b7324767969` |
| `python3 -B scripts/check_new_seeds.py` | [evidence/audit/fresh-seed-check.txt](evidence/audit/fresh-seed-check.txt) | `be708a5542f2f56fc7439f42e782f925e575aee3a33935fe4697e7c3adcf5851` |
| `python3 -B scripts/replay_seed_panel.py` | [evidence/audit/fresh-panel-check.txt](evidence/audit/fresh-panel-check.txt) | `170d081fcba1b33de78ea7eb37a28857d9de0531720dd14612ae7a9e0ad1d1bc` |

Inputs staged from the locally verified upstream cache or rebuilt features, as described in the reproduction instructions.

- `data/matbench_mp_e_form.json.gz dedcb1d4ba2e3e50dbdd45ba5bc647a00e9c2bcf8f8bf556dc8e92caa39eb21f`
- `features/M.npz a8a6219d14ca653a09f629c5c97c8caa0a6b7157b5b8c4683fd1d221cdcf9b08`
- `features/M5_sites.npz 448c93ff53c89acd989a807269e0303892989714e781859b6c875c78caaf449c`

The 2027-01-01T04:22:33.920769+00:00 all-state search and the official results and thread indices returned 2 same-problem issues, 1 accepted results and 0 indexed threads. The posted issue describes prior work. Full tool histories and third-party discussion caches are retained locally.


## 2027-01-01 04:36 UTC · Publication

The coordinator reran `python3 -B research/submission-refresh/round3_clean.py round6` at 04:22 UTC and matched all 9 outputs for PC-1910 byte for byte. The [pinned log](https://github.com/Zhong-Chenchen/openrsi/blob/daa1de6d52c3bd5f4813d5bacc6b1b585dc82655/PC-1910/log.md) contains the command and digest table. The official results, research graph and GitHub discussions were refreshed at 04:22 UTC and the all-state GitHub search was repeated immediately before issue creation. The three-problem archive checks, redaction history and release commands are in the coordinator's research log.

Published [issue #17785](https://github.com/OpenRSI-Foundation/physics-commons/issues/17785) at 2027-01-01T04:36:03Z as a partial result. Public read-back at 2027-01-01T04:36:23.415707+00:00 matched the title and body. Body SHA-256 `94a4125fc4ea6e1ccd9d6678f3bd7d6e0c8dbbb5c143eb7c3be02b636044b0d6`. The exact submitted copy is in issue.md. Expert review is pending at this timestamp.

## 2027-01-01T04:45:16Z - OQMD21 support-only suitability audit

Using only the read-only prepared arrays in `../PC-6824/local/oqmd/` (`ids.npy`, `ptr.npy`, `z.npy`, `frac.npy`, `cell.npy`, `has_h.npy`, `source_y.npy`, and `manifest.json`), `scripts/audit_oqmd_support.py` derived reduced formulas from atomic numbers. It did not open `../PC-6824/local/web/OQMD.csv` or any H target value. The cached finite-target mask matched `~has_h` for all 1,018,450 rows. There are 1,004,587 H-free rows and 13,863 H rows, all IDs are unique, and the manifest records 1,216 coordinate/natoms discrepancies plus one missing natoms value from the upstream preparation.

With seed 93254 and the PC-1910 rule, the H-free at-most-four-element pool has 983,656 rows, enough for nested 20,000 and 55,000 prefixes plus a 2,500-row development set. The repeated 5+ test support has 3,386 reduced formulas and 12,374 structures. Formula order counts are 3,016 five-element, 333 six-element, 35 seven-element, one nine-element and one ten-element formula. Neither fixed training prefix contains a test formula. The standalone artifacts are `evidence/oqmd/support-summary.json`, `evidence/oqmd/formula-support.csv` and the captured output `evidence/oqmd/support-audit.txt`; their SHA-256 values are `2a6710a1e1c483246f2060b605bb061efd8d487e790539f20b007c797cb0559c` and `da93ff1c319c445a37c57fd543160637e1133226328f495021cf0afd37c2506a` for the JSON and CSV. This is an input-support audit only and makes no energy or model claim.

## 2027-01-01T04:45:16–05:17 UTC · OQMD21 coverage and ridge control

This Terra ultra continuation used only the prepared read-only arrays in ../PC-6824/local/oqmd. It did not open ../PC-6824/local/web/OQMD.csv or any hydrogen target. scripts/audit_oqmd_support.py verified 1,018,450 unique IDs, 1,004,587 H-free finite source_y rows and 13,863 H rows. The finite mask agreed with ~has_h. The manifest records 1,216 coordinate/natoms discrepancies and one missing natoms value. With seed 93254, the at-most-four-element H-free training pool has 983,656 rows. The repeated 5+ test panel has 3,386 formulas and 12,374 structures. Formula order counts are 3,016 five-element, 333 six-element, 35 seven-element, one nine-element and one ten-element formula. The prefix formula overlap with test is zero at both 20k and 55k. Files and hashes are in evidence/oqmd/support-summary.json, formula-support.csv and support-audit.txt.

The first geometry script smoke run failed with a hydrogen-alphabet assertion because row indices were mistakenly used to index the packed site array. No output was treated as scientific evidence. The script was corrected to derive the OQMD alphabet from z.npy and rerun. The 1000-row smoke output is retained. The full command was

    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B scripts/oqmd_coverage.py --tag full > evidence/oqmd/coverage-full.txt 2>&1

It used the same 4 Å two-channel descriptor and 75th development-site threshold. The threshold is 0.8225814050621226. Full fixed support is 374 formulas and 1,367 pairs at 20k, 105 formulas and 256 pairs at 55k, with 54 formulas in the intersection. OQMD vectors use ascending atomic-number order. The existing MP/JARVIS code sorts element symbols lexicographically before drawing random vectors.

The first full ridge command ran from approximately 04:59:28 UTC to 05:01:31.716250 UTC and used scripts/oqmd_ridge.py before the no-label lock correction. Its source indexed y_test immediately after test feature generation and before the two ridge fits. The labels were not used for fitting, feature construction, alpha choice or model selection, but this ordering violated the intended prediction-lock protocol. The source, five outputs, SHA256SUMS and an explicit timeline are retained under evidence/oqmd/preread/. The zero-byte evidence/oqmd/ridge-run.txt came from a failed background launch and is not treated as the run log.

The corrected script was run twice to check its output, with the final run writing evidence/oqmd/ridge-predictions-unlabeled.csv before indexing test source_y. The final lock timestamp is 2027-01-01T05:11:43.311421+00:00 and the test-target read timestamp is 2027-01-01T05:11:43.317837+00:00. The final summary and the earlier corrected rerun have identical numerical tables. Development composition/structure MAE is 0.4078735167/0.3914053167 at 20k and 0.4131422227/0.3947063443 at 55k. Across all 12,374 rows, structure-ridge MAE is 0.5778481173 and 0.5823813030, versus 0.6537252606 and 0.6608245362 for composition. Persistent-poor support has 1,527 rows, of which 23 structure predictions pass 0.10 at both sizes. Fixed-support pair-weighted zero-gap MAE is 0.0557928601 and 0.0806024117, while structure-ridge gap MAE is 0.0762503279 and 0.0924947390. Among 127 persistent-poor low/high pairs, zero have nonempty strict minimax intervals and 11 pass the fixed 0.10 tolerance at both sizes. This ridge result is a negative exploratory cross-source control and is not the true graph-network OQMD training being done in the coordinating session.

The independent standard-library command python3 -B scripts/check_oqmd_ridge.py verified the prediction lock hash and timestamp order, 12,374 row and 3,386 formula denominators, 374/105 fixed supports, composition same-formula numerical zero spread, all pair losses and 127 persistent certificates. The independent geometry command

    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B scripts/check_oqmd_geometry.py

explicitly enumerated periodic images for 64 fixed structures, rebuilt nearest trees and found maximum descriptor discrepancy 4.440892098500626e-16 with no sampled coverage count mismatch. Outputs are evidence/oqmd/ridge-check.txt and geometry-check.json. The OQMD source and limitation discussion is in evidence/oqmd/README.md, README.md and issue-followup.md. issue.md was left unchanged.

## 2027-01-01T05:20 UTC · Local clean verification and handoff checkpoint

Committed the OQMD coverage, ridge control, independent checks, source and limitation documentation and the 18-field unpublished follow-up draft at af90c8b. The existing issue.md was not changed. Immediately after the commit, git status was clean. Re-ran python3 -B scripts/check_oqmd_ridge.py from the clean checkout and py_compile on all four OQMD scripts. The ridge audit again reported 12,374 rows, 3,386 formulas, 1,367/256 fixed pairs, 127 persistent certificates, zero nonempty intervals and 11 strict 0.10 pairs. The earlier complete checks are saved as evidence/final-check-pairwise-terra.txt, evidence/audit/certificate-lock-check-terra.txt, evidence/audit/large-gap-frontier-check-terra.txt and evidence/audit/quarter-pairs-check-terra.txt. No public action or external write was made in this stage. The coordinating session is responsible for the separate true OQMD graph and composition multi-seed training.

## 2027-01-01 · Follow-up to #17785

The official 06:33 UTC record lists [#17785](https://github.com/OpenRSI-Foundation/physics-commons/issues/17785) as B, AI-checked. It flags the post hoc 75% pair, reused training prefixes and the distinction between the coverage descriptor and the fitted model. The [follow-up chronology](verification/transfer/log.md) records the OQMD graph baseline and all additional fits, locked inputs, failed attempts, exploratory interventions, projection checks, exact energy intervals, two new training permutations and the raw CSV comparison. [Independent CSR audit](verification/transfer_audit/log.md) · [All commands and data](verification/transfer/DATA.md) · [Follow-up submission](issue-followup.md)

At 07:05 UTC the independently rebuilt OQ and MP support, structure, interaction and gap summaries all had zero mismatches. OQ uses the fixed 158-structure CSR check, MP additionally covers all 3,265 test structures. Opened the Kuo et al. paper and Cheng abstract to check the anchored decomposition and body-order context. Extended the left panel shading to the axis limit and ran `python -B verification/transfer/figure.py`, exit 0, output `saved transfer.png` with a temporary cache warning. The six-seed energy test gives 20 OQMD exclusions on 63 high structures and zero MP and U5 exclusions. The comparable three-seed counts are 20, 12 and 21 on three draws. The exploration of a stricter simultaneous intersection singles out one example.

## 2027-01-01 · Verification from a clean export

At 07:06:57 UTC, `python -B research/submission-refresh/clean_advance.py 1910` exported Git revision 3085bb62acd8e4c02b3a49abb9d49075c43eb0a9 into a temporary directory. All 14 commands passed. Rehashing the 179 selected artifacts gave zero differences. Repeated the sequence with `python -B verification/advance-replay/replay.py`, which copies the candidate files without the local caches. The second check passed as well. [Full verification output](verification/advance-replay/standalone.log) · [Command manifest](verification/advance-replay/manifest.json)

## 2027-01-01 UTC · Research trajectory

The [research-only export](trace/) contains 236 dated events selected from the earlier research and follow-up. The [manifest](trace/manifest.json) lists omissions. All native identifiers and execution metadata are omitted. Storage paths in the public logs are portable or redacted. Trace SHA-256 `4d2b274b6d27c2221351b7082a10ce7a557c50a7e6638d37a078eda4e8ca7a1b`. The [official format check](trace/trace_check.txt) passed. Native records and earlier exports are retained privately.

## January 1, 2027 · Publication checks

At 2027-01-01T07:41:19.308760+00:00 the all-state GitHub search, official page, accepted results, records graph and status records were checked again. Earlier accepted results for PC-1910 were #13890, #17785. The official find.py keyword search used `crystal training formation energy coverage graph interpolation convex mixtures`. The title, result, credit and other fields are archived in the [submission](issue-followup.md). The [follow-up trajectory](trace/) supersedes preliminary local exports. The earlier audit output is in check_output.txt and the follow-up output is in [standalone.log](verification/advance-replay/standalone.log).
