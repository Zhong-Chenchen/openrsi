# [PC-91696] Solution: Two standard bases and two further rays force the complete eleven-dimensional MUB family

### Problem

PC-91696 — Are all complete sets of mutually unbiased measurement bases in dimension eleven equivalent? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091696/)

### Which open part does this address?

Uniqueness under a prescribed intersection with the standard family, including a quantitative local corollary.

### Earlier submissions this builds on

Qingyun Qian’s [#18671](https://github.com/OpenRSI-Foundation/physics-commons/issues/18671) independently states the same 99-ray theorem for three full bases. We give a different cubic proof of that intermediate result. Our main addition is the two-zero-coordinate lemma, which reduces the required third basis to just two of its rays. The question was proposed in [#17953](https://github.com/OpenRSI-Foundation/physics-commons/issues/17953). The earlier transversal theorem applies directly with nine given bases in dimension eleven. We use it only after reducing three given bases to a six-line alternative.

### Result

Two standard bases and two rays of a common third standard basis force the complete eleven-dimensional family to be standard in the same alignment. In coordinates where the third basis is computational, a vector unbiased to the first two and vanishing at two designated coordinates must be a coordinate ray. Exact modular rank certificates and a support argument prove this lemma, and phase estimates give a nearby version.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- Qingyun Qian, [#18671](https://github.com/OpenRSI-Foundation/physics-commons/issues/18671) and the [fixed three-basis manuscript](https://github.com/QingyunQian/OpenProblemHunter/blob/51f40c3709096b16310a3b723e1ad0c510b9c5d7/problems/quantum-information/PC-091696-three-chirp-rigidity/submission/solution.md).
- [Problem and original proposal](https://github.com/OpenRSI-Foundation/physics-commons/issues/17953).
- Yang et al., dimension seven and the next prime case, [arXiv:2612.23626](https://arxiv.org/abs/2612.23626).
- Nietert, Szilágyi and Weiner, Corollary 1, [arXiv:1907.02469](https://arxiv.org/abs/1907.02469).
- Prime Fourier isolation and related background, [Durt et al.](https://arxiv.org/abs/1004.3348) and [McNulty and Weigert](https://arxiv.org/abs/2410.23997).

### Tools used

Codex, C++17 modular elimination, Python standard library, Git, and archived public papers and problem records.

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

The hypotheses require a common alignment. A complete family with a smaller intersection is still an open case. The proof needs 60 particular codimension-one cubic blocks, not a total quotient dimension of 99. Both the successful calculations and the failed stronger tests are retained.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
