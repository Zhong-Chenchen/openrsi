# [PC-91726] Solution: A smooth counterexample to cutoff from the minimizer at square-root logarithmic conditioning

### Problem

PC-91726 — Must discretized overdamped Langevin dynamics equilibrate abruptly from every deterministic start under sublogarithmic conditioning? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091726/)

### Which open part does this address?

Whole problem

### Earlier submissions this builds on

The construction was developed independently of the subsequent partial submissions. [#17991](https://github.com/OpenRSI-Foundation/physics-commons/issues/17991) proposes the problem. Feng-Yuan Kuang's [#18612](https://github.com/OpenRSI-Foundation/physics-commons/issues/18612) claims cutoff with sufficiently many independent scalar factors and an independent remainder. Denis Titov's [#18622](https://github.com/OpenRSI-Foundation/physics-commons/issues/18622) claims cutoff for structured interacting classes and improves a scalar separation bound. Both partial results are now listed as accepted. The present result addresses the general assertion by constructing a coupled fast block and one independent slow coordinate. The comparison is recorded in [submission/refresh-audit.md](submission/refresh-audit.md).

### Result

I construct smooth strongly convex potentials in dimension $D$ with $h=7/32$, $h\beta_D=9/20$ and $\beta_D/\alpha_D=O(\sqrt{\log D})$ for which the chain started exactly at the minimum satisfies $\liminf_{D\to\infty}t_D(1/1000)/t_D(999/1000)\ge2$ in total variation to its discrete invariant law. This disproves Conjecture 5.1 of Papagiannouli, Romito and Settecasi. The construction transfers quantile deviations through successively higher Hermite modes in a fast block and adds one independent slow coordinate, giving an explicit mixing-time limit at every fixed accuracy.

### Claim

full solution

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- [Physics Commons PC-91726](https://openrsi.foundation/openrsi-physics/commons/p/PC-091726/) and [proposal #17991](https://github.com/OpenRSI-Foundation/physics-commons/issues/17991).
- Subsequent partial submissions by [Feng-Yuan Kuang, #18612](https://github.com/OpenRSI-Foundation/physics-commons/issues/18612) and [Denis Titov, #18622](https://github.com/OpenRSI-Foundation/physics-commons/issues/18622), compared after the construction was developed.
- Papagiannouli, Romito and Settecasi, *When Do Unadjusted Langevin Algorithms Mix Abruptly?* Theorems 3.3 and 4.1, Conjecture 5.1, Appendices B and D. [arXiv:2612.45645v1](https://arxiv.org/pdf/2612.45645v1)
- Background on transport, windows and ULA bias. [Pedrotti and Salez, arXiv:2509.08560](https://arxiv.org/pdf/2509.08560) · [Pedrotti and Whalley, arXiv:2608.02430](https://arxiv.org/pdf/2608.02430)
- Additional scope screening. [arXiv:2601.13259v3](https://arxiv.org/pdf/2601.13259v3) · [arXiv:2610.26019](https://arxiv.org/pdf/2610.26019) · [arXiv:2412.15969v5](https://arxiv.org/pdf/2412.15969v5)

### Tools used

AI-led derivation, adversarial review and editing using Codex. Python 3.10.12 standard library for exact rational checks, deterministic diagnostics and seeded stress tests, Git, ripgrep, curl, pdftotext, public metadata from Physics Commons, GitHub, arXiv and OpenAlex.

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

The argument is analytic. Sections 5 and 6 construct a single smooth potential by interpolating gradients on permutation orbits and compare the actual iterates and the invariant law to auxiliary product laws. The profile supplement gives the matching lower test, fixed-level time limits and a check of nonreversibility. The example has growing condition numbers and permits dimension-dependent higher derivatives. Uniformly bounded conditioning remains a separate question. The internal Terra review covers the proof, baseline and profile. A separate blind AI audit covers the proof and baseline. Expert mathematical review is requested.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
