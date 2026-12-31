# Independent audit of the even-dimensional projection lift

Audit started 2026-12-31 19:45 UTC. This file is independent of the
coordinator's `even.md` and `lift_check.py`.

## Points requiring explicit justification

1. **Simple-spectrum multiplicity.** My initial review requested a
   derivative step for a determinant-only argument. On reading the actual
   proof, that request is unnecessary: it uses a bijection of eigenspaces,
   and `D+sQ` is Hermitian, so its algebraic and geometric multiplicities
   agree. Independently, the determinant approach can use
   `G'(z)=-V*(z-D)^(-2)V<0` for real `z` away from the poles. The
   discriminant of `G(z)` is a nonzero rational function because its
   nonconstant coefficient ratio ranges over a pencil containing the
   simple-spectrum `F1`. Only finitely many non-pole `z` can give
   degeneracy, and only finitely many nonzero `s` arise from them. The poles
   are excluded separately by the positive-definite group compressions.
2. **Density normalization.** An arbitrary real multiple of `I` need not lie
   in the real span of the original normalized inputs. The argument can
   instead match the desired coefficients of `P1,P2,Q` and tolerate the
   resulting extra scalar identity, which never changes eigenvalue
   multiplicities. Distinct affine shifts of `P1` supply any extra states.
3. **Compressed moments and full-word claims.** One must first reduce a
   nonzero cyclic word in `P1,P2,Q` using `P1 P2=0` and idempotency. Only
   then does an alternating length-`2m` word equal a word of length `m` in
   `F1,F2`. This reduction cannot be replaced by testing a few sample words.
4. **Dimension six.** The source treats the 3-by-3 sharp pair separately;
   a rank-two projection in dimension three is always realifiable together
   with a simple Hermitian matrix, so it cannot replace the special pair.
   Both shifted special matrices and the boundary matrix must have the
   asserted ranks, and the maximal generalized eigenvalue must be simple.

For `k >= 4`, there is a direct general proof that an admissible boundary
parameter exists: write the source's rank-two projection as `Phi Phi*` and
take `F1=epsilon(A-I)`. The two nonzero generalized eigenvalues are the
eigenvalues of
`K(epsilon)=Phi*(I-epsilon(A-I))^(-1)Phi`. The source's moment conditions
make the first `k-3` Taylor coefficients scalar, while the coefficient at
order `k-3` has a nonzero Pauli vector. Hence `K(epsilon)` is nonscalar for
all sufficiently small positive `epsilon`, and its two eigenvalues are
distinct. At `k=3`, choosing a second matrix with nonzero distinct
eigenvalues makes `K(0)` already simple. These statements justify an exact
one-dimensional kernel without taking a singular limit.

As an independent `k=3` check, use `A=diag(0,1,2)` and
`B=U diag(0,1,2) U*`, where `U` is the rational complex unitary defined in
`even_independent_check.py`. Exact rational arithmetic gives
`Im Tr(A^2 B A B^2)=20736/78125`, while all 62 binary words of length at
most five have real trace. This checks the special dimension without relying
on the original paper's particular qutrit matrix.

## Independent result

The proof in `even.md` survived the checks above. In particular, its direct
eigenspace bijection handles multiplicity, and the fixed parameter is covered
by its interpolation argument, stronger than the small-parameter existence
argument above. The rank-sum, projector-pair CS form, trace-word reduction,
normalization and extension to odd dimensions have been checked. This is a
mathematical audit rather than a formally verified proof.

`even_independent_check.py` uses exact rational Vandermonde systems and
100-decimal arithmetic for the radical factors. It checks every compressed
binary word below the threshold, directly multiplies the lifted witness,
normalizes the three states, constructs CS real bases for all three pairs,
and tests a simple pencil. Counts for `d=6,8,10,12` are respectively 62,
510, 4,094 and 32,766 shorter binary words. Their first nonreal orders are
12, 18, 24 and 30. The `d=6` starting pair differs from the one in `even.md`
and is checked exactly over the Gaussian rationals. The other computations
are high-precision evidence and are not claimed as exact arithmetic proofs.
See `results/even-independent-attempt2.txt` for all output and the retained
failed first run for the initial symbolic simplification bug.
