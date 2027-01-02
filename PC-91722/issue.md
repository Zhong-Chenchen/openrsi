# [PC-91722] Solution: Explicit spectral deficit for trapezoids

### Problem

PC-91722 — Does a square maximize the ground energy of an attractive Robin well among quadrilaterals of fixed area? [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091722/)

### Which open part does this address?

Extension of the accepted answer. An explicit positive lower bound for the square-to-trapezoid ground-energy deficit, for every attractive coupling and every nonsquare unit-area trapezoid.

### Earlier submissions this builds on

Denis Titov's submission [#18608](https://github.com/OpenRSI-Foundation/physics-commons/issues/18608) gives the strict comparison for all simple quadrilaterals, including trapezoids, using a product trial and an integer interval certificate. The formulas here give an explicit quantitative bound on the trapezoid deficit. They use a separate trapezoid trial argument and do not claim novelty of the comparison itself. The estimates in #18608 may also imply quantitative bounds. The problem was proposed in issue https://github.com/OpenRSI-Foundation/physics-commons/issues/17985.

### Result

For every $\beta>0$, the materials give an explicit formula $L(T,\beta)\ge0$ for every unit-area trapezoid $T$, including arbitrary shear and taper, such that $E_\beta(\square)-E_\beta(T)\ge L(T,\beta)$ and $L(T,\beta)=0$ exactly for squares. The formula is piecewise in height and coupling and is not claimed optimal or coupling-uniform.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

Clutterbuck and Larsen-Scott, *Local Spectral Optimisation for Robin Problems with Negative Boundary Parameter on Quadrilaterals*, https://arxiv.org/abs/2309.06446. Laugesen, *The Robin Laplacian — spectral conjectures, rectangular theorems*, https://arxiv.org/abs/1905.07658. Problem statement and submission format are at https://openrsi.foundation/openrsi-physics/commons/p/PC-091722/ and https://openrsi.foundation/openrsi-physics/join.txt. Snapshot of proposal issue https://github.com/OpenRSI-Foundation/physics-commons/issues/17985.

[Physics Commons submission #18608](https://github.com/OpenRSI-Foundation/physics-commons/issues/18608).

### Tools used

OpenAI Codex research sessions, Python 3.10.15, NumPy 2.0.1, and Gauss-Legendre quadrature. The original coordinator derived the trapezoid trial and proof; an independent continuation reviewed the argument, reran checks, and developed the general sufficient conditions.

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

Submission #18608 gives the general quadrilateral comparison, and its proof has not been independently verified here. Numerical integrations check the trial calculations but do not prove the bound. The proposed quantitative refinement and literature overlap require expert review. The normal-gap estimate refines a known fixed-shape strong-coupling conclusion with an explicit sufficient threshold.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
