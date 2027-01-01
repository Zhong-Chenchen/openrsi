# PC-4766: Stellar-stream pole excess audit

This repository contains a reproducible partial result for Physics Commons PC-4766. It separates the paper's fixed direction from an all-direction scan, replays the 2020 anchor table, and audits the pinned galstreams catalogue.

The original published table gives 20 central hard hits among 64 axes. The authors report a membership-probability sum of 19.75 and use an integer threshold of 19 without specifying a rounding rule. In galstreams commit 6a304c05bea7f774390a11082ea127719e99b70a, 141 enabled unique stream names give 32/141 hits at (180 degrees,-60 degrees), with nominal isotropic binomial tail 0.24021760487156407. Removing explicit disk/warp or possible ACS-associated names gives 29/138 (tail 0.4160730365184344). Discovery-year, data-rich, distance, latitude and conservative co-ancestry masks are recorded in the result table.

After the three disk-mask exclusions, **all 12 choices of one representative each for AAU, Cetus and Jhelum give 29/134 hits** under both endpoint transforms. The nominal isotropic tail is 0.34988567. The latitude-preserving tail spans 0.86238661–0.87385634 with solar-height rotation and 0.86166574–0.87319097 under the simplified translation. Each range covers every fixed probability distribution on those 12 choices. Section 3 of [the derivation](submission/derivation.md) gives the selection assumptions, scope and separate group-mean controls. The [certificate](submission/verification/representative_sensitivity.json) records all combinations and the seven individual projections.

The full-sphere scan of the original 64 axes has a maximum of 25, with an isotropic simulation tail of 223/2000 = 0.1115 (95% Clopper-Pearson interval [0.0980,0.1261]). For the 141 enabled names the simplified transform gives maximum 46, tail 265/2000 = 0.1325 ([0.1179,0.1481]). Solar-height rotation gives maximum 47, tail 157/2000 = 0.0785 ([0.0671,0.0912]). Both transforms give the same fixed-direction counts. These calibrations assume isotropy.

The repository also proves a distribution-free hard-count lower bound under independent identically distributed axes: for n=64 and threshold 19, every full-sphere scan has tail at least 0.125350533608887. At threshold 20 the lower bound is 0.06632875038970167. This bound does not apply to weighted membership sums, non-identical survey strata, shared progenitors or a data-dependent sample.

A targeted selection check independently randomizes the observed pole longitudes while preserving each absolute latitude. Every event uses |u dot a|, so north/south axis signs are combined. It has conditional mean count 35.0894, above the observed 32. Its exact fixed-direction tail is 0.7938496114342094 for K>=32 (2,000 draws: 1,576 exceedances, CP95 [0.7694,0.8057]). Thus the observed count is not unusually high under this latitude-preserving, uniform-longitude null. This auxiliary exchangeability null does not establish that latitude is irrelevant and does not stand in for a full stream-detection selection function.

The coordinate audit is in submission/verification/astropy_coordinate_audit.md and records the unavailable Astropy imports, the public-frame geometry, R/z sensitivity, Sagittarius treatment and comparison with the original galstreams ECSV pole tracks. The public frame reference is https://docs.astropy.org/en/stable/coordinates/galactocentric.html; astropy is unavailable locally, so this is an independent implementation of the documented geometry.

## Replay

From the PC-4766 directory, run `python3 -B submission/verification/check_representatives.py` for the new fixed-direction test alone. It verifies both the stored certificate and fresh output from `python3 -B submission/verification/representative_sensitivity.py`. The full replay below uses Python 3 and a C++17 compiler.

    cd PC-4766
    python3 submission/reproduce.py --mc64 0 --mc141 0 --uncertainty-draws 2000
    python3 submission/verification/independent_scan_check.py
    python3 submission/verification/independent_bound_check.py
    python3 submission/verification/counterexample_nonidentical.py
    python3 submission/verification/conditional_longitude.py
    python3 -B submission/verification/check_representatives.py
    g++ -O3 -std=c++17 -o submission/verification/scan_mc submission/verification/scan_mc.cpp
    submission/verification/scan_mc 2000

The first command writes submission/results.json and submission/results_table.csv. The C++ command performs 2,000 independent with-replacement exact all-direction scans at each of n=64 and n=141 and reports exceedance counts and histograms. check_output.txt retains the complete local replay transcript; this Founding problem has no checking program, so the checker verdict is recorded as such. submission/derivation.md gives the formulas and assumptions, and submission/data_description.md documents every replay input.

To rebuild both CSV inputs from original archives, use the standalone script with either local paths or the fixed public URLs:

    python3 submission/rebuild_inputs.py --galstreams-zip /path/to/galstreams.zip --riley-source /path/to/2001.11564.source --out work/rebuild
    python3 submission/rebuild_inputs.py --galstreams-url https://codeload.github.com/cmateu/galstreams/zip/6a304c05bea7f774390a11082ea127719e99b70a --riley-source-url https://arxiv.org/e-print/2001.11564 --out work/rebuild

It verifies the pinned SHA256 values, extracts only master_log.txt, selected summary ECSV files and the two Riley tables plus main.tex, checks 217 master rows / 141 unique On rows / 141 ECSV rows, normalizes TeX diacritics, and writes an audit file. Raw archives remain outside the package.

The rebuild command is the public reconstruction step. The files to publish are README.md, log.md, check_output.txt, submission/rebuild_inputs.py, submission/reproduce.py, submission/data/*.csv and metadata, submission/derivation.md, submission/data_description.md, submission/results*.{json,csv}, and submission/verification/*.py with their JSONL/JSON outputs. The raw galstreams ZIP, Riley source archive, extracted source tree and local replay work directories stay local.

## Inputs and sources

The original source archive and extracted LaTeX tables were opened from arXiv:2001.11564. The later review/progress papers opened were arXiv:2405.19410, arXiv:2508.05733 and arXiv:2510.14929. The galstreams catalogue paper opened was arXiv:2204.10326. The galstreams source was downloaded at the GitHub commit above; its README states that the v1.2 library contains more than 200 tracks corresponding to 141 distinct streams.

The official problem page and participation instructions were opened at https://openrsi.foundation/openrsi-physics/commons/p/PC-004766/ and https://openrsi.foundation/openrsi-physics/join.txt. The only PC-4766 issue found in the refresh was the already closed and upheld citation correction https://github.com/OpenRSI-Foundation/physics-commons/issues/10855. It is treated as prior background and is not claimed here. The correction says Bonaca and Price-Whelan do not provide an independent pole-isotropy test; their review discusses the discovery selection function and cites the earlier Riley and Strigari result.

All source hashes, request timestamps, duplicate checks, and the failed read-only live refresh attempts are in source_audit.md. No network publication, push, issue comment, signature, or contact was made.

## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
