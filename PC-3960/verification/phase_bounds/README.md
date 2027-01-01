# Fixed-observed six-phase enclosure evidence

The three JSON files in this directory are byte-for-byte copies of the
coordinator's final outputs from the outer replay. Their source hashes are:

| Script | Source SHA-256 |
|---|---|
| `verify3960_harmonics.py` | `f4f6f58aefbeaaf0e618ada98addee3a08ae017185029e700b2c466e4a6a7f59` |
| `verify3960_constant.py` | `6b22013166689e3442f484066b95238bc9b6230105ad41bd3b03cf86b564d584` |
| `verify3960_exact.py` | `2e9721cd93fee270cbd635eb1d6115e33acdf49127c3522b8c29784b870347c6` |

The scripts remain at `research/submission-refresh/verify3960_*.py` outside
this package because their original entry point is the outer replay directory.
The package's independent cross-check is `../outer_audit.py`: it validates the
report, all 19 observed/rebuilt trajectories, exact mode geometry,
transversality, conjugacy, final-state extraction, direct FH convolution and
forced-mode positive/negative helical reconstruction. The copied JSON outputs
are sufficient to audit the numerical classifications without reusing the
outer script path.

The harmonics algorithm takes the squared-norm Laurent polynomial, combines
equal frequencies, and sums coefficient moduli. This is a valid triangle
upper bound for arbitrary independently chosen phase at each sampled frame.
The constant-phase output is a witness/floating Gram stage. The exact output
uses the precisely transverse projected coefficients, integer Gram arithmetic,
Bareiss principal-minor positivity and outward rounding; its classifications
are the final phase conclusions. All phase changes are applied to the frozen
observed forced-wave velocity coefficients, with conjugate phases at negative
wavevectors. No external force is re-integrated.
