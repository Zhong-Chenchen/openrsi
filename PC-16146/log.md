# PC-16146 research log

## 2026-12-31T18:53:43.177396+00:00 — Screening and handoff

The coordinator opened the [official instructions](https://openrsi.foundation/openrsi-physics/join.txt) and [problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-016146/), checked the status, accepted list, records index, research threads and the all-state issue search. Snapshot in [sources/intake.json](sources/intake.json). Status at 2026-12-31T18:13:25Z was free. GitHub search at 2026-12-31T18:17:32.842595+00:00 returned 0 total hits and no same-problem solution. Expert review. No official checker listed.

Coordinator retrieval commands from the project root included `python3 -B research/submission-refresh/round5.py 16146` and `python3 -B research/submission-refresh/round5/search.py 16146` as part of the screening batches. Request timestamps, hashes, bulk inputs and earlier attempts are in the coordinator's round5 archive and research log. Initialized the topic using `git init -q -b main`. Independent desktop thread takes over from this point.

## 2027-01-01T02:53:43+08:00 — Handoff and subsequent independent source audit

Started with `git status --short --branch`, `cat log.md`, `git log --oneline -5`, `rg --files -uu`, and checks for repository/parent `AGENTS.md`: clean `main`, one prior intake commit, no local analysis or computational baseline, and no applicable extra file instructions. The full original session is retained separately by the Codex harness; this log contains the research record and not private reasoning. All shell commands in this record ran with this problem repository as working directory; `$PY` below denotes the existing Python 3.10.15 environment. NumPy 2.0.1, SciPy 1.14.1, Poppler 22.02.0; `OPENBLAS_NUM_THREADS=2`, `OMP_NUM_THREADS=2`, and `MKL_NUM_THREADS=2` for substantive runs. Seed 16146 only for the surrogate experiment; geometry and fits are deterministic.

Opened the official `join.txt`; the browser tool could not fetch the problem page, so read the saved `../research/submission-refresh/round5/pc-16146.html`, `available.json["16146"]`, `selection.json`, `issues-16146.json`, `accepted.json`, `index.json`, `graph.json`, `results.json`, and `solution.yml`. The topic is partially resolved and expert-reviewed. Official instructions require no public posting without consent; the coordinator has prohibited posting, uploading, pushing, or agreeing to terms. The initial archive contained no same-problem accepted solution, record, thread, or matching issue. Read the original statement and the actual text of the two cited sources, not just abstracts.

Web searches, in addition to opening the official instructions and problem source links: `"Fractal Weyl law for three-dimensional chaotic hard-sphere scattering systems" 2010 resonance tetrahedral arxiv`; `"four sphere" "fractal Weyl" "2010" Main Wunner oscillations resonance periodic orbit`; `"Origin of the modulations" "four-sphere" resonance counting`; `"four-sphere" "length spectrum" "8.284" resonance`; `"four-sphere" "8.26795" resonances length spectrum`; `"four-sphere" "resonance" "length spectrum" 2010 fractal Weyl`; `"four sphere" "resonance" "length" "fractal Weyl" modulation scattering`; `"PC-16146" four sphere resonance`; `"PC-016146" "resonance"`; `"four-sphere" "resonance" "counting" periodic orbits 2024`; and `"tetrahedral" four-sphere resonance "modulations" Weyl`. Relevant sources opened: [2010 paper](https://arxiv.org/pdf/1008.0718), especially Table III and §V/Figs. 5 and 8, and [2014 paper](https://arxiv.org/pdf/1403.7771), especially §4 after Fig. 13 and its finite-length caveat. The latter's Fig. 13 is for three disks, not four spheres; the four-sphere discussion is qualitative. The 2010 paper reports comparison of order 10 and 11, not raw data or a proven limiting count.

## 2027-01-01T02:57:16+08:00 — Public source figures and baseline attempt

Initial sandboxed `curl -fL --connect-timeout 8 --max-time 35 -o /tmp/pc16146-1008.0718.pdf https://arxiv.org/pdf/1008.0718` failed DNS (exit 6). Repeated with approved read-only network access using `curl -fL --connect-timeout 10 --max-time 60 -o /tmp/pc16146-1008.0718.pdf https://arxiv.org/pdf/1008.0718` successfully; fetched `https://arxiv.org/e-print/1008.0718` by the same read-only method to `/tmp/pc16146-1008-source`. `pdfinfo`, `pdfimages -list`, `pdftotext -layout`, `tar -tf`, `tar -xOf`, `sha256sum`, `pdftocairo -svg`, `pdftoppm`, `rg`, XML inspection, and local image viewing showed Fig. 5(a) is vector, and the source archive contains separate figure PDFs. Original full paper and archive SHA-256 plus member checksums are in `submission/data.md`; unlicensed original files and individual coordinates are not committed. Figure 5(a) covers `0..5000`, not the text's larger `0..6000` convergence range.

Created `scripts/explore_vector.py` to parse Fig. 5(a)'s paired red strokes and Fig. 5(b)'s colored paths. Commands used the documented `pdftocairo -svg` conversions and `$PY scripts/explore_vector.py /tmp/pc16146-fig05a.svg /tmp/pc16146-fig05b.svg`. It found 32,725 markers and plotting lattice spacing `5000/5560 ~= 0.89928`, a severe wave-number quantization. The first preliminary comparison found, e.g., at `K=3000`: `N=15089` at `C=.35` against about `15080` in the separate count plot. Unexpectedly the curve labelled `.45` matched marker strip `.40` rather than `.45`: at `K=3000`, approximately 16970 on that curve, marker counts 16959 at `.40` and 17839 at `.45`. This prompted a full grid comparison rather than assuming an error in the article. Fig. 8(a) was separately extracted via `tar -xOf`/`pdftocairo`; 16 fixed-strip/window power-fit checks were developed before spectral-frequency analysis.

## 2027-01-01T03:07:04+08:00 — Geometry, aliasing and exploratory calculations

Computed the three fundamental-domain orbit lengths. A first guess used the angle bisector of the *center-to-center* legs for each collision; it gave the incorrect four-cycle reduced length `2.3402835` at `d/R=4`, rather than the paper's `2.31059`. This does not enforce specular reflection of the displaced collision points, so it was discarded. Used full constrained Cartesian minimization with analytic gradient and ball constraints, then derived the independent scalar KKT equation in `scripts/study.py`. At `d/R=4` the correct values are `2`, `2.267949192`, `2.310588553`, agreeing with Table III; at `d/R=10` they are `8`, `8.267949192`, `8.284875154`. Independent 12-variable SLSQP agrees to better than `4e-15` in these two cases; reflection residuals and ball feasibility are printed. The corresponding full periodic lengths are 2, 3, and 4 times the reduced ones.

Computed `2pi/q=6.9869020616` and predicted aliases `1.0130979384`, `1.2810471308`, `1.2979730921`. An initial exploratory direct scan of thousands of frequencies against all marker coordinates was interrupted after roughly half a minute with no flushed output; it was replaced by FFT of the explicitly quantized grid plus independent direct complex sums at the target frequencies. The three peaks in the specified `0.8..1.5` band and separate half-windows appear for all three strips `.34,.35,.37`. The result is ambiguous modulo `2pi/q`; none of these graphics can establish an unaliased phase. Further low-frequency exploration showed that the difference length `ell_2-ell_1` does not by itself guarantee an observed cumulative-count beat, which follows independently from the linear integration identity in the solution.

Preliminary exploratory commands also compared an additive fixed-amplitude six-coefficient sine/cosine count model, used `numpy.polyfit` to investigate log-count fits, compared `C +/- 0.00004`, inspected the one graphic marker rounded to `Re k=0`, and evaluated the simple uniform-error sinc factors. These are either incorporated in the final code/output or explicitly bounded in the documentation. Reproduction, including all final parameters and outputs, uses:

```sh
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  $PY -u scripts/study.py --archive /tmp/pc16146-1008-source --surrogates 500 > check_output.txt 2>&1
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  $PY -u scripts/verify_independent.py --paper /tmp/pc16146-1008.0718.pdf > results/independent_check.txt 2>&1
```

Both commands exit 0. The primary script extracts the separate figure PDFs, checks every paired marker, reproduces 16 published Fig. 8(a) values, checks curves and the `C` label scan, checks three strips and three windows, runs 500 seeded conditional null simulations, fits the restricted count model, and validates the analytic exponent-response formula by independent finite differences. Full output is `check_output.txt`. `scripts/verify_independent.py` instead reads horizontal strokes of the full paper's page 10, solves the fit normal equation with a root finder, and directly sums complex phases without an FFT or the primary parser. It yields 32,725 crosses, the same 26,447 markers in `C=.35`, exponent `1.251530` at 5000 versus `1.251527` in the separate-source-figure pipeline, and the same target-amplitude values to eight decimals. This is an independent extraction/algorithm check of the **same** authors' dataset, not a new physical spectrum.

## 2027-01-01T03:21:07+08:00 — Pre-delivery duplicate recheck and limitations

Executed `$PY -u scripts/refresh_dedup.py` using approved read-only network access. Public response timestamps, URLs and hashes are retained in `sources/recheck.json`: official accepted solutions, record index, result index and graph have no matching problem; GitHub all-state exact identifier search has 0 results; the broad `16146` search gives 3 number-collision hits but no literal PC-16146 match. Searches for the two arXiv identifiers returned 0 issues. A broad `four-sphere` search returned 54 lexical hits; two initially passed an inclusive text filter. Read the public bodies of issues 5781 and 5819 by their read-only API endpoints: the first concerns inelastic collapse in a many-body gas and the second concerns homotopy four-spheres in geometry, neither the tetrahedral scattering problem. No same-topic submission was found in this search. Search can never establish literature-wide uniqueness.

Final supported conclusions and limitations are in `submission/solution.md` and `issue.md`: `C=.35` fitted exponents 1.612239, 1.510547, 1.356302, 1.251527 for upper bounds 2000, 3000, 4000, 5000; relative residual RMS on the upper 80% is 0.08349, 0.04151, 0.07348, 0.07447, respectively. Three aliased length peaks are consistent with, but do not uniquely identify, the short orbits. The constant-amplitude three-harmonic count model leaves the 5000-window RMS essentially unchanged at 544.543 counts; this does not exclude a full cycle expansion or strip-boundary mechanism. The conditional asymptotic response formula is not a proof of the actual finite-spectrum bias. No asymptotic decay, exact phases, unquantized resonance reconstruction, or new order-to-order spectral convergence is claimed. Official checker: none; all four consent boxes remain unchecked, and public links/trajectory are left to the coordinator.

## 2027-01-01T03:24:06+08:00 — Final reproducibility and repository checks

Re-ran the two commands above to `/tmp/pc16146-replay.txt` and `/tmp/pc16146-independent-replay.txt`; both exited 0 and `diff -u` against the committed-output candidates returned no differences. `python -m py_compile` passed all four scripts; a programmatic comparison of `issue.md` headings against the local `solution.yml` returned 18/18 in the correct order with exactly four unchecked boxes. A scan for private home paths and common credential strings returned no hits. `git diff --cached --check` passed. The original full session remains in the harness for the coordinator; only locally generated scripts and derived aggregate results are staged. No network publication or term acceptance was performed.

## Coordinator verification and final source check, 2026-12-31 UTC

The primary vector-figure study with 500 surrogates and the independent paper-PDF extraction reproduced their corresponding archived outputs byte for byte. The two runs use the same plotted spectrum and different extraction methods.

**19:25:05–19:25:12 UTC** · exit 0 · OMP, MKL and OpenBLAS thread limits set to 2 at launch.

```sh
python -B scripts/study.py --archive /tmp/pc16146-1008-source --surrogates 500
```

Recorded stdout SHA-256 `d5308a90460ac54833644c8f8fb6f23d5ed1c8536eec638c9f723824d55e8e0c`.

**19:25:05–19:25:08 UTC** · exit 0 · OMP, MKL and OpenBLAS thread limits set to 2 at launch.

```sh
python -B scripts/verify_independent.py --paper /tmp/pc16146-1008.0718.pdf
```

Recorded stdout SHA-256 `e90a44d902264897fc33d08ccfdb839cebaeef975d14ae882933db5f0ff2d74e`.

The archived local run records include stdout and stderr. For grouped commands the stdout hash includes the wrapper’s UTC timestamps and exit statuses. Interpreter and temporary paths are normalized above. The README gives the current reproduction entry points.

The coordinator ran `python3 -B research/submission-refresh/refresh_five.py` from the project root at 21:12–21:13 UTC. The read-only snapshot includes the problem page, accepted results, records index, thread graph, status, issue template and GitHub search with discussions. No matching solution appeared in the accepted catalogue or all-state GitHub search. No linked research thread was listed for this problem.

The original session histories are retained locally. A time-stamped selection of research tool events was converted using pc_trace.py and checked with `pc_trace.py check trace`. The trace manifest describes the omissions.

## 2027-01-01 04:44–04:54 UTC · Response to the cumulative-fit objection

Read [#17695, revision request](https://github.com/OpenRSI-Foundation/physics-commons/issues/17695#issuecomment-8272879732) through the GitHub API. The original archive and full PDF still match the hashes in [data.md](submission/data.md). Exported `5c347052677504ba68b48e1ea9ab0bd0b0cf7ef6` and reran the original commands in isolation with OMP, MKL and OpenBLAS threads set to 2. The original 500-surrogate stdout and independent PDF extraction reproduced byte for byte, SHA-256 `d5308a90460ac54833644c8f8fb6f23d5ed1c8536eec638c9f723824d55e8e0c` and `e90a44d902264897fc33d08ccfdb839cebaeef975d14ae882933db5f0ff2d74e`. That replay includes the old inference, withdrawn here.

```sh
python -B scripts/study.py --archive /tmp/pc16146-1008-source --surrogates 500
python -B scripts/verify_independent.py --paper /tmp/pc16146-1008.0718.pdf
python -B scripts/review_control.py --archive /tmp/pc16146-1008-source
```

Tested the reviewer's arbitrary frequencies, the physical orbit lengths, their integer-grid aliases and the old plot aliases at M = 2000, 3000, 4000, 5000. At M=5000 the baseline RMS is 544.542681704, versus 544.542549765 (old plot aliases), 544.542634434 (physical and integer-grid aliases), and 544.542652303 (arbitrary triple). A separate projection onto the complement of the harmonic columns agrees with the full least-squares result within 1e-8 in all 16 fits. See [all controls](results/review_control.txt).

The plotted-point transform has period 2π/q in frequency, while integer threshold sampling has period 2π. The old diagnostic conflated these two operations and failed to discriminate. Withdrew that inference in the issue, paper, README and main code. Moved the old calculation to the explicitly labeled audit script and ran the first command again. The output differs only by removal of the withdrawn block. The geometric calculation, observed point peaks, exponent fits and conditional first-order response are independent of that block.
