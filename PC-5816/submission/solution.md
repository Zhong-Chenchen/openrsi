# PC-5816 · A matched test of Balmer residual slopes

[Full comparison and proofs](paired_masses.md) · [Reproduction](../README.md) · [Input audit](../source_audit.md)

The four controlled slopes from plotted reverberation mass ratios for 28 sources are −0.10339, −0.16079, −0.18954, −0.25802. With independent host dispersions as mass proxies they are −0.12895, −0.15829, −0.11020, −0.14104. Excluding three flagged host error estimates reverses the direction of the mass change in both Hβ fits. The accompanying selection analysis derives and independently checks all eight finite-sample sign thresholds. A separate primal and dual witness gives a simultaneous four-panel threshold for 13 missing proxies.

## Baseline

The D'Agostini likelihood, asymmetric lag propagation, flux-to-luminosity calculation, and the fixed flat baseline are written in `../derivation.md` and implemented in `src/run_analysis.py`. The point fits are H-alpha/broad H-alpha (beta,gamma,sigma_int)=(2.357,0.584,0.242), H-alpha/L5100=(1.561,0.515,0.269), H-beta/broad H-alpha=(2.160,0.605,0.226), and H-beta/L5100=(1.394,0.573,0.249).
