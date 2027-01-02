# Inputs and verification records

The theorem concerns every admissible weight sequence. No empirical data enter the proof. [README.md](README.md) lists all eight commands and their saved outputs. Run them from this repository with Python 3 and its standard library. The main transcript check_output.txt predates the stronger result. The separate files below hold its additional diagnostics.

| Check | Inputs | Scope |
|---|---|---|
| [Paired clocks](edge-late/jump_check.py) | Four starts, six seeds and 2,400 steps per path, deterministic rational lists and a plateau weight | Exact directional ordering, consumed clock differences and jump expansion on completed prefixes. [Per-case output](edge-late/jump_check_output.txt) and [failed first coverage assertion](edge-late/jump-log.md). |
| [Cuts](submission/cuts_check.py) | q=100, δ=4, thresholds 192–196, translated integer blocks, perturbations up to one mass unit | Endpoint bounds, inward transition counts and the central crossing lower bound on every continuation of length at most 10 after two prescribed excursions. [Output](submission/cuts_output.txt). |
| [Next-neighbour check](submission/leakage_check.py) | All paths through length 12, w(k)=k+1 | Directed central counts, inverse arrival sums and matched outward/return costs. [Output](submission/leakage_check_output.txt). |
| [Inverse calculation](extension/check_inversion.py) | log n = 10⁴, 10⁶ and 10⁸, 4,000 Simpson subintervals over [0,40] and 50 bisections | Floating-point illustration of the continuous inverse, with a sinusoidal weight perturbation. [Output](extension/inversion-output.txt). |

The four earlier scripts check the profile, the maximum of clock differences, weighted edge-flow bookkeeping and the earlier necessary leakage bound. The example weights for the finite identity tests are chosen to exercise those identities. The probability-one asymptotics depend on the mathematical proof, including the hypotheses on the actual weight, recurrence and the ordered-clock lemma. No simulation is used to estimate an event of probability zero.
