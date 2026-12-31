# PC-91649 odd terminal plane, one-order reduction

## Scope and inputs

Work in this directory concerns the profile ending in two vectors of length
`d-3` at trace budget `L=3d-8`. The inputs inspected were
`research/submission-refresh/round5/join.txt`, the problem statement in
`issues-91649.json`, `PC-91649/submission/{solution,odd,even}.md`, the
independent odd audit, and the existing final duplicate check. The duplicate
check records accepted issue #16738. The 3d-7 odd proof is in `odd.md`.

At this budget the full Gram matrix need not have been proved real. In
particular, a pair of terminal length-`d-3` words has Gram cost `3d-7`.
The argument below uses only the real core, whose existence still follows
from the budget. It does not claim a new upper bound on L(d,n).

## Complex-link short-operator lemma

Let d be odd and at least 7, and assume trace reality through `3d-8`.
In the irreducible terminal-plane situation write, in a suitable orthogonal
decomposition P plus Q with real P of dimension m=d-2 and complex Q of
dimension two,

    H = [ A_H          p z_H^* ]
        [ z_H p^t        K_H  ],

where `A_H` is real symmetric, `p` is a real unit vector, and `z_H` is a
complex two-vector. The real span S contains the identity. Assume there are
X,Y in S for which `omega = Im(z_X^* z_Y)` is nonzero. Then the following
operators cannot be nonzero while supported on P and real on P.

1. Any symmetric or skew-symmetric real word combination of degree at most 2.
2. Any symmetric real word combination D of degree at most 3 for which D^2
   has a real word representation of degree at most 5.

Here a degree bound permits constant and lower-degree terms. To prove this,
the real compressed matrices A_H act cyclically on p. Otherwise their real
cyclic subspace, complexified and enlarged by Q, would be a proper invariant
subspace of the original Hermitian family.

Take the least j for which `D A_1 ... A_j p` is nonzero. Then `j <= m-1`,
and `DZ` is real and supported on P for `Z=H_1 ... H_j`, because any path
leaving P before the end encounters a shorter zero product. Thus

    R = Z^* D^* D Z

is real symmetric, supported on P, and `p^t R p > 0`. Since the real core
part of `[X,Y]` is real skew-symmetric apart from the link contribution,

    Tr(R [X,Y]) = 2 i omega (p^t R p),

which is nonzero and purely imaginary. If `j <= d-4`, its cost is at most
`2(d-4)+4+2 = 2d-2` in case 1, and at most
`2(d-4)+5+2 = 2d-1` in case 2. At `j=d-3`, D has rank at most one on P.
A nonzero skew-symmetric real D cannot have rank one. For symmetric D,
`D^2=Tr(D)D`, and the respective costs are at most `2d-2` and `2d-1`.
All these costs are at most `3d-8`, including equality when d=7 in case 2.

## Consequences for the link kernel in odd dimension

Let K be the real vector space `ker(z:S -> C^2)`. Restriction to Q is
injective on K. If a kernel element has scalar restriction `a I_Q`, then
`C-a I` is a degree-one real operator supported on P and therefore zero.

For each C in K, the quadratic characteristic polynomial of its Hermitian
2-by-2 restriction vanishes at C. Indeed, its value is a degree-two real
symmetric operator supported on P, so the lemma makes it zero. Consequently
every nonscalar C in K is an affine transform of a projection whose Q rank
is one.

In fact `dim_R K <= 2`. If K modulo scalars had two independent elements,
subtract their half Q-traces and choose real combinations B,C so their
traceless Hermitian Q restrictions are orthogonal and nonzero. The 2-by-2
Pauli identity makes those restrictions anticommute and makes each square
a positive scalar multiple of the identity. The quadratic lemma then makes
the same identities hold globally. Their restrictions to P are consequently
real symmetric anticommuting invertible operators. One can normalize B to a
real involution. C maps its plus eigenspace bijectively to its minus
eigenspace, forcing `dim P` even, contrary to `dim P=d-2` odd.

The map z takes values in a four-dimensional real vector space, hence
`dim_R S <= dim_R ker(z)+4 <= 6`. In addition, if `rank_R z=2` and
`dim_R S>=4`, then `dim_R S=4` and `ker z=span_R{I,C}` for one projection C.
These are necessary conditions for a complex-Gram terminal obstruction.
They do not by themselves rule one out.

## Moment constraint across all eigenvectors

Fix a simple-spectrum T in S with eigenvalues `lambda_i` and unit
eigenvectors `v_i`. Put `s=d-3` and let U,V range over words of length at
most s. Define the real skew form on the formal real word space by

    F_i(U,V) = Im <U v_i, V v_i>.

For `k=0,...,d-2`, the trace `Tr(T^k U^* V)` has length at most `3d-8`
and is real. Therefore

    sum_i lambda_i^k F_i(U,V) = 0.

The Vandermonde nullspace is one-dimensional, giving a single skew form F
such that `F_i = F / chi_T'(lambda_i)` simultaneously for all i. When
`deg(U)+deg(V) <= 2d-7`, the extra moment `k=d-1` is affordable, so
`F(U,V)=0`. In particular, every formal word of degree at most s-1 lies in
the radical of F. This verifies the tensor observation suggested by the
coordinator.

If F is nonzero, `V_{s-1}(v_i)` is a proper complex subspace for every i.
Otherwise the lower words at that eigenvector give a real Gram basis for
the whole space, and all mixed inner products of such lower words with
words of degree at most s are real. Every degree-s word would then have
real coordinates in that basis, giving `F_i=0` and hence `F=0`.

More generally `rank_R F <= 2(d-dim_C V_{s-1}(v_i))` for every i. Indeed
the mixed products with lower words are real, so the imaginary Gram form
is entirely contributed by the complex orthogonal complement. At the
terminal profile studied here, this gives `rank_R F <= 4`. The moment
condition alone does not yet force F to vanish. For this profile, the
real span of terminal word projections is exactly `z(S)`, because only the
unique last core direction p can link to Q. Thus the rank of F is the rank
of `Im(z_X^* z_Y)` on `z(S)`. If some eigenvector has
`dim_C V_{s-1}=d-1`, then `rank F <= 2`, so `rank_R z <= 3` and the kernel
bound above gives `dim_R S <= 5`. If `dim_R S=6`, every eigenvector instead
has `dim_C V_{s-1} <= d-2`.

## Real-link conditional case

If the stronger condition `Im(z_X^* z_Y)=0` holds for every X,Y in S, all
links can be made real simultaneously. For odd d>=9, the argument in
`odd.md` sections 2--4 then applies at budget `3d-8`: its worst terminal
short-operator test costs `2d`, and `2d <= 3d-8`; the compressed-pair
bound costs at most `3d-9`. The two independent complex terminal directions
are still required. The condition is stronger than reality of the Gram
product of just two selected terminal words. For d=7 the cited worst-case
cost is 14 while the new budget is 13, so that case is not covered here.

## Check and remaining gap

Run `python3 -B terminal_checks.py`. The full output is
stored in `results/terminal-checks.txt`. The exact examples check the trace identity
at every possible shortest core distance for d=7,9,11, both for rank-one
symmetric and real skew-supported matrices. They also check the odd-core
anticommutation obstruction, Vandermonde moments and word-count endpoints.
These finite tests do not replace the proof above. An initial `python` run
failed because the default interpreter is Python 2.7. A subsequent
`python3` run failed because its environment lacks SymPy. The recorded run
uses the existing Swift environment and completed successfully.

No uniform `3d-8` or `3d-9` upper bound was established. For odd d>=9, the
remaining terminal case has `Im(z_X^* z_Y) != 0`, with the kernel
restrictions above. At d=7 the real-link case also remains to be shortened.
Other filtration profiles at the shorter budget require separate analysis
before a global upper bound can follow.
