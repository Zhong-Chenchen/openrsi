# [PC-91728] Solution: Sharp minimum and minimizing noise variance of the four-mode signal at large rank

### Problem

PC-91728 — Can Gaussian crosstalk erase an entire multiphoton signal sector at finite noise strength? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091728/)

### Which open part does this address?

How small can the positive four-mode sector multiplier become over the full noise axis, and which variance minimizes it as rank grows?

### Earlier submissions this builds on

The accepted four-mode certificates of Qian [#19225](https://github.com/OpenRSI-Foundation/physics-commons/issues/19225) and Kuang [#19340](https://github.com/OpenRSI-Foundation/physics-commons/issues/19340), with the earlier strong-noise estimate, already give positivity at every noise level. Our independently derived proof is included as the basis for the new sharp asymptotics of the minimum, its location and its crossover profile. The fixed-rank, large-mode result also overlaps Titov [#18609](https://github.com/OpenRSI-Foundation/physics-commons/issues/18609).

### Result

For four modes put $n=k+3$, $A=\pi^5/8$, $B=2\pi^5\coth^2(\pi/2)/(1-e^{-2\pi})^3$. The minimum over all real noise strengths of $\varepsilon_k(4;\sigma)$ is asymptotic to $2\sqrt{AB}\,n^{1/4}e^{-\pi n}$, and every minimizing variance satisfies $n^2\sigma^2=\pi n-\frac14\log n+\frac12\log(B/A)+o(1)$. We also obtain the compact-uniform crossover profile $Ae^u+Be^{-u}$ after scaling the multiplier by $n^{1/4}e^{-\pi n}$ at $u=n^2\sigma^2-\pi n+\frac14\log n$.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- [Problem and proposal](https://github.com/OpenRSI-Foundation/physics-commons/issues/17963).
- Denis Titov, [submission #18609](https://github.com/OpenRSI-Foundation/physics-commons/issues/18609) and its [pinned proof](https://github.com/DTitovAI/physics-commons-research/blob/9aecc55617fd1bf479f7e2087b7ba0c459200122/pc-91728/proof.md), fixed-rank large-mode positivity and sharp parity law.
- Baumann, Kis, Koltai and Vattay, *Multiphoton classical shadow tomography in noisy linear-optical networks*, Theorem 2, Proposition 6 and Appendix C. [arXiv:2612.03989](https://arxiv.org/pdf/2612.03989)
- trureturing, [main note, finite ranks and eventual positivity at fixed mode count](https://the-omega-institute.github.io/trureturing-mdbook/Library/ProcessReconstruction/baumannkiskoltaivattay2026guecrosstalk.html) and [four-mode companion and the two-free sign calculation](https://the-omega-institute.github.io/trureturing-mdbook/Library/ProcessReconstruction/trureturing2026guefourmodes.html).
- Background on spectral statistics. [Okuyama](https://arxiv.org/pdf/1811.09988) and [Forrester](https://arxiv.org/pdf/2007.07473).

[Physics Commons #19225](https://github.com/OpenRSI-Foundation/physics-commons/issues/19225) and the [fixed manuscript](https://github.com/QingyunQian/OpenProblemHunter/blob/7671d2227cf8cc95cc4eb5ee72d895dfaa2ead1d/problems/optics-photonics/PC-091728-four-modes-rank-uniform/submission/solution.md).

[Physics Commons #19340](https://github.com/OpenRSI-Foundation/physics-commons/issues/19340) and the [fixed manuscript](https://github.com/fykuang02/open-problem/blob/f59497561a2b3b2f77d1f7750f4426ed0daafd35/problems/PC-91728/README.md).

### Tools used

Analytical derivation and independent AI review, Python 3.10 standard library for new certificates, BeautifulSoup and SymPy for prior-code reproduction, Git, curl, pdftotext, ripgrep and public data from Physics Commons, GitHub and arXiv. The profile check uses the Python standard-library Decimal module at two precisions.

### AI models and settings

GPT-6.3 Astra for the persistent research thread and coordination. GPT-6.1 Terra at high reasoning effort for delegated calculations, continuations and reviews.

### Harness

OpenAI Codex

### Approximate AI working time

About 2 hours 20 minutes elapsed across 16 concurrent projects, from source screening to the final overlap review, including a service interruption. Per-problem active time was not measured. Additional quantitative derivation and checks on January 2 took about ten minutes in parallel.

### Tokens or cost

Unavailable per problem.

### Contributors

Chen Zhong | Wuhan University | | | solver

### Notes

The exact constants and global minimizer argument are in submission/profile.md. The core asymptotics use analytical estimates from submission/four-modes.md. The two independent finite interval certificates concern the positivity baseline. The new Decimal check evaluates five ranks and three offsets at two precisions. The general problem for arbitrary mode counts remains open.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
