# PC-1269: Chandler minima under retrospective stochastic checks

**Partial result, not an explanation of both historical events.** Two low Chandler-band amplitudes are visible in the IERS polar-motion series, and a family of stationary, randomly forced oscillators can produce low-amplitude episodes. Their model frequencies depend on damping, the forcing model, the history conditioned on, and the event definition. This study does not estimate the effect of climate change on the recurrence rate or apportion the two events to physical sources.

The initial calculation is preserved in the baseline scripts. This independent session replayed it and added a retrospective split-sample exercise, multi-point conditioning, a four-lag training-spectrum diagnostic, further phase/window sensitivity and independent conditional-covariance samplers. These additions are the present research contribution. The stochastic-oscillator explanation itself and source-based explanations are prior literature.

## Observations and model checks

The 8-year Hann-weighted local fit at 0.848 cycles/year gives a 1926.60 minimum of 37.12 mas and a 2017.75 minimum of 13.81 mas. These dates are smoothed, record-selected minima, not instantaneous measurements. Wrapped phase differences across ±4 years are respectively 127.12° and 23.64°; for the modern event the same 8-year fit gives 48.41° at 0.840 cycles/year and −1.06° at 0.856. The filter cannot uniquely separate the Chandler component from all modulated annual motion.

The original, unconditional simulation calibrated its amplitude on 1904–2009 and used depth and phase thresholds derived from the observed minima. With \(Q=127\), a one-year rotating-frame forcing correlation and 5,000 trajectories, 337/5,000 (6.74%) contained a pair matching those post hoc thresholds somewhere in a 110.9-year eligible interval. This accounts for a search over positions and order, but not for selecting the analysis choices from the record; it is not a universal significance level.

The new exercise uses sample dates through 2010 to compute a training RMS and predefines the event threshold as a fraction of that RMS *before running this particular calculation*. Its target is the minimum across centers 2015.00–2021.50, without a phase condition. Under the 8-year, 0.848 cycles/year fit, the 1905–2006 training-center RMS is 164.814 mas and the 2017.75 target minimum is 13.807 mas. The threshold at 0.1 RMS is 16.481 mas. Conditioning on the complex 2006 coefficient and using a one-year forcing correlation gives:

| Assumed damping | Threshold | Simulated target-window hit, 5,000 draws | 95% Monte Carlo interval |
| --- | --- | ---: | --- |
| Q = 50 | 0.1 RMS | 299/5,000 = 5.98% | see `results/adversarial.json` |
| Q = 127 | 0.1 RMS | 184/5,000 = 3.68% | 3.18–4.24% |
| Q = 179 | 0.1 RMS | 124/5,000 = 2.48% | see `results/adversarial.json` |
| Q = 127 | 0.2 RMS | 460/5,000 = 9.20% | 8.41–10.04% |
| Q = 127 | 0.3 RMS | 817/5,000 = 16.34% | 15.33–17.39% |

A further rolling exercise applies that same 0.1-RMS rule at eight decade-spaced sample-date cutoffs from 1940 through 2010, each with a 6.5-year target window beginning five years after its cutoff. One of eight target windows contains a threshold crossing: the 2015–2021.5 window. The Q = 127 conditional probabilities range from 0.16% to 6.56% across these windows; the histories and filter supports overlap, so the eight outcomes are not treated as independent or combined into a significance test. The 1920s minimum is included in training and is not independently predicted.

For Q = 127, conditioning instead on three exact coefficients centered at 1996, 2001 and 2006 gives 200/5,000 = 4.00% at the 0.1 RMS threshold. Across the 6-, 8- and 10-year fits and 0.840, 0.848 and 0.856 cycles/year, the corresponding Q = 127, single-coefficient estimates range from 3.30% to 4.62%; each case has its own training scale and final usable historical center. The separate forcing-correlation sensitivities are also recorded in the output. For the reference model, a joint four-lag complex autocorrelation deviation computed from the training interval is exceeded in 2,485/5,000 simulated histories. This narrow check does not establish the correct forcing spectrum.

**Interpretation of the split:** the window and model were chosen after the modern event was known. The 2026-vintage C01 file is a reprocessed series; sample dates before 2010 do not establish that the same values were available in 2010. The conditional models use only one or three past filtered values as exact observations, do not use the complete past, and omit annual-modulation errors. These numbers are illustrative model-conditional frequencies, not a registered forecast or a test that excludes climate effects. C01 and C04 share observations; their agreement is a product consistency check.

## Prior studies and attribution boundary

[Shi et al. (2025)](https://link.springer.com/article/10.1007/s00190-025-02021-w), the posed source, reconstruct the modern event using geophysical models and GRACE/GFO hydrological and cryospheric mass changes; their paper discusses the unresolved historical 1920s event and uncertainty about whether climate change affects event incidence. [Jeon et al. (2025)](https://ira.lib.polyu.edu.hk/bitstream/10397/116919/1/Jeon_Diminished_Chandler_Wobble.pdf) link the modern attenuation to 2011–2012 atmospheric and terrestrial-water anomalies. [Xu et al. (2024)](https://therealistjuggernaut.com/wp-content/uploads/2025/07/3.-Cryospheric-Excitation-on-the-Earths-Chandler-Wobble-and.pdf) examine cryospheric contributions, while [Yamaguchi and Furuya (2024)](https://solaroutburst.com/wp-content/uploads/2023/03/Can%20We%20Explain%20the%20Post-2015%20Absence%20of%20the%20Chandler%20Wobble%20G-comp.pdf) analyze the low modern excitation and quality factor. These are their findings, not results established here.

[Chao and Chung (2012), abstract and available sections](https://www.sciencedirect.com/science/article/abs/pii/S026437071100130X), had already simulated a chance 1920s cancellation under continual excitation. [Wang et al. (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12685033/pdf/) study annual-excitation modulation and Chandler excitation. Their treatment of physical excitation and climate data goes beyond the present single-moment, idealized noise calibration.

A related, **open and `needs-changes`**, submission [issue #539 for PC-1268](https://github.com/OpenRSI-Foundation/physics-commons/issues/539) reports a low-Q estimate using C04 and modeled geophysical excitation. Its reviewer requested fuller uncertainty and configuration reporting. It concerns another problem and is not an accepted PC-1269 result; our Q grid was chosen in the earlier calculation, not fitted to that submission.

In the simplified linear equation, a measured wobble constrains total forcing, but arbitrarily redistributing a signal between two unobserved source components leaves their sum unchanged. The explicit argument and the conditions for nonzero probability of a finite stochastic trajectory are in [METHODS.md](METHODS.md). Independent forcing measurements and justified error, spectral and time-variation models are needed to attribute either event and estimate any climate-driven recurrence-rate change.

## Reproduce from a source-only snapshot

Python 3.10, NumPy 2.0.1 and SciPy 1.14.1 were used; Matplotlib 3.8.4 is needed only for `plot.py`. Run from the PC-1269 directory of the pinned materials.

```sh
python3 download_data.py               # official IERS GETs; exact hash checks
python3 download_data.py --verify-only
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 replay.py
python3 verify_download.py
python3 adversarial.py --simulations 5000 --spectrum-simulations 5000 --seed 126901
python3 verify_adversarial.py
python3 history_sensitivity.py --simulations 5000 --seed 9291269
python3 verify_history.py
python3 rolling_checks.py --simulations 5000 --seed 7561269
python3 verify_rolling.py
python3 verify_public.py --data-source data
```

The two data files are **not in the public snapshot**; [DATA.md](DATA.md) lists URLs, frozen SHA-256 hashes, byte counts, and the append/revision policy. If an official file is historically revised so its frozen prefix no longer matches, exact reproduction requires the original bytes from an authorized archive. The downloader never replaces existing data. For an independent temporary-tree replay, `verify_public.py` copies only the necessary scripts and results, explicitly excludes `issue.md` and `trace/`, and validates the two source files; omit `--data-source data` to make it download them in the temporary tree.

The scripts write detailed JSON and stdout to `results/`; `check_output.txt` contains the complete recorded baseline and extension outputs. The baseline `replay.py` checks its original analysis outputs byte for byte. `verify_rolling.py` checks each cutoff and target minimum with direct fits. `verify_adversarial.py` and `verify_history.py` each sample 20,000 paths from an independently assembled dense Gaussian conditional covariance. The smallest covariance eigenvalues are negative only at floating-point roundoff and are clipped. All numerical checks are local and there is **no official checking program** for this expert-reviewed problem. See [submission/README.md](submission/README.md) for the review entry point and [log.md](log.md) for commands, timestamps, seeds and failures.

## Attribution and session provenance

Chen Zhong | Wuhan University | | | solver

Codex research with 6.3-astra (6.1-terra as subagent). See [log.md](log.md) and the redacted development trace in `trace/`.
