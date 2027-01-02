# [PC-91695] Solution: A larger all-protocol error cap and comparison of translated Reed–Muller branches

### Problem

PC-91695 — Is Reed–Muller distillation optimal among all stabilizer protocols for fifteen T states of unequal quality? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091695/)

### Which open part does this address?

The finite-cap comparison for mixtures of input-permuted, input-Z-translated and output-Z-flipped copies of the standard Reed–Muller map, and a uniform small-cap bound for all finite adaptive stabilizer protocols.

### Earlier submissions this builds on

Qingyun Qian’s #18640 gives a single-batch criterion and probability cap `δ<=2^-64`. Denis Titov’s #18655 independently gives the criterion, reports a one-percent certificate for a class characterized by short marked Paulis and fixed-mark support dimension, and proves an odds bound `δ/(1-δ)<=2^-55`, equivalent to `δ<=1/(2^55+1)`. The present small-cap argument uses Titov’s bound `j<=7` on the first accepting weight, together with the cubic classification and 14-input exclusion stated in the problem. https://github.com/OpenRSI-Foundation/physics-commons/issues/18640 https://github.com/OpenRSI-Foundation/physics-commons/issues/18655

### Result

Under the cubic classification and 14-input exclusion specified by the problem, Reed–Muller is minimax among all finite adaptive stabilizer protocols for every finite spread when $\delta\le(1+48\cdot 2^{48}\cos^{32}(\pi/8))^{-1}$, including $\delta\le2^{-50}$. This combines the earliest accepted weight bound of #18655 with a stabilizer overlap estimate. For arbitrary mixtures of input-permuted, input-Z-translated and output-Z-flipped Reed–Muller branches, the comparison holds up to $\delta=1/7$.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- Qian’s #18640 and Titov’s #18655, https://github.com/OpenRSI-Foundation/physics-commons/issues/18640 and https://github.com/OpenRSI-Foundation/physics-commons/issues/18655.
- The problem page and proposal, https://openrsi.foundation/openrsi-physics/commons/p/PC-091695/ and https://github.com/OpenRSI-Foundation/physics-commons/issues/16489.
- S. Yang, *Distilling Magic States from Heterogeneous Inputs*, Appendix S2 and Eqs. (S73)–(S75), https://arxiv.org/abs/2612.45627.
- J. Gao, X. Yuan and Y. Yao, *Tight Bounds for Magic T-State Preparation*, Theorem 3 and Supplement XIV, https://arxiv.org/abs/2612.10263.

### Tools used

Codex, Git, Python 3, exact rational arithmetic and SymPy 1.13.2. The scripts enumerate all 32768 fault patterns, verify polynomial identities, and check the new small-cap arithmetic.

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

The central polynomial identities cover `p<1/2`, while the minimax result uses Yang's worst-batch theorem for `δ<=1/7`. The translated-branch class is smaller than the full set of adaptive stabilizer protocols. The all-protocol small-cap result uses the cubic classification and 14-input exclusion stated in the problem. The #18655 enumeration is reported by its author and was not rerun in this work. The general spectral criterion is sufficient only. No uniform success floor is imposed. We rechecked the accepted results and GitHub submissions on January 2, 2027.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
