# PC-3819: paired decomposition of the H-beta reverberation cosmology shift

This repository contains a reproducible, conservative partial result for Physics Commons problem PC-3819. The reported profile statistic is Delta_0.3 = 2[NLL(Omega_m=0.3) - NLL_min], a likelihood penalty rather than a posterior significance. All luminosities are recomputed from observed fluxes at every trial cosmology. The original 118-object fit reaches the upper Omega_m prior edge and has Delta_0.3=4.718. A strict 50-row identity intersection supported by compact names or decoded coordinates has Delta_0.3=1.523 for the original measurements. Those rows have no common-season proof; they are a strict identity subset. Adding the old-table R_Fe proxy gives Delta_0.3=0.811, so the old-sample R_Fe effect is -0.712. The edge maximum is boundary-limited and is not significant evidence for deceleration.

Replacing old values by later Average Scheme values in all six orders gives, on the strict 50 rows, a lag contribution -0.435 on average (range -0.565 to -0.305), a flux contribution +0.098 (0.026 to 0.171), and a redshift contribution +0.171 (0.105 to 0.235), for a net -0.167. A round13 expansion independently verifies all 18 RM labels against Grier et al. Table 1 coordinates. Grier monitoring spans 2014--2017, while the later Average Scheme combines epochs, so the added rows are a cross-season sensitivity set rather than a same-season claim. On 68 rows the original Delta_0.3 is 5.080, the later value is 4.411, and the old-table R_Fe control is 6.511. The R_Fe effect therefore changes from -0.712 (50) to +1.432 (68), while fitted k stays negative (-0.462 and -0.430). This is a sample/season-induced reversal in cosmological impact, not a sign reversal of k.

The stratified paired bootstrap uses 500 whole-source resamples with seed 3819: every 68-row draw reuses the same 50 primary-layer indices and adds 18 draws from the Grier-confirmed RM layer. All 500 fits in both samples converged, all fixed Omega_m=0.3 and 2/3 subfits converged, and all profile penalties were nonnegative. The 50-row net replacement interval (p05, median, p95) is [-0.696, -0.106, +0.405]; the old R_Fe effect interval is [-1.239, -0.691, -0.096] (95.6% negative). The 68-row intervals are [-2.053, -0.653, +0.819] for net replacement and [-0.144, +1.428, +2.840] for the old R_Fe effect (93.6% positive). The paired 68-minus-50 R_Fe-effect interval is [+0.360, +2.143, +3.446], positive in 98.2% of paired draws. The net replacement direction remains uncertain in both samples.

The low-order cross-season subset audit gives conditional fixed-sample optimizer results under the same likelihood. Of the 18 single RM additions, two flip the strict-50 R_Fe effect from −0.711786 to a positive value, with RM551 alone giving **+0.486890** and RM392 giving +0.337409. Exhaustive removal of 1, 2 and 3 additions (18, 153 and 816 subsets) leaves the effect positive, with minima +1.036294, +0.476226 and +0.063499. Removing RM265, RM392, RM551 and RM694 gives **−0.327303**, so four is the minimum removal count after the exhaustive lower-order audit. A separate 96-node quadrature refit reproduces both witnesses to below 1.3e−13 in the effect statistic. The independent refit reported three line-search warnings at fixed Ω_m=0.3. The subset extrema are reported as optimizer results for the fixed labeled sample and are not a strict global mathematical proof. Full subset and independent-check outputs are in `submission/data/crossseason_subset_sensitivity.json` and `submission/data/crossseason_independent_check.json`.

The later paper's published F5100 maximum is reproduced to rounding when its source-faithful likelihood is used. Its H-beta and [O III] line-proxy table values are reported in the paper, but a literal independent fit to the 100 relevant rows and the stated likelihood does not reproduce those values; the failed reconciliation scripts and outputs are retained under work/. They are not used as a new measurement.

## Reproduce

Use Python 3 with NumPy and SciPy. The pinned environment used for the recorded run was python3 (NumPy 2.0.1, SciPy 1.14.1). From this directory:

    python3 -m py_compile baseline_repro.py work/incremental.py submission/code/replay.py
    python3 baseline_repro.py
    python3 work/incremental.py > work/incremental_stdout.txt
    python3 work/independent_check.py
    python3 submission/code/replay.py > submission/replay_output.json
    python3 submission/code/replay_expanded.py > submission/replay_expanded_output.json
    python3 submission/code/replay_expanded.py --bootstrap 500 --seed 3819 --output submission/data/replay_expanded_output.json > submission/replay_expanded_output.json
    python3 submission/code/replay_independent.py --replay-output submission/data/replay_expanded_output.json --output submission/data/independent_validation.json > submission/data/independent_validation_stdout.json
    python3 submission/code/crossseason_subset_sensitivity.py
    python3 submission/code/crossseason_independent_check.py

baseline_repro.py prefers a source build under work/source_extract or submission/data/source_build, but falls back to the tracked submission/data/table_2112_118.csv and table_2512_113.csv. Thus the baseline and standalone replay remain runnable after removing all raw source caches. submission/code/replay.py is self-contained. It reads only the relative files under submission/data/, uses a 64-point Gauss--Legendre distance integral, and emits the strict 50-row baseline and decomposition as JSON. submission/code/replay_expanded.py emits one legal JSON object in both default and --bootstrap N modes, stores every resampling index and status, and does not fabricate a later R_Fe fit because 2512.13345 has no R_Fe column. submission/code/replay_independent.py uses transformed Powell optimization (logit Omega_m, log-scales and atanh(k/10)) to recheck both main samples and extreme eligible resamples. work/independent_check.py uses a separate 96-point quadrature and checks the stored likelihoods and decomposition identity.

## Fixed-version source build (optional provenance path)

The numerical replay is independent of the original cache: it reads only the tracked files under submission/data/. To rebuild the source evidence, use the fixed manifest and the portable builder:

    python3 -B submission/code/prepare_sources.py --offline \
      --source-dir CACHE \
      --output-dir submission/data/source_build

Repeat --source-dir when the TeX archives and Grier PDF are in different local directories. With network access, omit --offline; the builder downloads only the URLs and exact SHA-256 values in submission/data/source_manifest.json. The default build verifies 2112.00052.source and 2512.13345.source, safely extracts main.tex and apssamp.tex, copies the Grier PDF and runs pdftotext -layout, then checks the generated text hash. The report is submission/data/source_build/build_manifest.json; failed or mismatched bytes are retained as .part files for inspection. This source build is optional and never required by submission/code/replay.py.

The manifest contains package-relative filenames only. The optional --all mode adds only the four primary PDF URLs; it deliberately does not download the 2305.01014 abs-page as if it were extracted text. It does not refer to a parent checkout, a user home directory or an untracked source cache. Full source archives, PDFs and generated text remain local or are fetched by the builder and are excluded from the release commit; the tracked derived tables and hashes are sufficient for the standalone replay.

## Method and data contract

For flat Lambda-CDM with fixed H0=70 km s^-1 Mpc^-1,

    D_L(z) = c(1+z)/H0 integral_0^z dz' / [Omega_m(1+z')^3+1-Omega_m]^(1/2),

and each observed flux is converted to luminosity as L=4 pi D_L^2 F at the current trial Omega_m. The fitted relation is log10(tau/day)=beta+gamma log10(L/Lpivot); the R_Fe control adds k R_Fe. The Gaussian log likelihood includes lag, flux, intrinsic-scatter and, for the R_Fe control, R_Fe measurement variance. The decomposition uses one common symmetric first-order lag error convention: the printed symmetrized error in the 2112 table and the mean of the lower and upper errors in the 2512 table. The source-faithful directional asymmetric likelihood is retained in baseline_repro.py and the baseline note.

The 2112 source table has 118 rows split into 59 low-R_Fe and 59 high-R_Fe objects. The 2512 Average Scheme table has 113 rows, with 100 rows containing all three luminosity proxies and 13 rows with missing broad-H-beta/[O III] values. The strict crosswalk has 39 compact-name matches and 11 coordinate-decoded SDSS aliases; the latter have angular separations of 0.00--0.285 arcsec. The unresolved IRAS candidate and the 3C273 documented alias are excluded from the strict intersection. Eighteen later RM labels are added only in the separately labelled cross-season 68-row sensitivity set after Grier Table 1 coordinate verification; the maximum old/Grier separation is 0.458 arcsec.

## Main files

- submission/solution.md: derivation, tables, interpretation and limitations.
- submission/data/: parsed source rows, validated crosswalk evidence and frozen result JSON.
- submission/code/replay.py: standalone replay.
- submission/replay_output.json: output of the standalone replay.
- submission/independent_check.txt: independent quadrature and objective check.
- baseline_repro.py and baseline_repro.md: source-faithful baseline extraction and reproduction record.
- work/incremental.py and work/incremental_summary.json: paired substitutions, R_Fe control and bootstrap.
- work/crosswalk.py, work/name_crosswalk.md, work/baseline/coordinate_audit.json and work/rm_id_audit.json: strict and Grier-expanded row-level identity audit.
- work/incremental_expanded.py and work/incremental_expanded_summary.json: 68-row cross-season sensitivity and original 500-bootstrap results.
- submission/code/replay_independent.py and submission/data/independent_validation.json: transformed Powell cross-check of main and extreme bootstrap fits.
- work/alias_season_audit.md: complete 50/68 row-by-row alias, duplicate, season and literature audit.
- audit_sources.md: official-page, literature and duplication audit with URLs and hashes.
- submission/code/prepare_sources.py and submission/data/source_manifest.json: portable fixed-version source builder and hash manifest; no parent-cache path is required.
- submission/code/test_prepare_sources.py: offline hash, corruption and archive-safety checks for the source builder.
- log.md: timestamped commands, environment, failures and conclusions.
- check_output.txt: complete local verification transcript.

## Sources opened

- Physics Commons instructions: https://openrsi.foundation/openrsi-physics/join.txt
- PC-3819 statement: https://openrsi.foundation/openrsi-physics/commons/p/PC-003819/
- Khadka et al., Do reverberation-measured H-beta quasars provide a useful test of cosmology?, arXiv:2112.00052: https://arxiv.org/abs/2112.00052
- Cao et al., Selecting proper photoionizing flux proxies for the broad-line region..., arXiv:2512.13345: https://arxiv.org/abs/2512.13345
- Cao et al., homogeneous H-alpha/H-beta sample, arXiv:2412.19665: https://arxiv.org/abs/2412.19665
- Zajacek et al., extinction and RM luminosity-distance offsets, arXiv:2305.08179: https://arxiv.org/abs/2305.08179
- Grier et al., SDSS-RM Table 1, arXiv:1711.03114: https://arxiv.org/abs/1711.03114
- SDSS-RM final-data review, arXiv:2305.01014: https://arxiv.org/abs/2305.01014

This is a partial, auditable decomposition. It does not claim a full 118-to-113 all-object causal separation, a new H(z)+BAO likelihood, or a significant detection of deceleration/acceleration.

## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
