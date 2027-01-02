# Comparison with issue #18684 and proof audit

The official [PC-91706 statement](https://openrsi.foundation/openrsi-physics/commons/p/PC-091706/) asks about the lower axial median of two smooth, nonnegative, initially epsilon-supported rings with fixed amplitude bound, M0 = M2 = 1 and exactly equal kinetic energies. The requested limit takes the long-time limsup before epsilon tends to zero. It imposes no all-time radial annulus or improved concentration hypothesis.

[Qingyun Qian's issue #18684](https://github.com/OpenRSI-Foundation/physics-commons/issues/18684), opened on 2027-01-01 at 19:31:12 UTC, states a partial result. Its [pinned proof](https://github.com/QingyunQian/OpenProblemHunter/blob/e804bf494e7805475d0df795b5d99aaa188cfbe8/problems/fluid-dynamics/PC-091706-mixed-centroid-virial/submission/solution.md) assumes a fixed radial annulus c <= r <= C for the entire evolving support and, uniformly in time, a ball of radius delta containing at least 1-eta of the circulation, with (delta+eta)|log epsilon| tending to zero. Under these extra hypotheses it claims the median drift is K/(2 pi)+3/(8 pi)+o(1). It allows axial support to grow without bound. The issue explicitly says that it does not derive its additional hypotheses from the official initial data.

The local [drift proof](submission/impulse.md) asserts two distinct statements under the original initial hypotheses, using E=K/pi and L=|log epsilon|. The impulse centroid J=integral r^2 z w has averaged drift E/2+3/(8 pi)+O(L^(-1/2)). For each fixed a>0, the median drift has the same baseline plus (E/2) times the time-averaged exterior impulse P_a=integral_{|z-Z|>a} r^2 w, with an O_a(L^(-1/2)) remainder. These are claims requiring expert verification. They yield the stated exact double-limsup reduction, but do not remove the tail term for arbitrary admissible rings. Issue #18684's unconditional mixed-centroid virial identity is an exact derivative identity for P=(3P0+P2)/4, not an unconditional asymptotic drift law for J=P2. Both analyses use the same numerical baseline, though the centroid observables and hypotheses differ.

The local [rearrangement note](submission/rearrangement.md) proposes the additional initial condition D_epsilon=H(f_0^*)-H(f_0) -> 0. It claims that this condition bounds the fixed-window exterior impulse by 2D_epsilon/L+O_a(L^-2), and hence forces equal median speeds for equal-energy pairs when both deficits vanish. It constructs distinct smooth initial profiles with zero deficit and exactly matched energies. This is an initial-data criterion that would give an actionable class without imposing an all-time annulus or an all-time concentration improvement. This is a scope distinction conditional on the local proof, not a proof of strict set inclusion between its solutions and those of #18684. In particular, the fixed-a estimate has constants depending on a and does not establish the shrinking-ball estimates or annular support required in #18684. Conversely, #18684 does not assume a small initial rearrangement deficit. Whether either condition implies the other along actual Euler evolutions is not established here.

## Audit observations

- The constants in the local centroid law agree algebraically with the baseline in #18684 after substituting E=K/pi. The local proof uses a bounded localized mixed moment to claim a time-average of its angular factor A of 1/2, yielding the 3/(8 pi) term. The exact identity in #18684 alone does not establish this unconditional centroid asymptotic.
- The local fixed-window median formula relies on two smooth tracks bracketing P_a. Their endpoint differences from the median must be controlled uniformly in time, and the fixed-window error constants must be held fixed as epsilon tends to zero. The inequalities bracket an integral in time rather than prove pointwise equality of the smooth cutoff and the sharp indicator.
- The rearrangement argument relies on equimeasurability of epsilon^2 w/r in the transformed variables, the Riesz inequality for a truncated logarithmic kernel, and the local energy and weighted-tail estimates. These steps have not been independently verified as a full rigorous PDE proof in this comparison. The estimates for shrinking a are not supplied.
- No specific fatal error in the two local proofs was established during this comparison. The uniform kernel estimates, differentiation and cutoff arguments, and the constants in the exterior-energy estimate remain substantive points for expert review. Existing scripts check moment and kernel normalizations and sample static configurations, and do not simulate Euler evolution or certify the theorem.

## Reproduction

From the project root, inspect the archived official problem, issue and pinned proof with

```sh
sed -n '59,76p' research/submission-refresh/round1703/refresh-20270101T193104Z/pc-91706.html
python3 -c 'import json; x=json.load(open("research/submission-refresh/round1703/refresh-20270101T193104Z/discussion-18684.json")); print(x["issue"]["created_at"]); print(x["issue"]["body"])'
cat research/submission-refresh/round1703/refresh-20270101T193104Z/pinned/18684-solution.md
cat PC-91706/submission/impulse.md PC-91706/submission/rearrangement.md
python3 -B PC-91706/virial/check.py
```

The five original numerical reproduction commands and their recorded interpreter are in [README.md](README.md). The archived snapshots document what was inspected at 19:31 UTC and do not constitute a later live literature search.
