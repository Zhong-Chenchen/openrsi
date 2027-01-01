# Outer replay audit for the fixed-phase FH enclosure

This audit was performed read-only against the outer replay rooted at the
coordinator's `research/submission-refresh/round9/replay-3960-20270101T091327Z/`
directory (outside this package).
The report is at the replay root (`report.json`), rather than inside
`PC-3960/observed/`. It identifies revision
`748129af3cd5a75a81a0c9480b5be99f0f7bb050`, started at `20270101T091327Z`,
finished at `20270101T093826Z`, and has verdict `PASS`. It contains 23 checks,
all with status 0: the check suite, the `MODES_DIR=observed` rebuild, 19 exact
trajectory comparisons, and two regenerated analyses. The report SHA-256 is
`4f12b923f7e824c8a53462125cd1bfad79205200b3c368e7de8f542111f446fc`.

I independently ran `verification/outer_audit.py` with Python 3.10.15,
NumPy 2.0.1 and SciPy-independent array operations. It reads all 19 observed
mode files and their 19 rebuilt trajectory files. Every observed time vector
equals its rebuilt time vector. Every file has the expected 18 integer vectors:
six forced vectors and twelve target/sideband partners. Across all 19 files,
the maximum incompressibility residual of the observed coefficients is
`2.950305165397111e-17`; the maximum forced `+p`/`-p` conjugacy residual is
exactly `0.0`; an independent direct ordered Fourier sum for the FH class agrees with
the rebuilt six-group FH array to a maximum of `5.818439421673296e-18` over the 18
non-historical-format files; and the maximum difference between the final observed mode
coefficients and direct extraction from each rebuilt `final_state` is exactly
`0.0`. The 19 files contain 2886 observed frames in aggregate; individual
sample counts are retained in `outer_audit.json` (100/201-sample windows,
300/301-sample continuations, the short dt/pilot controls, and the phase
control).

The independent audit output is [outer_audit.json](outer_audit.json). Its
per-file SHA-256 values provide an audit trail for both observed and rebuilt
NPZ files without embedding the external data path in public code.

## Phase-bound evidence

The three outer evidence JSON files are copied byte-for-byte into
`verification/phase_bounds/`:

| Evidence | SHA-256 | Meaning |
|---|---|---|
| `harmonics-20270101T093826Z.json` | `996b78bae38a66f7cebafa847ceee6dd537d99ad464d5bada60e32842b932572` | Per-frame Laurent coefficient triangle envelope; all 13 windows. |
| `constant-20270101T094226Z.json` | `525ea7b9e319ef626f63fb724a23c36e65534ac0ea734e69e720274be2969bd4` | Fixed six-phase floating Gram/BFGS candidates and residuals; witness stage only. |
| `exact-20270101T094549Z.json` | `fbdac4fed036d40fb8b7f54a30c67a4d6203711ffe445e19582fa314e0e8022c` | Exact transverse projection, integer Gram/Bareiss dual check, and final classifications. |

The original coordinating scripts remain at
`research/submission-refresh/verify3960_harmonics.py`,
`verify3960_constant.py`, and `verify3960_exact.py`; they were not found under
`research/submission-refresh/round9/`. Their outputs were generated against
the same replay revision and 18-mode observations audited above. The exact
stage explicitly checks transverse projection, conjugacy, integer Gram
certificates and conservative outward rounding. The earlier 09:44:55 integer
attempt that did not first remove tiny longitudinal components and the failed
192-bit common-denominator attempt are retained in the outer session/log
records; they are not used as final evidence.

For the six ABC windows, the strict arbitrary-time-dependent six-phase lower
bounds on `tau_RHS/tau_eq` are, in file order,

`1.08735079, 1.93672533, 2.51435280, 2.07802054, 1.98749153, 2.14773686`.

They all exceed one. The exact fixed-phase classifications in the final JSON
are: all six ABC windows `above`; CBA k3 N24 `below` (upper bound 0.61743073),
CBA k4 N32 `below` (0.95034318), CBA k4 N40 `below` (0.98338464), and the
remaining CBA windows `attainable` (their constant-phase intervals straddle
one). These bounds concern frozen observed velocity fields and a common six
phase vector (or, for the harmonic envelope, independently chosen phases per
sample). They do not describe a new-force re-integration or a changed
dynamical trajectory. The target low-mode energy and the fitted equilibrium
time stay fixed because only forced-wave velocity phases are rotated.

The independent forced-velocity helical split (positive/negative projection
for each of the six forced vectors, followed by direct ordered convolution)
reconstructs the FH sum to at most `7.757919228897728e-18` over all 19
files. The unique direct FH reconstruction residuals in the harmonics evidence are
below `6.1e-18` (the independent observed-vs-rebuilt audit separately checks
the input mode fields). The direct ordered sum uses
`-i[(u_p·q)u_q+(u_q·p)u_p]` for the four transverse forced vectors at each unit-axis
target, followed by the target pressure projection; this independently validates
the coordinates used by the phase scripts. The short historical `pilot-abc` file has
an intentionally empty stored `groups` array after the format repair, so its direct FH
comparison is omitted while its times, vectors, conjugacy and final-state extraction remain
exact. The exact certificate uses the transverse projector,
the integer unit-axis geometry and conjugate phases; the reported floating
divergence residuals are at most `1.3877787807814457e-17`, while the final
certificate itself is integer/fraction arithmetic with conservative outward
rounding. This distinguishes floating reconstruction error from the certified
phase envelope.

No outer source files were modified. The copied JSON files and the audit
script are derived, reviewable evidence; the full outer NPZs remain outside
this repository until the coordinator chooses which small mode observations
to version.
