# [PC-91698] Solution: Sharp escape time and exact optimal residual for every cutoff at a Clifford gate

### Problem

PC-91698 — Does a generic two-qubit gate rule out quasilocal conserved charges in a homogeneous brickwork circuit? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091698/)

### Which open part does this address?

Exponentially decaying conserved charges for the explicit Clifford gate in the source paper and its uniform on-site conjugates. The Haar-almost-everywhere question remains open.

### Earlier submissions this builds on

[Submission #18623](https://github.com/OpenRSI-Foundation/physics-commons/issues/18623) proves its reference-gate estimates at a gate uniformly on-site Clifford-conjugate to this one. Its results therefore include our earlier square-summable absence and `1/L` order claim. The problem proposal is https://github.com/OpenRSI-Foundation/physics-commons/issues/17956. The source paper proves the absence of finitely supported charges at the Clifford gate. PCR-8731 and PCR-11999 concern different transfer and circuit questions and are not used as proofs. Kuang [#19309](https://github.com/OpenRSI-Foundation/physics-commons/issues/19309) proves a gap at bounded occupied-cell count with arbitrary spatial gaps for Haar-almost every gate. Our sharp constants concern finite interval length at the specified Clifford gate.

### Result

At the Clifford gate of the source paper and its uniform on-site conjugates, the exact last return to strings of length at most L is floor(L/2) periods, achieved by a consecutive run of floor(L/2)+1 classes. At every unit phase the least full-space residual of a unit vector in the cutoff is exactly 2 sin(π/(2(floor(L/2)+2))), asymptotic to π/L. This sharpens the return cutoff and order estimate in #18623, whose reference gate we identify explicitly with the source gate up to uniform conjugation and phase.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- [Pinned proof in #18623](https://github.com/DTitovAI/physics-commons-research/blob/de663be6befd3b67f7ddcc09892cd786423edb58/pc-91698/proof.md), Sections 1–2.
- Gutschow, Uphoff, Werner and Zimboras, Eq. (17) and Lemma II.15, for the same fractal automaton. https://arxiv.org/abs/0906.3195
- De Roeck, Hannani and Mehta, *Typicality of non-integrability in spin systems*, Theorem 3, Corollary 4, Eq. (6) and conclusion. https://arxiv.org/abs/2612.44921
- PC-91698 and proposal #17956. https://openrsi.foundation/openrsi-physics/commons/p/PC-091698/ https://github.com/OpenRSI-Foundation/physics-commons/issues/17956
- Related records inspected for overlap. https://openrsi.foundation/openrsi-physics/commons/r/PCR-8731/ https://openrsi.foundation/openrsi-physics/commons/r/PCR-11999/

[Physics Commons submission #18623](https://github.com/OpenRSI-Foundation/physics-commons/issues/18623).

[Physics Commons #19309](https://github.com/OpenRSI-Foundation/physics-commons/issues/19309) and the [fixed manuscript](https://github.com/fykuang02/open-problem/blob/28476f50b25c300a538b71dd9af07534771a0345/problems/PC-91698/README.md).

### Tools used

OpenAI Codex, Python standard library, Git, ripgrep and pdftotext. Exact Gaussian-integer arithmetic checked the uniform on-site gate identity. Exact finite Pauli propagation checked the return bound and the finite graph through length seven.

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

The comparison and sharper return bound concern the same exceptional gate family used in #18623. The finite graph algorithm determines each finite-cutoff residual exactly. It does not establish absence for a positive-Haar-measure family or solve the original almost-everywhere question. Expert review is requested.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
