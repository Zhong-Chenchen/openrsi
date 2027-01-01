# A conditional constraint and measured-background selection diagnostics

## Claim

This is a **partial result**, not a determination of the intrinsic QPP
population. In each of the 8–11 keV and 11–14 keV HEL1OS bands, consider the
18 listed M-class events, complete every missing P1 depth with an arbitrary
hypothetical rank, and allow every positive event weight provided their global
maximum/minimum ratio is at most 2. The resulting weighted Kendall tau-a
scores have sharp upper bounds −1/19 and −13/293, respectively. The first
global ratios that allow a nonnegative score are 2.37202076638 and
2.31967074843. Because one event is explicitly labelled No QPP, assigning it
a depth is a counterfactual stress test: restricting to the 17 events with
any P1 gives maxima −29/269 and −20/247 at ratio 2, with first nonnegative
ratios 2.73786203673 and 2.57056253192. All these bounds refer solely to the
listed finite sample, share events across energy channels, assume known GOES
classes and fixed reported depth ranks, and make no claim about a population
confidence interval, verified weights or synchronized flare phases.

The complete weighted-score definition, proof, witnesses and separate exhaustive
threshold calculation are in [rank_derivation.md](rank_derivation.md). For the
13 common flares the Gamma=2 maximum is negative in all four bands; neither
that observation nor the two overlapping low-energy bands is an independent
replication. P1 periods have different rank-score ranges, as stated there.

As a separate, earlier analysis of 16 reported M-class HEL1OS 8–11 keV P1 measurements, the
geometric mean relative modulation depth for the eight M5.0-or-larger events
divided by that for the eight smaller M events is 0.3439. If every QPP-bearing
event in the target population has nonzero probability of inclusion and the
ratio between the largest and smallest inclusion probability within each
class group is at most two, the sharp **empirical** inverse-weighted ratio
interval is [0.2295, 0.5221]. The 5,000-resample, group-stratified bootstrap
95% percentile interval for the upper **log** endpoint is [−1.3944, −0.0785].
This is an endpoint uncertainty summary, not an exact 95% confidence set for
the population identified region. The group split was chosen after inspecting
the data. The unknown probability bound, the paper's event-selection process,
the measurement error in depth, and a uniform flare phase are not established.

The derivation in [derivation.md](derivation.md) proves the empirical extrema
and states the additional assumptions needed for any population interpretation.
The sensitivity parameter is not learned from GOES or transferred between
instruments. A possible zero-probability region makes the population relation
non-identifiable without further assumptions or measurements.

## Input baseline and independent checks

The pinned Kanaujiya et al. (2026) [arXiv:2610.39866v1](https://arxiv.org/abs/2610.39866v1)
PDF gives 18 M-class events, one labelled No QPP. The baseline code checks
all 18 event records and 79 P1/P2 component values in the PDF against the
author's TeX source. There are 16, 16, 13 and 14 P1 measurements in the four
successive HEL1OS energy bands. The 8–11 keV table values have mean 4.871875%
and median 2.355%.

The manuscript conclusion describes approximately 2.3% as a mean. An audit of
the underlying vector paths finds that the mean figure contains three paths
not matched to Table 1 and has 8–11 keV mean 4.5494%, while the median figure
contains exactly the table's P1 paths and gives 2.355%. The cause, authors'
intended sample, and identities of the additional paths are unknown. This
audit is distinct from our class-depth sensitivity analysis.

Hayes et al. ([arXiv:2004.11775](https://arxiv.org/abs/2004.11775)) used
5,519 background-reclassified, duration-filtered GOES events and reported a
detected period–duration Spearman coefficient of 0.67. Their complete
event-level list was not recovered, so that number was not reproduced. Their
4096 synthetic-flare experiments already tested one finite-window selection
scenario; the present measured-background diagnostic is not a replacement for
their detector or a correction of their fitted population relationship.

## GOES measured-background diagnostic

We used the pinned public AFINO catalogue and NOAA GOES-15 1–8 Å light curves.
The catalogue's 2011–2018 reported M/X entries of at least 400 seconds number
723, including 235 Yes and 488 No; the trigger population is incomplete and
not identical to Hayes et al.'s cohort. Its detected-only period–duration
Spearman coefficient is 0.735. These descriptive numbers do not establish
intrinsic scaling or QPP occurrence rates.

We selected the first eight distinct 2011 dates in the catalogue and 14 usable
full-flare windows, injected sinusoids into the real backgrounds, and measured
the first tested semi-amplitude at which at least half of 32 phases cross a
three-frequency detection threshold. The amplitude unit is the full-window
peak minus median preflare flux. For window pairs where the original target
bin is below threshold in both settings, the following medians are calculated
from the discrete amplitude grid:

| Comparison | Period | Usable pairs | Median threshold ratio |
|---|---:|---:|---:|
| 400-second peak-centred / full, raw | 16 s | 6 | 3.0 |
| 400-second peak-centred / full, raw | 32 s | 9 | 2.0 |
| 400-second peak-centred / full, raw | 64 s | 4 | 2.0 |
| 30-second detrend / raw, full | 64 s | 10 | 3.0 |

An independent time-domain audit found that two of the ten 30-second-detrend
pairs require injected sinusoids that make total flux negative at some phases;
excluding these pairs leaves eight and a median ratio of 2.0. Negative fluxes
occur at still larger amplitudes in additional simulations. Those injections
are mathematical stress tests and are not physically valid light curves.

Thresholds were calibrated against an observationally estimated smoothed
power spectrum using 1,024 stationary Gaussian surrogates per setting and
tested on another 1,024. There were 845 exceedances in 73,728 held-out
surrogates (1.15%, conditional on that model). Observed non-target frequency
controls exceeded the threshold in 16 of 72 overlapping settings, including
3 of 14 full, raw windows; these may include real signals, leakage, or model
misspecification and do not provide a calibrated false-alarm rate.
Cropping also changes the part of the flare and its background, so it does not
isolate window length. Grid values, quality and baseline flags, fixed seeds,
failures, and controls are in [goes/README.md](../goes/README.md) and
[goes/results/pair_comparisons.json](../goes/results/pair_comparisons.json).
No detection efficiency is inferred for HEL1OS, and no sinusoidal injection
recovers damping times or accounts for the unknown pulse population.

## What remains open

An intrinsic relation would require a well-defined phase and denominator,
inclusive triggering information and nondetections, validated detection
probabilities for the same instrument and phase over amplitude, period,
background and duration, and independent data to test the inferred relation.
We have not inferred absolute HXR amplitudes, loop scales, released energies,
or phase-specific damping relations. In particular, this work should not be
described as proof of the inverse HEL1OS class-depth relation or as a refutation
of Hayes et al.'s period–duration association.
