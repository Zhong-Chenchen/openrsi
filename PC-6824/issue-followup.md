# [PC-6824] Solution: Subtracting unlabelled prediction drift reverses adverse leave-H-out ALIGNN scaling in two seeded runs

### Problem

PC-6824 · Origin and mitigation of inverse neural scaling in representationally out-of-distribution crystal energy prediction. [Official problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-006824/)

### Which open part does this address?

Why can source-only training hurt unseen H while improving H-free error? Can unlabelled predictions remove this effect and transfer to different chemical systems? We control the number of updates, measure representation and readout interventions, and test finite-sample calibration sensitivity.

### Earlier submissions this builds on

Our [#17783](https://github.com/OpenRSI-Foundation/physics-commons/issues/17783) induced a reversal by editing unsupported input columns at 803 and 8,036 training rows. The present unedited source-only networks exhibit a reversal directly over 8,036 to 80,366. We add matched-update training, layer interventions, disjoint calibration and an exact worst-case deletion frontier.

### Result

On all 13,863 H-containing OQMD crystals, raising the H-free training size from 8,036 to 80,366 increases MAE from 0.288207 to 0.318061 and from 0.319327 to 0.379933 eV/atom in two seeded ALIGNN reconstructions, while ID MAE falls from 0.100120 to 0.046733 and from 0.102165 to 0.045220. Mean prediction drift on 256 unlabelled H crystals corrects the larger fits to 0.266519 and 0.293257, preserving their H-free predictions, and both beat the small model on 11,879 crystals from other chemical systems under every joint deletion of up to 16 probes and 39 validation systems. At 80,366 the signed drift assigned by the two-order intervention to the H input embedding is +0.001885 and −0.013956 versus +0.122560 and +0.176056 for the remaining network, and the training paths differ in the sign of the matched-budget and duration effects.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Study](verification/radial/README.md) · [Reproduction](verification/radial/DATA.md) · [Offline replay](verification/advance-replay/standalone.log)

### AI trajectory

[Timestamped tool events and manifest](trace/)

The pc-trace/1 export includes research steps, failed attempts and checks. Its manifest describes the omissions. Native sessions are retained privately.

### Sources used

- Li et al., published source-size experiment, figures and code. [arXiv:2406.06489](https://arxiv.org/abs/2406.06489) · [Figure archive](https://arxiv.org/src/2406.06489) · [probing-ood](https://github.com/mathsphy/probing-ood/tree/06a6c9421d0433a99dd1dd0434c1c5a44a7f31e8)
- Li et al., dataset preparation and older architecture settings. [arXiv:2304.13076](https://arxiv.org/pdf/2304.13076) · [Earlier config](https://github.com/mathsphy/paper-data-redundancy/blob/b3954a58bd5b596df9573535c6446b14de7462f3/codes/config.json) · [LayerNorm fork](https://github.com/mathsphy/alignn/tree/685550fc37352a6e2452501932d38dc3ff472e1b)
- Zhao and Li, element features and priors at fixed source size. [arXiv:2609.00915v3](https://arxiv.org/pdf/2609.00915v3)
- Xiao and Tadano, representation alignment and the accessible OQMD21 adaptation. [arXiv:2611.23837v1](https://arxiv.org/pdf/2611.23837v1) · [Data card](https://hf-mirror.com/datasets/nims-spin-theory/Axy_extrapolation/resolve/4e054a0f54e27094f0352494e2ef6fd301c1f7e9/README.md) · [CSV](https://hf-mirror.com/datasets/nims-spin-theory/Axy_extrapolation/resolve/4e054a0f54e27094f0352494e2ef6fd301c1f7e9/databases/OQMD.csv)
- Pinned feature table and reference graph library. [JARVIS tools 2024.4.20](https://pypi.org/pypi/jarvis-tools/2024.4.20/json) · [DGL 1.1.2](https://pypi.org/pypi/dgl/1.1.2/json)
- [Earlier solution #17783](https://github.com/OpenRSI-Foundation/physics-commons/issues/17783)

### Tools used

Codex, Python, PyTorch, CUDA, NumPy, SciPy, C++17, Matplotlib and Git. Independent replay uses ordinary forward hooks, direct resampling, extended-precision moments and rational witness checks.

### AI models and settings

GPT-6.3 Astra for coordination and earlier research. GPT-6.1 Terra ultra in the original research session and for independent checks. The working history records interruptions and the model change.

### Harness

Codex

### Approximate AI working time

Intermittent work from December 29, 2026 to January 1, 2027 UTC. Active time across overlapping sessions is unavailable.

### Tokens or cost

Unavailable.

### Contributors

Chen Zhong | Wuhan University | | | solver

### Notes

A common H-free draw, two seeded microbatch settings, 12 fitted networks. The fixed 25-epoch trend is nonmonotone at 24,110. On the 8,036-by-24,110 crossed design, expanding the pool contributes +0.084260 and +0.013197 MAE while extending duration contributes −0.027113 and −0.025271. Duration includes the OneCycle schedule. At 80,366 a direct embedding transplant fails for one seed. Clipping short H bonds increases the measured bias drift in both. At 256 unlabelled draws per fold all 1,999 pooled five-fold repetitions beat both raw comparators for each fit, with one simultaneous-fold miss against the small model at 80,366 for seed 123. The calibration sensitivity and deletion analyses are retrospective and conditional on these observations. Earlier H scores were known. No H energy enters training, fit selection, stopping or the correction. The original 803,669 size, fivefold deterioration and historical weights remain outside this reconstruction. See verification/radial/README.md, DATA.md and log.md.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
