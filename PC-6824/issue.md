# [PC-6824] Solution: Two unsupported input columns can reverse the leave-H-out ALIGNN learning curve

### Problem

PC-6824 · Origin and mitigation of inverse neural scaling in representationally out-of-distribution crystal energy prediction. [Official problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-006824/)

### Which open part does this address?

Can a change of representation that preserves the H-free predictor cause both H bias and H MAE to rise with sample size? Can prediction-only corrections transfer to other chemical systems? Which simple offsets are compatible with the original large-scale figures?

### Earlier submissions this builds on

None found for PC-6824 in the January 1, 2027 accepted results, research graph or all-state issue search. This adds a source-preserving representation intervention, a disjoint-system transfer check and conditional limits on corrections to the published experiment. [Related PC-1910 discussion](https://github.com/OpenRSI-Foundation/physics-commons/issues/4734) · [PC-1910 matched coverage](https://github.com/OpenRSI-Foundation/physics-commons/issues/13890) · [PC-6825](https://github.com/OpenRSI-Foundation/physics-commons/issues/13898)

### Result

In reconstructed ALIGNN, setting the H response to the mean over 85 source elements by editing two source-inactive columns reversed the 803-to-8,036 learning curve on 13,607 H-containing OQMD crystals outside a probe, with MAE falling by 0.02293 eV/atom originally and rising by 0.07121 after the edit as signed bias rose by 0.29844. Offsets learned from predictions on 256 unlabelled probes reduced the edited 8,036 MAE from 0.49930 to 0.41626 and the original MAE from 0.31534 to 0.28959, with the original also improving from 0.29943 to 0.27105 on 11,879 crystals sharing no element set with the probes. For the published 8,036-to-803,669 reversal, conditional on the histogram and population assumptions, oracle choice among three common offsets still leaves MAE at least 0.305099 and every uniform per-H shift leaves more than 0.2966, both above 0.292922.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

https://github.com/Zhong-Chenchen/openrsi/tree/daa1de6d52c3bd5f4813d5bacc6b1b585dc82655/PC-6824

### AI trajectory

https://github.com/Zhong-Chenchen/openrsi/tree/daa1de6d52c3bd5f4813d5bacc6b1b585dc82655/PC-6824/trace

Time-stamped selections of research tool calls and results in `pc-trace/1`. The manifest describes omissions. Native sessions are retained privately.

### Sources used

- Li et al., published source-size experiment, figures and code. [arXiv:2406.06489](https://arxiv.org/abs/2406.06489) · [Figure archive](https://arxiv.org/src/2406.06489) · [probing-ood](https://github.com/mathsphy/probing-ood/tree/06a6c9421d0433a99dd1dd0434c1c5a44a7f31e8)
- Li et al., dataset preparation and older architecture settings. [arXiv:2304.13076](https://arxiv.org/pdf/2304.13076) · [Earlier config](https://github.com/mathsphy/paper-data-redundancy/blob/b3954a58bd5b596df9573535c6446b14de7462f3/codes/config.json) · [LayerNorm fork](https://github.com/mathsphy/alignn/tree/685550fc37352a6e2452501932d38dc3ff472e1b)
- Zhao and Li, element features and priors at fixed source size. [arXiv:2609.00915v3](https://arxiv.org/pdf/2609.00915v3)
- Xiao and Tadano, representation alignment and the accessible OQMD21 adaptation. [arXiv:2611.23837v1](https://arxiv.org/pdf/2611.23837v1) · [Data card](https://hf-mirror.com/datasets/nims-spin-theory/Axy_extrapolation/resolve/4e054a0f54e27094f0352494e2ef6fd301c1f7e9/README.md) · [CSV](https://hf-mirror.com/datasets/nims-spin-theory/Axy_extrapolation/resolve/4e054a0f54e27094f0352494e2ef6fd301c1f7e9/databases/OQMD.csv)
- Pinned feature table and reference graph library. [JARVIS tools 2024.4.20](https://pypi.org/pypi/jarvis-tools/2024.4.20/json) · [DGL 1.1.2](https://pypi.org/pypi/dgl/1.1.2/json)

### Tools used

OpenAI Codex with separate literature, graphical and graph implementation checks. Python, NumPy, SymPy, SciPy with HiGHS, scikit-learn, PyTorch, DGL, C++, Poppler and Pillow. The source ledger records the pages consulted and access failures.

### AI models and settings

GPT-6.3 Astra persistent for initial research and GPT-6.1 Terra ultra for the resumed research session, with separate Codex coordination and independent checks.

### Harness

Codex

### Approximate AI working time

Intermittent sessions from December 29, 2026 through January 1, 2027 UTC. Total active time unavailable.

### Tokens or cost

Unavailable

### Contributors

Chen Zhong | Wuhan University | | | solver

### Notes

The first forecast tables and contrasts were locked before extracting H energies. Follow-ups used the earlier fitted networks and were retrospective. We fixed 85 source-element replacements and their mean before running the interventions. Across the 803-to-8,036 step, 39/86 increased H bias and MAE as H-free MAE fell. Relative mean drift changed sign across the three sizes for 41/86. Two implementations agree on all 258 joint classifications, with 66,048 invariant H-free controls. We chose the source mean for the complete H panel after seeing the direct probe scores, before generating the remaining predictions. On the other 13,607 crystals the edited-minus-original difference in MAE changes was +0.09414 [0.08815, 0.09979], conditional on the fits. Offsets reference the same-size original mean for the edited model and the 80-source original mean for the untreated model. At fixed calibration, at least 626 whole element sets must be deleted to erase the latter improvement on the disjoint panel. The reconstruction reaches 8,036 rows. The historical bounds assume the stated histogram interpretation, with the per-H result also using the absolute moment and H fraction distribution. A synthetic compatible example succeeds at four levels. The historical weights remain unavailable and the mechanism in that specific run remains open.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
