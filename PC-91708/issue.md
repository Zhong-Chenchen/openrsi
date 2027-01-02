# [PC-91708] Solution: Strict corner and stick lower bounds and a stick threshold below 47/50

### Problem

PC-91708 — Do opposite outgoing arrows percolate at lower density than perpendicular arrows on the square lattice? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091708/)

### Which open part does this address?

Rigorous bounds on the two critical second-arrow probabilities. The intervals still overlap.

### Earlier submissions this builds on

[Feng-Yuan Kuang, #18613](https://github.com/OpenRSI-Foundation/physics-commons/issues/18613) gives the recursive contour compression, separator restrictions and finite cover for the 19/20 upper bound. We reproduce that test, keep a simple geometric prefix and certify every possible suffix. The lower bounds use a different directed-path argument.

### Result

We obtain $\varepsilon_c^{\rm corner}>5/8$ and $1/2<\varepsilon_c^{\rm stick}<47/50$. The lower bounds use weighted canonical geodesics with memory 18. The new upper bound uses seven exact blocks and a 49,152-state suffix certificate, giving $0.043444777216148\ldots<0.044$ for the required excursion inequality.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- Physics Commons [PC-91708](https://openrsi.foundation/openrsi-physics/commons/p/PC-091708/) and [proposal #17968](https://github.com/OpenRSI-Foundation/physics-commons/issues/17968).
- Coupier et al., [The Planar Lattice Two-Neighbor Graph Percolates](https://arxiv.org/abs/2412.20781), including the quoted connective-constant bound and simulation parametrization.
- Bäumler et al., [Local criteria for global connectivity comparisons](https://arxiv.org/abs/2510.03934).
- Chen, [A Peierls bound for planar soft-stick percolation](https://arxiv.org/abs/2609.10067), Lemma 2, Table 1 and the 0.99 estimate.
- Feng-Yuan Kuang, [#18613](https://github.com/OpenRSI-Foundation/physics-commons/issues/18613), [pinned compression and cover argument](https://github.com/fykuang02/open-problem/blob/a2b57f158bf72d628f982c724bd1670ef3d10e1c/problems/PC-91708/README.md).

### Tools used

Analytical arguments, Codex, Python 3, NumPy, SciPy for exploratory runs, C++17 with 128-bit integer products, Git, curl and pdftotext.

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

The thresholds use the second-arrow probability, with marginal arrow probability (1 + ε)/4. The geodesic checks include independent short-path enumerations. The seven-block bounds and all suffix inequalities were checked separately using unbounded integers. Expert review of the geometry and of the extension to arbitrary paths and nesting depths is requested.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
