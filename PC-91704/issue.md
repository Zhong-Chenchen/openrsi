# [PC-91704] Solution: The limiting triple is balanced almost surely, with exact exterior occupation

### Problem

PC-91704 — Can a recurrent vertex-reinforced walk spend asymptotically all of its time on three fixed sites? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091704/)

### Which open part does this address?

Whole problem, with a stronger classification of the limiting law and the asymptotic number of visits outside each fixed layer.

### Earlier submissions this builds on

[Feng-Yuan Kuang, #18611](https://github.com/OpenRSI-Foundation/physics-commons/issues/18611) gave a five-site implication and a necessary leakage bound. [Denis Titov, #18689](https://github.com/OpenRSI-Foundation/physics-commons/issues/18689) already proposed a proof of the three-site assertion allowing a balanced triple or a pair. We build on its barrier, synchronized clocks, stationary blocks and ordered jump expansion, with a cumulative-mass choice of moving cuts. Our main advances are exclusion of the edge alternative by a weak-neighbour balance law and two-path amplification, precise adjacent populations and the fixed-distance hierarchy. The January 2 check lists #18611 as accepted and #18689 as pending.

### Result

Almost surely a unique random centre c has limiting occupation (1/4, 1/2, 1/4) at c−1, c, c+1, and no pair can carry the limiting mass. For W(m)=∑_{1≤j<m}1/w(j) interpolated linearly and R(n)=W⁻¹(W(n/2)/2), each adjacent outer site receives asymptotically R(n) visits and the total outside the triple is asymptotic to 2R(n), equal asymptotically to n/[2(log n)^(log 2)] for the eventually exact canonical weight. For every fixed integer d≥2, log(n/L_n(c±d)) is asymptotic to (log 2)(log log n)^(d−1).

### Claim

full solution

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- [Problem proposal #17962](https://github.com/OpenRSI-Foundation/physics-commons/issues/17962).
- Basdevant, Schapira and Singh, [Localization of a vertex reinforced random walk on Z with sub-linear weight](https://doi.org/10.1007/s00440-013-0502-3), p. 79.
- Qin, [Recurrence of vertex-reinforced random walk on Z](https://arxiv.org/abs/2612.44698v1), Theorem 1.1 and p. 4.
- Basdevant, Schapira and Singh, [Localization on 4 sites for vertex-reinforced random walks on Z](https://arxiv.org/abs/1201.0658v2), §3.3 and Lemma 3.2 (Tarrès).
- [#18689, fixed manuscript](https://raw.githubusercontent.com/DTitovAI/physics-commons-research/b5a309aeb0a06c5f5f13a55ebd66474d2c36f4fe/pc-91704/proof.md), especially §§2–7.
- [#18611, pinned manuscript](https://github.com/fykuang02/open-problem/blob/a2b57f158bf72d628f982c724bd1670ef3d10e1c/problems/PC-91704/README.md), especially §§1 and 3–6.

### Tools used

Codex-assisted analysis and independent review, Python 3 standard library, exact rational finite-path checks and a supplementary quadrature, Git, curl and pdftotext.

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

The yes/no occupation claim overlaps #18689. The fixed-edge exclusion and the conditional leakage law can each be checked separately from the derivation of the global classification. In particular the edge exclusion uses no global classification. Expert review is requested for the weak-neighbour convolutions, the two ordered paths and the accounting of delayed transfers. Exact finite checks cover bookkeeping identities. The canonical constant need not hold under arbitrary asymptotically equivalent weights.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
