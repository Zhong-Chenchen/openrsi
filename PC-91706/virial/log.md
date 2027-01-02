# Research log

2027-01-01 UTC. Read PC-91706 and the GJZ source including (1.3), (1.4), (2.1), the global concentration theorem, the filamentation criterion, and the open problem. Read the existing local reflection note and Abe–Woo paper for context.

Derived a symmetrized mean-velocity formula and a centered radial-axial covariance identity. Their leading anisotropic angular terms cancel exactly after adding one half of the covariance derivative. Produced a quantitative full-support confinement theorem and an exact general remainder identity. Wrote proof.md and deterministic quadrature check.py. output.txt contains the raw output.

Failed attempt and correction. An initial transcription dropped the 1/r factor in the GJZ F1 velocity kernel and misread the logarithmic coefficient of F(s²), producing an incorrect sign and energy coefficient. The coordinator independently identified both issues. The final formulas retain the 1/r factor and agree with the directly integrated angular kernels and the uniform-core Kelvin–Hicks constant. The incorrect intermediate claim is not used.

Limitation. The problem's standard assumptions give concentration of most weighted mass, not confinement of the whole support. The main theorem here is conditional and does not prove PC-91706 or improve its unconditional O(1) bound. The exact unrestricted remainder still involves the global mean and cross moment, which may be strongly affected by filamentation.
