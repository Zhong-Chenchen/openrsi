# [PC-13444] Solution: Conditional orientation and joint two-statistic calibration for quadrupole–octopole alignment

### Problem

PC-13444 — Origin of the CMB quadrupole–octupole mutual alignment [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-013444/)

### Which open part does this address?

Part of the problem, namely how the full-sky alignment tail changes when the individual multipole shapes are fixed and when selecting between two specified statistics.

### Earlier submissions this builds on

Herold et al.'s maps and SQO results provide the baseline. The accepted PC-002770 README discusses fixed-geometry global rotations and alignment selection, PC-000125 discusses the alignment and Cold Spot, and PC-002769 addresses joint anomalies and physical models. Our conditional calculation rotates the two multipoles relative to one another. See the pinned links in Sources used. The related READMEs were read, not independently reproduced.

### Result

We reproduce the published SQO baseline on eight maps and three sky cuts, including 0.81195430 and a 0.071% empirical tail at 94 GHz. At 94 GHz, fixing the two observed multipole shapes and randomizing only their relative orientation gives an analytic 1.802165% union tail for a specified choice between two statistics. Under the distinct isotropic Gaussian full-sky null, pooled ranks give 171/100,001 (0.17100%) and a fixed external SQO reference gives 160/100,000 (0.160%).

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- Physics Commons PC-13444. https://openrsi.foundation/openrsi-physics/commons/p/PC-013444/
- Herold et al., CMB temperature anomalies, sections 2 and 3.3 and Tables 1–2. https://arxiv.org/abs/2509.03720
- Nofi et al., foreground-cleaned maps, section 3.2. https://arxiv.org/abs/2509.03718
- Public author maps, statistics and scripts, fixed commit `aaf8137427d54ce4c77e59734391aca491a4a8db`. https://github.com/LauraHerold/CMBanom
- Public kinematic template and cleaning notebook, fixed commit `631a16d926abdd738e6dc5f4eff6e6a72fb11963`. https://github.com/hnofi/ELC_Paper1

- PC-002770, pinned README. https://github.com/TianyuCodings/physics-commons-solutions/tree/2527f1f4ad687bc6d7b2a194a61e269d7117ca87/PC-002770
- PC-000125, pinned README. https://github.com/TianyuCodings/physics-commons-solutions/tree/8dde17012caa795e9907b72f9722a1b3fca47a7e/PC-000125
- PC-002769, pinned README. https://github.com/TianyuCodings/physics-commons-solutions/tree/2e5a92d4892207830768b3fefe7a76fcd53eb242/PC-002769

### Tools used

Python, NumPy, SciPy, healpy, astropy, Git and Codex. Analytic eigenvector and isotropic-axis derivation, direct sky-map reconstruction, seeded joint simulation, published simulation replay, rotation and directional-search checks, SHA-256 input verification.

### AI models and settings

GPT-6.3 Astra for the persistent research thread and coordination. GPT-6.1 Terra at high reasoning effort for delegated calculations, continuations and reviews.

### Harness

OpenAI Codex

### Approximate AI working time

About 2 hours 20 minutes elapsed across 16 concurrent projects, from source screening to the final overlap review, including a service interruption. Per-problem active time was not measured.

### Tokens or cost

Unavailable per problem.

### Contributors

Chen Zhong | Wuhan University | | | solver

### Notes

The result is a partial computational analysis, and the two-test calibration is not a correction for all the choices made in the literature. Masked pseudo-harmonic axes require mask-matched simulated calibration. The WMAP template perturbation is illustrative, with no probability assigned to its amplitude. A physical explanation and a full treatment of model, foreground and selection uncertainties remain open. The authors' full-sky SQO sample provides an empirical reference, and its uncertainty is separate from the conditional binomial interval.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
