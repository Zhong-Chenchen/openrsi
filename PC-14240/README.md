# PC-14240: QPP selection and observed host-flare relationships

This repository contains a **partial and exploratory** investigation of
[Physics Commons PC-14240](https://openrsi.foundation/openrsi-physics/commons/p/PC-014240/).
It does not establish a selection-corrected intrinsic solar-flare population
law. The publicly available inputs are downloaded at fixed versions and checked
against SHA-256 digests; the downloaded third-party documents, source tables,
and original observational files are retained locally but are not part of the
redistributed repository.

## What is supported

* For the 18 M-class events listed in the HEL1OS paper, all hypothetical
  completions of missing P1 depth ranks and all positive event weights with a
  global maximum/minimum ratio at most two give negative weighted Kendall
  tau-a scores: the exact upper bounds are −1/19 (8–11 keV) and −13/293
  (11–14 keV). The first weights allowing a nonnegative score occur at global
  ratios 2.37202076638 and 2.31967074843, respectively. Including the
  explicitly No-QPP event requires assigning it a hypothetical depth, so this
  is a stress test, not an observed physical value. Excluding that event
  yields upper bounds −29/269 and −20/247 and tipping ratios 2.73786203673
  and 2.57056253192 for the 17 events with any P1. These are exact bounds
  for these listed events, not population confidence intervals or verified
  selection probabilities; the two bands share events.
* The 2026 HEL1OS paper's Table 1 contains 18 listed M-class events, including
  one marked no QPP; 16 have an 8–11 keV P1 depth. Recomputing those 16 values
  gives a mean of 4.871875% and a median of 2.355%. The paper describes about
  2.3% as a mean in its conclusions. Independent extraction of the original
  vector graphics gives an 8–11 keV mean of 4.5494% and median 2.355%; its
  mean panel contains three event trajectories not matched in Table 1, while
  the median panel matches the 17 P1-bearing events. Their provenance and the
  intended sample are unknown; this is an audit, not an attributed correction.
* In that selected single-band P1 sample, the post-hoc M>=5 / M<5 geometric
  mean depth ratio is 0.3439 (eight flares in each group). If the ratio of the
  largest to smallest inclusion probabilities within each group is at most
  `Gamma=2` and the other stated assumptions hold, the empirical
  inverse-weight sensitivity interval is [0.2295, 0.5221]. Its upper endpoint's
  95% percentile bootstrap interval is [−1.3944, −0.0785] on the log scale.
  These are not unconditional population confidence bounds, and no HEL1OS
  selection function or common phase has been established here.
* The public AFINO GOES catalogue includes non-detections, but its selection
  differs from the 5,519 events of Hayes et al. (2020). Its correlations are
  a consistency check, not a reproduction of that publication's coefficients.
  In 14 real GOES-15 light curves with sinusoidal injections, paired
  400-second/full-window amplitude thresholds have median ratios of 3.0, 2.0
  and 2.0 for periods 16, 32 and 64 s, respectively (6, 9 and 4 usable pairs).
  These are coarse-grid diagnostics from a separately calibrated three-frequency
  detector, not AFINO completeness; the cropped window also changes the phase
  of the flare, and off-target real-data controls reveal possible model mismatch.
  See [`goes/README.md`](goes/README.md) for the full scope and limitations.

The rank-score definition, proofs, exact event-set comparisons and tipping
points are in [`submission/rank_derivation.md`](submission/rank_derivation.md).
The separate earlier geometric-mean sensitivity calculation and its bounded
probability assumptions are in [`submission/derivation.md`](submission/derivation.md).
The publisher-data and figure audit is in
[`baseline/REPRODUCTION_LOG.md`](baseline/REPRODUCTION_LOG.md); the distinction
between existing and new work is documented in [`survey/audit.md`](survey/audit.md).
The sequence of searches, failures, commands, and results is in
[`log.md`](log.md), with additional chronological detail in those reports.

## Reproduction

Use Python 3.10 or later, NumPy and SciPy, Poppler's `pdftotext`, and the shell
utilities `curl` and `sha256sum`. Network access is required to retrieve the
pinned public source files. Run from this directory with one compute thread:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 submission/fetch_hel1os.py
python3 baseline/analyze.py --pdf verification/inputs/2610.39866v1.pdf
python3 baseline/audit_figure.py --pdf verification/inputs/2610.39866v1.pdf \
  --source verification/inputs/2610.39866v1.source
python3 -B submission/verify14240_rank.py . verification/inputs/2610.39866v1.pdf submission/solar-rank.json
python3 -B submission/verify14240_threshold.py verification/inputs/2610.39866v1.pdf submission/solar-threshold.json
python3 submission/selection_bounds.py --pdf verification/inputs/2610.39866v1.pdf
sh goes/run_all.sh
```

The optional command `python3 submission/fetch_references.py` separately
downloads and verifies the six cited arXiv papers. The checks use SHA-256-pinned input files and do not refer to an issue draft,
the parent project, usernames or machine-specific aliases. Data provenance
and additional GOES reproduction commands are in `goes/`. The complete
automated replay and its captured output are in `check_output.txt`.

## Sources and scope

The main sources actually opened for this work are Kanaujiya et al.
([arXiv:2610.39866v1](https://arxiv.org/abs/2610.39866v1)); Hayes et al.
([arXiv:2004.11775](https://arxiv.org/abs/2004.11775)); the
[AFINO catalogue](https://aringlis.github.io/AFINO/), whose maintainers request
citing [Inglis et al. 2015](https://doi.org/10.1088/0004-637X/798/2/108)
and [Inglis et al. 2016](https://doi.org/10.3847/1538-4357/833/2/284); and
[NOAA GOES XRS data](https://www.ncei.noaa.gov/products/goes-1-15/space-weather-instruments).
The earlier survey, further opened papers, fresh issue search and precise
retrieval records are in `survey/audit.md`. The source paper's non-exclusive
arXiv distribution license is not treated as permission for us to redistribute
its PDF or complete extracted tables.

## Shared two-band weight result

The low-band rank sensitivity can also be tested with **one event-weight vector
shared by both 8--11 and 11--14 keV scores**. The independent
[`baseline/joint_ratio.py`](baseline/joint_ratio.py) verifier gives a strict
multi-objective lower bound. At a global ratio `Gamma=2.5`, integer weight units
2 and 5 yield an exact maximum of `-5` for the scalarized numerator
`2*N_8-11 + N_11-14` over all `2^18` weight corners and all admissible missing
rank completions. Each interior weight vector is a multi-affine interpolation
of corners, so no interior vector can make both numerators nonnegative.

A shared explicit witness at `Gamma=2.55` upweights events
`2,3,7,11,15,16,18`, puts the hypothetical event 11 below all reported depths,
and event 7 above all reported depths in both bands. The exact weighted Kendall
scores are `331/155161` (8--11 keV) and `9/155161` (11--14 keV). Thus the
shared-vector tipping ratio lies in `(2.5, 2.55]`. This is a finite-sample
sensitivity certificate and does not estimate a physical selection function.
The exact joint minimum is not claimed because a multi-objective optimum may be
interior rather than a single corner.

The shared-vector certificate has an independent replay that uses the separate
PDF parser and ordered-rank enumeration in
[`verification/check_joint_ratio.py`](verification/check_joint_ratio.py). Both
commands use the pinned input at `verification/inputs/2610.39866v1.pdf`:

```sh
python3 -B baseline/joint_ratio.py \
  --pdf verification/inputs/2610.39866v1.pdf \
  --output verification/work/joint_ratio_baseline.json
python3 -B verification/check_joint_ratio.py \
  --pdf verification/inputs/2610.39866v1.pdf \
  --output verification/work/joint_ratio_independent.json
```

The independent replay checks all 306 ordered insertions of events 7 and 11 in
each low-energy band against the same `2^18` event-weight corners. It obtains
`max(2*N_8-11+N_11-14)=-5` at Gamma `5/2`, then verifies the Gamma `51/20`
shared witness with exact rational scores.

## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
