# [PC-91693] Solution: A logarithmic correction to the endpoint-correlation upper bound and failure of monotonicity

### Problem

PC-91693 — Can a meandric crossing lose memory while the walk encoding the random surface retains it? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091693/)

### Which open part does this address?

A finite-size upper bound and unconditional monotonicity for the endpoint correlation. The positive lower bound is addressed separately in #19087.

### Earlier submissions this builds on

The problem statement and duality, Wei's crossing symmetry, and the numerical baseline reported in proposal #15997. Feng-Yuan Kuang, submission [#18614](https://github.com/OpenRSI-Foundation/physics-commons/issues/18614), provides a partial-matching cut representation and a logarithmic lower bound for a_n. Its common-position moments and forced cut rectangles are used in the new upper-bound argument. [#19087](https://github.com/OpenRSI-Foundation/physics-commons/issues/19087) proposes a uniform positive lower bound and conditional monotonicity given the matching. We give an upper-bound correction and counterexamples to unconditional single-increment monotonicity, which changes the matching.

### Result

For $B_m=\sqrt m\binom{2m}{m}4^{-m}$ we obtain $\liminf_n(\log n)(B_{2n-1}-a_n)\ge\pi\mu^2/49>0$, with explicit integral $\mu$ and coefficient about $6.97\times10^{-11}$. The new asymmetric cut restriction improves our earlier ballot correction of order $n^{-1/2}$. For every $n\ge4$ we also exhibit a crossing destroyed by increasing one increment of V.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- Feng-Yuan Kuang, [submission #18614](https://github.com/OpenRSI-Foundation/physics-commons/issues/18614), local pinned snapshot read on January 1, 2027.
- Physics Commons, [PC-91693](https://openrsi.foundation/openrsi-physics/commons/p/PC-091693/) and [proposal #15997](https://github.com/OpenRSI-Foundation/physics-commons/issues/15997).
- David Wei, *Uniform meandric systems as percolation on planar maps: conjectures and a numerical study*, section 2.3, [arXiv:2610.03730v2](https://arxiv.org/abs/2610.03730v2).
- Jacopo Borga, Ewain Gwynne and Minjae Park, *On the geometry of uniform meandric systems*, [arXiv:2212.00534v2](https://arxiv.org/abs/2212.00534).

[Physics Commons #19087](https://github.com/OpenRSI-Foundation/physics-commons/issues/19087) and the [fixed manuscript](https://github.com/sultan11th/physics-commons-research/blob/6c10e26973f03329d6a7078bb1b97c8ded9c2f01/pc-91693/proof.md).

### Tools used

Codex assisted with derivation, independent implementation of computational checks, and writing. Python 3 standard library, Git and local copies of source materials were used.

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

The new correction is of order 1/log n and the resulting upper bound tends to 1/√π. The earlier ballot correction is of order m^−1/2. The new constant is unoptimized. It does not establish positivity of a_n or its liminf. Two implementations agree for all pairs through n=5, but they share the same interpretation of the statement and have not been independently reviewed by a human expert. The previously reported simulation through n=4096 is substantially larger than our exact enumeration. No exhaustive literature novelty claim is made.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
