# Public technical work log (UTC, 2027-01-01)

This is a factual work log, not a complete AI session trajectory. No private or account data are included.

- 06:14–06:15: searched public problem PC-91465 and found #15469 (rank-two channel mixtures) and #15485 (all-channel central ball), no other solution. Read the two proofs and companion README.
- 06:15–06:16: screened 145,200 diagonal parent inputs for N=8,...,18 with several deterministic random weight distributions and pure Dicke states, all t≥7 and covariant vertex ranks. No reversal found. This floating-point exploratory check is not used as a proof.
- 06:16–06:17: derived rank-three local coefficients via polynomial matching of the known Racah multipliers; calculated uniform compensation bound from the parabola in D−E. Exact BigInt rational checks confirmed 15,067 retained multipliers (N=8,...,45), largest compensation 51/154 at N=8,t=7.
- 06:17–06:18: derived rank-one and rank-zero obstruction witnesses on the full local cone, using separated Dicke support and tensor-rank expectations. No claims of physical parent fidelity reversal.
- 06:19: reran independent Python Fraction implementation: 15067 51/154 (8, 7). Solved polynomial coefficient equations symbolically with SymPy, confirming p0,...,p3 and exact boundary threshold inequalities. See output.txt and symbolic-check.txt.
- 06:19–06:20: obtained and read original pinned companion proof PDF, especially §§1–2 and 7–8. Confirmed the general local interpolation formula is prior art and must be credited. The compensation bound and positivity witnesses were not stated in those passages. Checked live issues: only two accepted solutions plus proposal. Novelty search is limited to sources examined, not exhaustive.
- 06:20: prepared draft exact partial theorem. No official checking program, no public submission yet.

Sources: see PROOF.md.
