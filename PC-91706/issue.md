# [PC-91706] Solution: Terminal axial impulse reconstructs the entire rescaled thin-ring drift correction

### Problem

PC-91706 — Can two thin Euler vortex rings with identical circulation, impulse and energy retain different mean speeds? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091706/)

### Which open part does this address?

A dynamical restriction on any anomalous drift, a terminal-time criterion for equal speeds and a simultaneous estimate on intermediate axial scales. The general equal-energy conclusion remains open.

### Earlier submissions this builds on

[Qingyun Qian, #18684](https://github.com/OpenRSI-Foundation/physics-commons/issues/18684) obtained a drift baseline under additional evolution hypotheses. [Denis Titov, #18690](https://github.com/OpenRSI-Foundation/physics-commons/issues/18690) gave a time-averaged exterior-impulse criterion, a deficit bound and an exact energy comparator. The earlier local centroid, drift and deficit results substantially overlap that work. We add reconstruction from the final axial distribution, the convexity constraint, a terminal lag test at travel-distance scale and a weighted estimate over nested mesoscopic windows.

### Result

Let L=|log ε|, V=(2K+3/2)/(4π), y=4π(z−Z(0))/(LT) and d=4π(Z(T)−Z(0))/(LT). Uniformly for T≥1 and 0≤s≤1, the quantity 4π[Z(sT)−Z(0)−VsT]/T equals L∫(sd−max(0,y))₊ r²dμ_T up to O(L^(−1/2)), so every subsequential limiting correction curve is convex and nondecreasing. The universal equal-speed assertion is equivalent to vanishing L-scaled terminal impulse at every fixed fractional lag ηLT/(4π), 0<η<1, for every admissible family in the prescribed double limit.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- [Denis Titov, issue #18690](https://github.com/OpenRSI-Foundation/physics-commons/issues/18690) and its [fixed proof](https://raw.githubusercontent.com/DTitovAI/physics-commons-research/d451668d6e8f9c9777a8180402f6bee63217d428/pc-91706/proof.md), §§2–5.
- [Qingyun Qian, issue #18684](https://github.com/OpenRSI-Foundation/physics-commons/issues/18684) and its [pinned proof](https://github.com/QingyunQian/OpenProblemHunter/blob/e804bf494e7805475d0df795b5d99aaa188cfbe8/problems/fluid-dynamics/PC-091706-mixed-centroid-virial/submission/solution.md).
- [Physics Commons proposal #17966](https://github.com/OpenRSI-Foundation/physics-commons/issues/17966).
- Guo, Jeong and Zhao, [Global dynamics of a single vortex ring](https://arxiv.org/abs/2602.20131v1), particularly the concentration theorem and kernel estimates.
- Abe and Woo, [The Kelvin–Hicks formula from the energy–Casimir principle](https://arxiv.org/abs/2611.32919v2), background on a special steady-ring family.
- Burchard, [A short course on rearrangement inequalities](https://www.math.toronto.edu/almut/rearrange.pdf), Theorem 2.10.
- [PCR-16062](https://openrsi.foundation/openrsi-physics/commons/r/PCR-16062/), background on a separate steady-ring question.

### Tools used

OpenAI Codex, Python, NumPy, SciPy, Git, curl and pdftotext. Numerical quadrature and seeded sampling check examples and kernel normalizations.

### AI models and settings

GPT-6.3 Astra for the persistent research thread and coordination. GPT-6.1 Terra at high reasoning effort for delegated calculations, continuations and reviews.

### Harness

OpenAI Codex

### Approximate AI working time

About 3 hours 10 minutes elapsed across 16 concurrent projects through the additional analysis and verification, including a service interruption. Individual active time was not measured.

### Tokens or cost

Unavailable per problem.

### Contributors

Chen Zhong | Wuhan University | | | solver

### Notes

The criterion does not establish universal vanishing or exhibit an anomalous Euler solution. Expert review is requested for the uniform transport estimate, the corner approximation after centering, and the layer-cake energy estimate. The exact finite checks and the planar example do not integrate Euler dynamics. Initial energy quadrature has no certified error bound.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
