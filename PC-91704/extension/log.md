# Research log

2027-01-01, UTC. Read the problem statement and existing PC-91704 proof and audit. Read Qin arXiv:2612.44698v1, in particular Section 4.1 and Lemma 4.1, and BSS p. 79 from the local archives. Derived the two-endpoint inverse-weight martingale lower bound in proof.md. It gives an exterior-visit exponent log 2+o(1) whenever the center has positive lower density, hence under triple concentration. The method did not establish endpoint balance from B_n=o(n).

The coordinator identified Physics Commons issue #18611, posted at 18:22 UTC, and provided its archived issue and pinned manuscript. Read the manuscript including Sections 1 and 2. It already states and proves the stronger unconditional lower bound for even the best time-dependent triple, with the same inverse scale and exponent, and a five-site sufficient condition. The earlier derivation in proof.md is therefore an overlapping, weaker independent calculation and is not a new claim.

Derived a constant-factor expansion of the inverse scale for the canonical exact weight and constructed an admissible oscillating weight showing that this expansion does not extend to every asymptotically equivalent weight. See inversion.md. The second calculation concerns the deterministic scale, not a strengthened probabilistic lower bound. The pinned manuscript states the logarithmic exponent but does not state either refinement. No broader novelty search was performed.

Ran `python3 -B PC-91704/extension/check.py`. It checked 40,955 path-center pairs through 12 steps using exact rational arithmetic. These checks test the finite weighted-flow identities, not martingale convergence or a theorem.

Ran `python3 -B PC-91704/extension/check_inversion.py`. Independent Simpson quadrature of the continuous integral and numerical inversion gave:

    t=1e+04 canonical residual=0.0834 oscillatory residual=-0.0296
    t=1e+06 canonical residual=0.0541 oscillatory residual=0.2759
    t=1e+08 canonical residual=0.0398 oscillatory residual=0.2615

Here t=log n; the canonical residual is s-q log(t)-2q, and the oscillatory residual subtracts the full right-hand side of (4). These numerical checks do not certify the asymptotic proof. The standard Python environment had neither scipy nor mpmath, so the check uses only the standard library.
