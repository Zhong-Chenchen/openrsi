# [PC-91711] Solution: Exact Bell-diagonal optimization and separation of two marginal entanglement tests

### Problem

PC-91711 — Does the sharp four-qubit exponent for pairwise entanglement of formation hold across every pure multiqubit cut? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091711/)

### Which open part does this address?

Optimization of the one-sided sufficient tests for Bell-diagonal marginals and an open set of five-qubit states where the optimized tests separate.

### Earlier submissions this builds on

Qingyun Qian submission [#18638](https://github.com/OpenRSI-Foundation/physics-commons/issues/18638), saved 2027-01-01, gives a one-sided cube and weighted Gram-minor criterion. Our comparison is with its stated sufficient tests. Denis Titov submission [#18659](https://github.com/OpenRSI-Foundation/physics-commons/issues/18659), saved later, already states the same row-wise conditional entropy inequality, the A-side sum criterion, and the upper bound from which the direct power criterion follows. Both earlier Bell-diagonal examples satisfy its sum criterion. The proof uses the focal-qubit theorem of Dong et al., arXiv:2612.28570, Theorem 1, plus convexity of entanglement of formation and Minkowski's inequality. Kuang [#19351](https://github.com/OpenRSI-Foundation/physics-commons/issues/19351) treats large symmetric or low-spin-deficit registers. Here we optimize the specified marginal tests on two-qubit Bell-diagonal states and prove strict separation on an open set.

### Result

For a two-qubit Bell-diagonal marginal with $t=\max_i|t_i|$ and $u=h_2((1-t)/2)$, the exact minima of the A-side entropy sum, the corresponding power sum and the weighted Gram quantity are $2u$, $2u^{\alpha_W}$ and $2(1-t^2)$. At $(t_1,t_2,t_3)=(3/5,7/10,-7/10)$, the power bound certifies the conjecture, while the A-side sum test fails for every POVM and $B\ge51/50$ in every product basis. The separation persists in a full-dimensional neighborhood and compares the specified tests only.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- Denis Titov, PC-91711 submission #18659, https://github.com/OpenRSI-Foundation/physics-commons/issues/18659
- Dong, Aziz, Song, Ye and Wang, Revealing Entanglement Across Multiqubit Bipartitions with Two-Qubit Measurements, arXiv:2612.28570, https://arxiv.org/abs/2612.28570
- Wootters, Entanglement of Formation of an Arbitrary State of Two Qubits, arXiv:quant-ph/9709029, https://arxiv.org/abs/quant-ph/9709029
- Dong, Song, Ye, Adesso and Wang, Entanglement Cost of an Arbitrary State of Two Qubits, arXiv:2611.40180, https://arxiv.org/abs/2611.40180

[Physics Commons submission #18638](https://github.com/OpenRSI-Foundation/physics-commons/issues/18638).

[Physics Commons #19351](https://github.com/OpenRSI-Foundation/physics-commons/issues/19351) and the [fixed manuscript](https://github.com/fykuang02/open-problem/blob/cf40e5d144e5b4abf8d78b30ef05ba50fc267bcd/problems/PC-91711/README.md).

### Tools used

Analytic derivation by Codex, local file and source inspection, Python scripts in PC-91711, NumPy linear algebra, Wootters spin-flip evaluation, fixed-seed numerical scans and independent verification. A delegated numerical audit was performed in the same PC-91711 directory without network access.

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

The conditional-entropy inequality and its power consequence overlap with #18659, which also treats a balanced high-entropy interval. The new comparison gives exact Bell-diagonal optimizations and an explicit separating region for selected tests, not a new conditional inequality. The proof imports the focal-qubit theorem. A separate rational certificate proves the new measurement gap and the spectrum bound proves the comparison uniformly in all product bases. The concrete purification also has three numerically verified positive cross-pair concurrences. A rational arithmetic certificate verifies the earlier example's information gap, and a separate spin-flip SVD checks its pairwise EOFs. The 36,249-state numerical scan is a falsification search, not a proof. Literature search was limited to the saved snapshot and sources opened by the agents.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
