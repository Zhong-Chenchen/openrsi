# Independent review of the GOES injection diagnostic

Reviewed 2027-01-01T12:30:19Z. The version audited is identified by SHA-256:
`inject_goes.py` = `587f00f726d852cd97a019ec9239e3659157a27585fd96af1b4041d7017c6d87`;
`calibrated_injections.py` = `c02ad60d8d619d63595e1e58d93ba7ab4751ab6d40ba0cdf16f7fc3a6006b5a1`;
`calibrated_injections.json` = `335056b56fe5afd37eb0b1e8d36c89036eaf6d0d1e5d5efe2c0e54fb3ad93ee4`.
All individual input hashes, including the eight NOAA files, are recorded in
`independent_goes_checks.json`. The review script detects changes to inputs
during a run. No file in `goes/` was modified by this review.
The audited JSON hash above identifies the initial NumPy 1.26.4 run; a later
NumPy 2.0.1 replay produced different floating-point output bytes while all
216 event/window/period, baseline-flag and first-threshold fields and the
complete paired-comparison results agreed. The initial output is retained
locally; the committed numerical output may carry the later hash.

## Judgment

The corrected, model-calibrated code supports a **small, conditional
algorithm diagnostic**: in these observed GOES windows, its finite-window
and detrending choices change the injection amplitude needed for a fixed
target-frequency score to cross its threshold for at least half of the
sampled phases. It is not an AFINO injection, a true-solar false-alarm
calibration, a phase-controlled estimate of intrinsic QPP completeness,
or a correction of a period–duration, class–depth, or other population
relation. The earlier `inject_goes.py` threshold and its `injection_*`
summaries are explicitly heuristic and should not be quoted as calibrated
error rates or as the primary scientific result.

## Time, flags and event windows

Independent parsing of the NOAA CSV header confirms the code uses
`B_QUAL_FLAG` and `B_FLUX`, associated with the GOES long-X-ray channel.
The NOAA timestamps match the date of each input file and are strictly
increasing; UTC is identified in the file metadata. The code uses a
same-date, non-midnight-crossing interval and explicitly excludes nonzero
quality flags, nonfinite fluxes and nonpositive fluxes. All 14 selected
flare intervals and their 120–20 s preflare background intervals contain
zero such discarded samples. The preflare windows have at least 48 valid
samples. This check does not independently validate NOAA calibration or
establish that a valid flag removes every systematic error.

The native median spacing is approximately 2.047 s and the largest native
gap within these intervals is 2.050 s. The data are interpolated to a 2.0 s
grid, not merely relabelled as 2.0 s cadence. Because interpolation is
limited to native points within the selected interval, NumPy's endpoint
behavior can extend the first or last valid value slightly outside that
subset: the largest such amounts among these events are 0.970 s at the
start and 0.833 s at the end. The full grid length can round the nominal
catalogue duration up by one 2 s sample. The code intentionally does not
support events crossing midnight.

The scale used in both implementations is **not the native sampled peak**:
it is `max(interpolated full-window B_FLUX) - median(good native preflare
B_FLUX)`. For these 14 events the ratio of that value to
`max(native good full-window B_FLUX) - median(good native preflare B_FLUX)`
is 0.999485–1.0, so the numerical distinction is very small here. The same
full-window scale is retained for the crop, permitting a matched absolute
semiamplitude comparison. It does not normalize to the instantaneous flare
excess, and operational units do not by themselves establish science-grade
absolute calibration.

## A material window-selection boundary

Although the catalogue filter permits events of at least 400 s, the
`peak_400s` branch currently checks `len(trace) < 400` on a 2 s grid. It
therefore requires **400 samples, about 800 s**, before taking its 200-sample
(400 s) crop. Of 14 analyzed events, 10 are admitted; all four omitted events
are catalogue `No` cases, with durations 717, 717, 598 and 418 s. All four
do contain enough samples to form a 400 s crop. The current `STATUS.md`
discloses the 800 s restriction, so this is not a hidden claim if the
restriction is deliberate. If the intended rule is simply at least 400 s,
the guard and all associated results need a rerun; changing only the prose
would not produce that analysis. The crop comparison also changes the
observed portion of the flare, so it cannot isolate length from flare phase
and changing background.

## Injection normalization, algebra and physical limits

The injected signal is a constant-amplitude sinusoid, not a damped pulse
train: its **semiamplitude** is the grid value times the full-window
peak-minus-preflare scale. The chosen amplitudes and the 32 evenly spaced
phases are deterministic; no fresh photon-counting noise is added. The
fraction of phases crossing threshold is therefore a conditional phase
fraction for the same observed noise realization, not a population-level
probability or empirical completeness estimate. The first grid value with
phase fraction ≥0.5 is coarse, generally on a factor-two grid, and should be
called the *first tested 50% crossing*. Among the 216 period-specific saved
responses, 28 are not monotone across every amplitude step, although none
falls below 0.5 again after its first 0.5 crossing on this grid.

An independent direct time-domain implementation reproduced every saved
phase-response value for the 2011-02-13 17:28:01 event: 2 windows × 3
detrend widths × 3 periods × 14 amplitudes × 32 phases = **8,064 direct
injections**. This validates the FFT linearity shortcut and the published
threshold crossings for that event, given the thresholds in the saved JSON;
it is not a second calculation of the surrogate threshold or of the
underlying light-curve catalogue. Across all 216 saved responses, zero
amplitude correctly matches the pre-existing score, and a pre-existing
above-threshold peak is excluded from the corrected m50 summaries.

The additive injection can make the total observed irradiance negative.
At the reported first 50% crossing this occurs for all 32 phases in three
full-window, 64 s period, 30 s-detrend settings: 2011-02-09 01:23:01,
2011-02-14 17:20:01 and 2011-02-16 14:19:00. Two of those are included in
the ten-pair 30 s versus no-detrend comparison. Removing any pair with
negative irradiance in any of its 32 phases changes the median ratio from
**3.0 (n=10)** to **2.0 (n=8)**. This is a post-hoc sensitivity check,
not a correction of the study. Values involving negative irradiance remain
legitimate numerical stress tests but should not be presented as physical
signal recovery. At 32 s and an amplitude of 0.064 of the chosen scale, at
least one negative-flux phase occurs in 8 of the 14 full observations.

The 30 s high-pass filter itself strongly attenuates a 64 s sinusoid. Away
from reflected boundaries, the centered 15-point boxcar-subtraction transfer
function on a 2 s grid is

`H(P,w) = 1 - sin(w*pi*2/P) / (w*sin(pi*2/P))`.

Thus `H(64,15) = 0.323122` and its reciprocal is about 3.09; the 61-point
(`122 s`) filter gives `H(64,61) = 1.04855`. This provides a direct
processing explanation for why the 30 s detrending comparison can need a
larger injected amplitude. Boundaries, the observed spectrum, sideband
normalization, target-peak exclusions and coarse amplitude grid also enter
the actual ratio, so the formula alone does not prove the reported median.

## Detector and false-positive interpretation

Neither implementation runs AFINO. The corrected detector searches three
fixed injected periods and adjacent Fourier bins; its local median-sideband
score is calibrated separately for each event/window/filter using 1,024
stationary Gaussian surrogates drawn from a smoothed PSD estimated from the
observed trace. A disjoint set of 1,024 surrogate draws per setting is used
for validation. I independently aggregated **845/73,728** held-out
exceedances across 72 settings (1.146%). This is conditional on that
data-fitted null family and its PSD estimate. It is not the false-alarm rate
of real GOES flares, and it does not control all frequencies, all filters,
all windows, or all events simultaneously.

The saved real-data frequency-control exceedances are **16/72** settings;
these settings overlap in events and filters, and the controls can contain
real oscillations, leakage or nonstationarity. They do not provide a known
real-data false-positive rate. Conversely they provide no grounds to claim
that the simulated 1.146% rate transfers to real observations. The null model
does not propagate uncertainty in fitting the spectrum or address all
nonstationarity and red-noise alternatives.

## Independent reproduction

From the `PC-14240/` directory with NumPy installed:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 baseline/independent_goes_checks.py
```

The script is separate from and does not import `goes/` implementation
modules. It reconstructs the data masks and peak scale from the original
NOAA CSVs; independently injects signals in the time domain for the 8,064
checks above; validates the saved zero-amplitude handling; aggregates the
surrogate and control counts; audits positivity and the crop guard; and
writes only `baseline/independent_goes_checks.json`. The local run used
Python 3.10.19, NumPy 1.26.4, and one BLAS/OpenMP thread. The retained NOAA files and catalogue must be
present under `goes/` to rerun it.
