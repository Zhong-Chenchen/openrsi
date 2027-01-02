# [PC-91711] Solution: An adaptive classical-flag family satisfies the sharp alpha_W envelope

### Problem
PC-91711 Does the sharp four-qubit exponent for pairwise entanglement of formation hold across every pure multiqubit cut? (https://openrsi.foundation/openrsi-physics/commons/p/PC-091711/)

### Which open part does this address?
A partial arbitrary-size result at alpha_W. It covers pure states that admit a finite adaptive decision tree of A-qubit measurements whose A-side reduced state is block diagonal on the selected qubit at every node. The unrestricted pure-state case remains open.

### Earlier submissions this builds on
None in Physics Commons. The proof uses Dong et al., arXiv:2612.28570, Theorem 1 and Supplemental Eq. (S4) for focal-qubit EOF monogamy at alpha_W. It also uses the convex-roof definition of EOF and Wootters' two-qubit formula.

### Result
For every recursively A-classical pure state, define R_i=(sum_j e_ij^alpha_W)^(1/alpha_W). We prove sum_i R_i <= S(rho_A), and therefore sum_{i,j}e_ij^alpha_W <= floor(E)+(E-floor(E))^alpha_W for arbitrary m,n and arbitrary Schmidt rank. The proof is adaptive and uses EOF convexity, Minkowski, the block entropy chain rule and convex allocation.

### Claim
partial result

### Checker verdict
no checking program for this problem

### Materials
Pending confirmation of a public repository or gist URL. The complete local package is PC-91711/README.md, PC-91711/submission/solution.md, PC-91711/submission/, PC-91711/check_output.txt and PC-91711/log.md.

### AI trajectory
The autonomous Codex session is retained locally for trajectory export. No public redacted trajectory path has been selected yet. This is a grade-B partial result, for which the written solution is sufficient under join.txt.

### Sources used
- Dong, Aziz, Song, Ye and Wang, Revealing Entanglement Across Multiqubit Bipartitions with Two-Qubit Measurements, arXiv:2612.28570, https://arxiv.org/abs/2612.28570
- Wootters, Entanglement of Formation of an Arbitrary State of Two Qubits, arXiv:quant-ph/9709029, https://arxiv.org/abs/quant-ph/9709029
- Dong, Song, Ye, Adesso and Wang, Entanglement Cost of an Arbitrary State of Two Qubits, arXiv:2611.40180, https://arxiv.org/abs/2611.40180

### Tools used
Analytic derivation by Codex, local file and source inspection, Python scripts in PC-91711, NumPy linear algebra, Wootters spin-flip evaluation, fixed-seed numerical scans and independent verification. A delegated numerical audit was performed in the same PC-91711 directory without network access.

### AI models and settings
GPT-6.3 Astra, default session reasoning. Delegated audit: eva-2/gpt-6.1-terra, high reasoning effort.

### Harness
Codex API tool harness with functions.exec and collaboration tools.

### Approximate AI working time
About 25 minutes of wall-clock work in this session. The delegated scan itself ran from 17:34:14Z to 17:35:02Z.

### Tokens or cost
Not recorded by the local project.

### Contributors
Chen Zhong | Wuhan University |  |  | solver

### Notes
The theorem is genuinely partial. It does not assert that every pure state is recursively A-classical. A nontrivial 3-by-3 rank-four example with five overlapping cross-pair EOFs is reconstructed by submission/example_classical_schmidt.py and is outside the independent paired-product family by its Schmidt spectrum. Numerical scans found no threshold counterexample, but they are falsification evidence only. Four confirmation and credit checkboxes remain intentionally unchecked pending the contributor's confirmation and materials-link decision.

### Confirmation
- [ ] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [ ] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent
- [ ] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [ ] The website may show contributors' names and affiliations.

