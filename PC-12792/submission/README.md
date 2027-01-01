# Submission package for PC-12792

This package is the self-contained answer material for the Physics Commons problem. The runnable source files are in the parent directory so that the same code is used by the local replay:

* joint_likelihood.py: marked non-homogeneous Poisson fit with cooling and optional Gaussian pulse;
* baseline_repro.py: deterministic replay of the public 2308.01403 detector baseline;
* validation.py: 120-replicate fixed-shape overlap-window calibration;
* scan_pulse.py: post-data start/width sensitivity scan with nominal chi-square references;
* clock_sensitivity.py: broad-clock versus fixed-offset controls;
* scripts/verify12792_profile.py: independent conditional full-event profile audit;
* scripts/verify12792_scan.py and scripts/verify12792_mc.py: exact discrete/continuous late-window scan and Monte Carlo cross-check;
* scripts/profile_analysis_window.py: independent Powell fixed-window sensitivity replay;
* scripts/akaho_data.py and scripts/check_figures.py: fixed-PDF extraction and independent page-coordinate cross-check;
* scripts/fallback.py and scripts/maximum_mark.py: conditional common-IBD-proxy count tests and exploratory amplitude envelopes;
* scripts/check_maximum_mark.py: finite independent Poisson-sum and envelope audit (not a coverage proof).

Run from the package root with Python 3.10+, NumPy, and SciPy:

    python3 -B baseline_repro.py > baseline_results.json
    python3 -B joint_likelihood.py --outdir results --quick
    python3 -B validation.py --reps 120 --seed 20270101
    python3 -B scan_pulse.py
    python3 -B scripts/profile_analysis_window.py --outdir results/window --reps 40 --starts 4

The full derivation is [solution.md](solution.md), the event and detector transcription is [data.md](data.md), and the full local replay transcript is [../check_output.txt](../check_output.txt).

For the fallback figures use the fixed-version PDF with SHA-256 `a432b6d493127ee11b9e14cd3838781d77cec5ae0576db290e7dee59a9e07e12`, available from https://arxiv.org/pdf/2304.11150v2. Supply it as `akaho.pdf` in the topic root, or let the extractor download and verify it. Poppler `pdftocairo` is needed for the independent check. Run:

    python3 -B scripts/akaho_data.py --pdf akaho.pdf
    python3 -B scripts/check_figures.py akaho.pdf
    python3 -B scripts/fallback.py results/fallback.json
    python3 -B scripts/maximum_mark.py results/fallback.json results/maximum-mark.json
    python3 -B scripts/check_maximum_mark.py > results/check-maximum-mark.txt

The result and its limitations are described in [fallback.md](fallback.md).
* scripts/window_family.py: descriptive two-stratum scan plus exploratory five-window Bonferroni comparison;
* scripts/check_window_family.py: independent endpoint, monotonic-grid and Bonferroni replay.

The corrected window-family replay is:

    python3 -B scripts/window_family.py results/window_family.json > results/window_family_output.txt
    python3 -B scripts/check_window_family.py results/window_family.json > results/check-window-family.txt

The [continuous marked scan](continuous_marks.md) uses the same tabulated templates and event times.

    python3 -B scripts/continuous_marks.py results/continuous_marks.json
    python3 -B scripts/check_continuous_marks.py results/continuous_marks.json results/continuous_mc.json
