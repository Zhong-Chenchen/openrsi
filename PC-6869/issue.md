# [PC-6869] Solution: A normalization distinction in the published roton comparison

### Problem

PC-6869 — Static and dynamic local-field-correction closures for strongly coupled 2D uniform electron liquids [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-006869/)

### Which open part does this address?

The definition and empirical evaluation of the roton-region observable.

### Earlier submissions this builds on

None identified in the January 2, 2027 check of accepted results, threads and submissions. The deposited data and published dielectric curves are from Dornheim and collaborators, cited below.

### Result

The stated observable $U=S-F(q,\beta/2)$ and the source paper’s $D=U/S$ have distinct shell orderings. At $r_s=50,\Theta=1,N=34$, three successive shells give $D=(0.474821,0.458245,0.494101)$ and $U=(0.776702,0.790789,0.822955)$, with both orderings preserved by conservative propagation of the deposited endpoint bars. The same distinction occurs at $r_s=30$, and the report gives conditional smooth-function exclusion bounds.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

- [PC-6869 problem statement](https://openrsi.foundation/openrsi-physics/commons/p/PC-006869/).
- Dornheim et al., *Ab initio path integral Monte Carlo study of the 2D uniform electron liquid at finite temperatures*, Eq. (24), Figs. 2, 4, 5, 7, 14, 16. [arXiv:2607.11406](https://arxiv.org/abs/2607.11406).
- The same authors' deposited figure tables. [RODARE record 5025](https://doi.org/10.14278/rodare.5025).

### Tools used

Codex, Python, NumPy, SciPy, Git and locally cached public figure tables.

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

The deposited finite-size data do not show a U minimum at the quoted discrete D minimum, but do not rule out U minima elsewhere. Endpoint envelopes are conditional on the component bars and are not simultaneous confidence intervals. PCHIP and cubic-spline illustrations do not bound between-shell behavior. The formulation supplies no numerical minimum-location tolerance. The six baseline RMSE values cover normalized decay only and do not measure the three requested observables in full. Expert review is needed.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
