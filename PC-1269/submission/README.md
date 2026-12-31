# PC-1269 review entry point

This is a **partial result** for expert review; there is no official checking program. The evidence, exact claim and limits are in the parent [README.md](../README.md), with the complete calculation and mathematical derivations in [METHODS.md](../METHODS.md).

The new result is a retrospective split-sample check of a model-conditional low-amplitude event, including parameter, history-conditioning, threshold, extraction and four-lag autocorrelation sensitivities. It does not determine a physical excitation spectrum or attribute a historical event to climate change. The assumed Gaussian oscillator, the reference amplitude scale, date boundaries, historical reprocessing and post-selection limitations are fully specified in `METHODS.md`.

- Frozen IERS input URLs, hashes, byte counts and reproducible source-only installation: [DATA.md](../DATA.md) and `download_data.py`.
- Original two-event calculation: `analyze.py`, `verify.py`, `replay.py`, `results/summary.json`, `results/envelope.csv`.
- Split-sample and spectrum calculation: `adversarial.py`, `results/adversarial.json`, `results/adversarial-output.txt`, `verify_adversarial.py`.
- Three-value historical conditioning: `history_sensitivity.py`, `results/history-sensitivity.json`, `results/history-output.txt`, `verify_history.py`.
- Rolling historical-origin checks: `rolling_checks.py`, `results/rolling-checks.json`, `results/rolling-output.txt`, `verify_rolling.py`.
- Complete captured outputs: [check_output.txt](../check_output.txt); independent sampler outputs are also in `results/`.
- Source-only, no-issue/no-trace replay: `verify_public.py`. Read the parent README for commands and dependency versions.
