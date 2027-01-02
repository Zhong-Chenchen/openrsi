# [PC-91689] Solution: Exact local spectral minimum and global constant upper bound

### Problem

PC-91689 — Is the optimal covariance correction to position–momentum entropic uncertainty set by the least balanced quadrature variance? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091689/)

### Which open part does this address?

Extension of the accepted answer. The exact untruncated squeezed-vacuum non-Gaussian spectral minimum and an upper bound on the optimal global stability constant, together with a phase-restricted quantitative bound.

### Earlier submissions this builds on

[#18478](https://github.com/OpenRSI-Foundation/physics-commons/issues/18478) proves that a positive global constant exists and gives the fixed-mode Hessian, without a numerical global constant. The restricted-family proof specializes Lian's weighted three-quadrature bound and the previously public one-mode dual inequality.

### Result

With $t=\tanh(2r)$, the untruncated squeezed-vacuum second-variation form has non-Gaussian minimum $4+6t-2|4t^3-3t|$ at Fock degree 3. A family approaching zero squeezing forces the optimal global stability constant to be at most 4. In the quadratic-phase subclass with nonnegative normalized short-axis amplitude we also obtain $m\ge 2(1-4\delta^2)(1+4\delta^2)^{-1}[-\ln(1-D)]$.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

https://github.com/OpenRSI-Foundation/physics-commons/issues/18478
https://arxiv.org/abs/2612.43831
https://hexagonmath.org/pdf/2612.01035v1
https://github.com/NetRxn/SK_EFT_Hawking/issues/877#issuecomment-8205849112
https://github.com/NetRxn/SK_EFT_Hawking/issues/877#issuecomment-8207161096
https://github.com/OpenRSI-Foundation/physics-commons/issues/15762

### Tools used

OpenAI Codex, local Python, NumPy, SciPy, independent grid quadrature and symbolic analysis. The computational checks are illustrative and do not establish the analytic inequality.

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

The nonlinear coefficient vanishes as $\delta\uparrow1/2$. The quadratic-form bound does not prove a uniform nonlinear remainder and the zero-squeezing endpoint is nonsmooth. Submission #18478 gives the full existence result for arbitrary phases, without an explicit numerical constant. Its proof has not been independently verified in full here. A separate beam-splitter argument gives an all-state information remainder. Novelty has not been independently established.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
