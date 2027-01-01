# PC-12792: joint late-event constraints for SN 1987A

This directory contains a reproducible partial result for the Physics Commons problem “Origin of the late neutrino events from SN 1987A”. It replays the public detector baseline and adds a marked non-homogeneous Poisson likelihood for IMB, Kamiokande-II (KII), and Baksan. The likelihood keeps reconstructed energy as an event mark, applies the published IBD cross section, trigger efficiencies, Gaussian energy resolution, KII/Baksan background spectra, IMB efficiency nuisance parameters, independent clock offsets, and the 0.86 IMB dead-time factor.

The result is a constraint on a phenomenological source family. The source is an exponential cooling component plus an optional Gaussian late component with a Gamma (alpha-fit) neutrino spectrum. No Garching time series is redistributed or silently substituted. The model does not identify the physical cause of a late component.

The public baseline replay is in [baseline_repro.py](baseline_repro.py) and its deterministic output is [baseline_results.json](baseline_results.json). It gives 6.23020, 13.95999, 1.52107, and 0.96190 expected events for IMB, KII, Baksan, and LSD for the paper's 50 B, 4 MeV fiducial source. The corresponding paper values are 6.4, 14.0, 1.52, and 0.96.

The production fit is [joint_likelihood.py](joint_likelihood.py). Run it from any checkout with the command: `python3 -B joint_likelihood.py --outdir results --quick`.

The current 30-event fit and independent conditional audit agree on cooling log L=-130.85208915 and a feasible free-pulse point log L=-126.81957533, giving Delta TS=8.06502764 and nominal three-parameter Delta AIC=6-TS=-2.06502764. The pulse point has f=0.241168, t_p=8.042113 s, sigma=2.614588 s, tau=0.927062 s, and all three clocks zero. This finite-start conditional audit is not a proof of a global optimum; boundary and selection effects preclude a discovery interpretation. The earlier response convention gave -130.77581909 and -126.73612212 (TS=8.07939394); these historical numbers and optimizer failures are retained in the log and outputs. The change follows the corrected IMB efficiency treatment; see [log.md](log.md).

The fixed pulse scan in [scan_pulse.py](scan_pulse.py) is an exploratory sensitivity family chosen after inspecting the data. Its chi-square comparison is only a nominal reference; the nonnegative amplitude boundary, unknown clocks, and pulse width make the asymptotic chi-square approximation unsuitable for a discovery claim. The independent exact discrete late-window audit in [scripts/verify12792_scan.py](scripts/verify12792_scan.py) gives minimum product-tail probability 0.00749010522 over starts {6,7,8,9} s and continuous-start probability 0.00650899607; the two-million-draw check gives 0.0075885 and 0.006564. These are conditional on the stated nominal backgrounds and candidate family, not source-versus-background significance.

The fixed-shape window-aware calibration is [validation.py](validation.py). With seed 20270101 and 120 realizations, the 95% likelihood-ratio interval covers 113/120=0.9417; the exact Clopper--Pearson interval is [0.8835, 0.9762]. It tests only a one-dimensional amplitude kernel with shape fixed. Fixed-clock controls in [results/clock_sensitivity.json](results/clock_sensitivity.json) give fixed-template Delta TS=5.5150 for all offsets zero and 3.6873 for (IMB,KII,Baksan)=(0,0,5.247) s. The independent finite-window fit gives Delta TS=7.6768, with a source-coordinate pulse center 8.7734 s and KII offset 11.8009 s; it is a sensitivity calculation and is not used to select a physical conclusion.

The all-event exposure keeps the four KII marks at 17.641, 20.257, 21.355, and 23.814 s as background marks. IMB uses [0,5.582] s, KII [0,23.814] s, and Baksan [-5.247,13] s; the Baksan exposure is 18.247 s and retains event 0 as a background mark. The late sensitivity subset uses KII [9,13] s and Baksan [7,13] s, with 0.748 and 0.207 expected background events. Early/late truncated fits are descriptive only and are not used to choose the conclusion.

All numbers can be regenerated with Python 3.10+, NumPy, and SciPy. The original source PDF and extracted text remain in the coordinator snapshot outside this submission package; their hashes and the commands used to open them are recorded in [log.md](log.md).

A new conditional comparison against Akaho et al.'s digitized fallback templates is detailed in [submission/fallback.md](submission/fallback.md). With the 7--13 s window and the stated common IBD proxy, the older all-rank envelope is 0.0561 and the newer last-rank calculation is 0.03713 (normal ordering) or 0.01226 (inverted); background assumptions move the latter to 0.0666 or 0.0966. The statistic and time window were explored after inspection, and the newer envelope and IMB-overlap variants remain exploratory pending independent mathematical review. The plotted templates do not represent the full fallback family, which is not excluded.

## Continuous search over starts and energies

The [continuous marked scan](submission/continuous_marks.md) allows each detector to choose its start anywhere in [6,10] s and its own energy rank, ending at 13 s. Under the nominal independent backgrounds the joint upper value is 0.011654. The 14-template common-IBD envelope gives 0.092918, rising to 0.245853 with the higher Baksan background. An independent ordered-volume calculation agrees for all 24 detector scenarios. The interval and test direction were selected after inspection. See [the separate finite-window sensitivity analysis](submission/fallback.md) for the corrected five-start comparison.

Reproduce using the commands in [submission/README.md](submission/README.md). The [check transcript](check_output.txt) retains earlier outputs with corrections appended in order.

## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
