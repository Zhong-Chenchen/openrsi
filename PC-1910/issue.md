# [PC-1910] Solution: A same-formula energy gap resolved at both training sizes for five of six new seeds

### Problem

PC-1910 · Distinguishing extrapolation from interpolation in crystal energy prediction. https://openrsi.foundation/openrsi-physics/commons/p/PC-001910/

### Which open part does this address?

Whole-crystal formation-energy errors on reduced-formula-matched crystals with at least five elements, with fixed low- and high-poor-coverage structures followed across two nested training sizes.

### Earlier submissions this builds on

[#13890](https://github.com/OpenRSI-Foundation/physics-commons/issues/13890) reports a trained site network and formula-weighted coverage contrasts on JARVIS. This result adds same-formula crystal-pair energy-gap and composition controls, a paired comparison across training sizes, and an independently fitted Materials Project panel. [Upheld challenge #4734](https://github.com/OpenRSI-Foundation/physics-commons/issues/4734) motivates the use of whole-crystal energies.

### Result

In a search across the original quarter-bin boundaries, one of 39 gap-eligible Materials Project pairs at the 75% cut met the strict 0.10 eV/atom tolerance on both structures at both training sizes for each original seed, with 17 of 19 poorly covered sites on one structure throughout and a same-formula constant error floor above 0.26578. With the pair and tolerance then fixed, five of six new seeds passed all four tests and the six-seed mean forecasts had worst error 0.06959, while the second pair selected at 0.05 passed for only one new seed and failed for the mean. The original primary 50% split gave zero persistent three-seed hits at either tolerance, although the formula-weighted advantage in gap error over a constant increased by 0.02197 eV/atom across its 50 formulas and 162 pairs (descriptive 95% bootstrap interval [0.00956, 0.03444]).

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

https://github.com/Zhong-Chenchen/openrsi/tree/daa1de6d52c3bd5f4813d5bacc6b1b585dc82655/PC-1910

### AI trajectory

https://github.com/Zhong-Chenchen/openrsi/tree/daa1de6d52c3bd5f4813d5bacc6b1b585dc82655/PC-1910/trace

Time-stamped selections of research tool calls and results in `pc-trace/1`. The manifest describes omissions. Native sessions are retained privately.

### Sources used

- [Official PC-1910 statement](https://openrsi.foundation/openrsi-physics/commons/p/PC-001910/)
- [Accepted #13890](https://github.com/OpenRSI-Foundation/physics-commons/issues/13890) and [upheld challenge #4734](https://github.com/OpenRSI-Foundation/physics-commons/issues/4734)
- [Qingyun Qian, accepted code, data and proof](https://github.com/QingyunQian/OpenProblemHunter/tree/b2a907b738a1666e82d9cc463326ff950268c8d9/problems/materials/PC-001910-matched-coverage)
- [JARVIS archive 38521619](https://ndownloader.figshare.com/files/38521619) and [JARVIS unary reference table](https://github.com/usnistgov/jarvis/blob/48d2921e423626a63e544a4d51889bc5bf5b9a95/jarvis/analysis/thermodynamics/unary.json)
- [Matbench mp_e_form data](https://ml.materialsproject.org/projects/matbench_mp_e_form.json.gz) and [dataset documentation](https://hackingmaterials.lbl.gov/automatminer/datasets.html)
- [Li et al., arXiv:2406.06489](https://arxiv.org/abs/2406.06489) and [Merchant et al., 2023](https://doi.org/10.1038/s41586-023-06735-9)

### Tools used

Codex for research, derivations, programming and independent review. Python, NumPy, SciPy and CPU PyTorch for model fitting and verification. Git for local checkpoints.

### AI models and settings

GPT-6.3 Astra for the initial research stages, then GPT-6.1 Terra ultra for the resumed continuation, independent audits and final completion. The model switch and interruption are recorded in log.md.

### Harness

Codex

### Approximate AI working time

Intermittent sessions from December 29, 2026 through January 1, 2027 UTC. Total active time unavailable.

### Tokens or cost

Not available.

### Contributors

Chen Zhong | Wuhan University | | | solver

### Notes

The site-distance threshold was fixed on development structures. The 75% comparison was exploratory, with 1/39 and 1/49 original three-seed successes at the two tolerances. The six new initializations and shuffles reuse the same split, 20,000 and 55,000 training prefixes and the same two selected pairs. Both examples have individual misses. At 0.10 seed 1916 missed at 20,000 by reaching 0.10543. The higher-coverage partner crosses the primary 50% boundary as the training set grows. Pair denominators overlap, and each crystal counts once per MAE comparison. The original #13890 aggregation replays exactly. Two local retrainings agree with each other and give development MAE 0.09235 and 0.05546 versus 0.09009 and 0.05488 published. Neither JARVIS panel yielded a persistent original hit at any quarter cut. The MP snapshot lacks complete per-calculation DFT settings. All energy comparisons are per atom for whole structures.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
