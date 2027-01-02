# [PC-91684] Solution: Minimal-model exponent fields and six-channel product CFTs

### Problem

PC-91684 — Do squared crossing amplitudes in multiplicity-free rational CFT lie in the field predicted by local exponents? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091684/)

### Which open part does this address?

Extension of the accepted answer. An infinite three-channel family inside single diagonal unitary Virasoro minimal models, plus a conditional all-label reduction and the earlier six-channel product family. Pinned issue #18480 claims a counterexample for general rational CFTs and explicitly leaves minimal models open.

### Earlier submissions this builds on

The January 1 refresh located [#18480](https://github.com/OpenRSI-Foundation/physics-commons/issues/18480), an accepted orbifold counterexample that leaves the minimal-model case open. The problem proposal is https://github.com/OpenRSI-Foundation/physics-commons/issues/15313. The proof uses the published Ising and three-channel minimal-model crossing matrices in arXiv:2609.19904v2.

### Result

For every $k\ge6$ the $(1,3)$ primary of the diagonal unitary minimal model $M(k-1,k)$ satisfies the exponent-field inclusion in all three channels. Its product with Ising $\sigma$ gives a six-channel family with squared amplitudes in $\mathbb{Q}(\zeta_k)$ and $k\mid 2N$ for the exponent denominator $N$. The all-label reduction is conditional on the physical crossing and nonvanishing assumptions in the minimal-model note.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- PC-91684 and proposal #15313 at the links above.
- Govindarajan, Jain, Sadanandan and Tripathy, §§3.4 and 5.1, https://arxiv.org/abs/2609.19904v2.
- Cheng, Gannon and Lockhart, §8.1, https://arxiv.org/abs/2002.11125.
- Locally pinned issue #18480 for its stated general-CFT counterexample and explicit minimal-model scope.

[Physics Commons submission #18480](https://github.com/OpenRSI-Foundation/physics-commons/issues/18480).

### Tools used

Codex, Python 3 with SymPy, exact rational and cyclotomic arithmetic, Git, ripgrep, and previously downloaded source texts.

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

The finite computation checks examples and row sums and does not replace the analytic proof or expert review. The published three-channel formula is assumed. The general all-label conclusion is conditional on the explicitly stated physical-normalization and nonzero-coupling assumptions. The independent q-6j and exponent-field arguments are unconditional algebraic statements. The source search was a local snapshot and does not establish novelty.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
