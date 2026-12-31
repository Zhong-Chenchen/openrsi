# PC-91649, odd-dimensional longest-profile investigation

## Scope and sources inspected

Read `research/submission-refresh/round5/join.txt`, the PC-91649 item in
`research/submission-refresh/round5/founding.json`, all three of
`PC-91649/submission/{solution,odd,even}.md`, the independent odd/general
audits, `PC-91649/results/dedup-{final,refresh}.txt`, and the pinned local
snapshot of Titov's proof under `research/submission-refresh/round5/comparison-16738/`.
The recorded duplicate search found the accepted general-bound result
#16738. The stronger result below is a local necessary condition, not a new
claim about the published global value of L(d,n).

## Longest profile at order 3d-8

**Proposition.** Let d be odd and at least 7. Let S be a real linear space of
Hermitian d-by-d matrices containing I, with dim_R S at least 4, acting
irreducibly, whose traces of all words of length at most 3d-8 are real.
Suppose S contains a simple
element T and an eigenvector v whose word-filtration profile is

    0, 1, 1, 2, 3, ..., d-3, d-2.

Then either S has a common real basis, or dim_R S = 4. In the latter case
S contains a nonscalar projection C with rank(C) at most (d-1)/2. In the
layer basis below, C is block diagonal and its restriction to the terminal
plane has rank one.

No pairwise-realifiability assumption is needed for this local statement.
It does not address the profile whose two last vectors have equal length,
and it does not resolve the dimension-four exceptional case.

**Proof.** Put L=3d-8. The projector vv* is a real polynomial in T of
degree at most d-1. For products W_i of length ell_i,
Gram entries and matrix elements with one extra generator are real whenever
their respective degrees d-1+ell_i+ell_j and d+ell_i+ell_j are at most L.

The filtration through length d-4 has dimension d-2. Its two largest
lengths are d-4 and d-5, so its Gram products and compressed generator
entries pass the budget. Orthonormalize that core with real coefficients.
Let p be the unit vector in its last one-dimensional layer. Choose unit
vectors f and g in the next two one-dimensional orthogonal layers. Because
each H in S changes filtration depth by at most one, in P plus span{f,g},

    H = [ A_H   p z_H    0   ]
        [ z_H* p*  a_H   w_H ] ,
        [  0       w_H*  b_H ]

where A_H is real symmetric, z_H,w_H are complex and a_H,b_H are real.
The choices of phases for f and g are free. The compressed A_H act
cyclically on p. Indeed, the orthogonal complement in P of their cyclic
span would be invariant under every H, since it is orthogonal to p.

If all z_H lie on one real line, rephase f to make them real. The core P+Cf
is then real and the last vector g couples only to f. The terminal-link
lemma in `solution.md` makes all H real at trace cost at most 2d-1, which
is at most L for d>=7.

Otherwise z:S -> C has real rank two. We prove the following core
annihilation statement. For every C in ker z, let K_C be its compression
to span{f,g}, and q_C(t)=t^2-tr(K_C)t+det(K_C). Then

    q_C(C) = 0.                                                (1)

The matrix D=q_C(C) is a real symmetric operator supported on P. Suppose
it is nonzero. Choose the shortest r and a product Z=H_1 ... H_r with
D A_{H_1} ... A_{H_r} p nonzero. Core cyclicity gives r<=d-3. Minimality
shows that DZ is real and supported on P: a path that leaves or enters P
must pass through p, and the segment between D and its first such crossing
contains fewer than r compressed factors. Consequently

    R = Z* D^2 Z

is real, positive semidefinite and supported on P, with p*Rp>0. Take X,Y
with Im(z_X conjugate(z_Y)) nonzero. The core term in Tr(RXY) is real,
while its contribution through f gives

    Im Tr(RXY) = (p*Rp) Im(z_X conjugate(z_Y)) != 0.           (2)

Since D has degree at most 2, the displayed witness has length at most
2r+6. If r<=d-4 this is at most 2d-2. If r=d-3, minimality makes D kill
at least d-3 independent core directions, so its rank is one. Thus
D^2=tr(D)D, and (2) is representable by a linear combination of words of
length at most 2r+4=2d-2. In both cases 2d-2<=3d-8, a contradiction.
This proves (1). In particular compression ker z -> Herm(2) is injective:
K_C=0 forces C^2=0, hence C=0.

If dim ker z were at least three, its image would contain I and two
linearly independent traceless Hermitian matrices U,V. After a real
Gram-Schmidt adjustment and rescaling, U^2=V^2=I and UV+VU=0. Let their
preimages in ker z be C_1,C_2. Applying (1) to C_1, C_2 and C_1+C_2 gives

    C_1^2=C_2^2=I,       C_1 C_2+C_2 C_1=0.

C_2 maps the +1 eigenspace of C_1 bijectively to its -1 eigenspace. Their
dimensions are equal, so d must be even. Since d is odd, dim ker z<=2.
Because rank_R z=2 and dim S>=4 in the non-real case, dim S=4 and
ker z=span_R{I,C} for some nonscalar C. The tail K_C is nonscalar, because
otherwise (1) and Hermiticity imply C is scalar. Its two distinct real
eigenvalues affine-normalize C to a projection with rank one on the
terminal plane. Replace C by I-C if necessary to make its rank <=(d-1)/2.
This proves the proposition.

**Consequence under the PC-91649 pairwise promise.** In a non-real tuple,
rank(C) is at least two. Otherwise, irreducibility supplies H in S with
[C,H] nonzero. A nonzero commutator with a rank-one projection has rank
exactly two, contradicting the rank-two-commutator theorem in
`submission/rank-two.md` because 2d-1<=3d-8. More generally, every
nonzero [C,H] must have rank at least four. Thus in d=7, the projection has
rank two or three. If dim S<=3, two original inputs and I span it and the
pairwise promise itself supplies a real basis.

## Why the projection constraint does not finish the argument

The projection condition and odd dimension alone do not force z to have
rank one. `profile_checks.py` checks an explicit irreducible 7-dimensional
block-form example with dim S=4, ker z=span{I,C}, a rank-two projection C
with rank one on the terminal plane, and two independent link phases. It
is irreducible, has a simple input, and its original inputs are pairwise
realifiable: C and X are real, while Y has rank one. Adding scalar
multiples of the identity and normalizing gives density matrices with the
same properties. It also has a nonreal short trace, so this is a
counterexample to that shortcut only. It does not obey the trace hypothesis
and is not claimed to arise from the stated eigenvector filtration.

The same script gives a real, irreducible d=7 example having the longest
filtration profile at one simple-pencil eigenvector. Thus a proof that
eliminates every such profile from trace reality alone cannot work. The
script also proves by an exact polynomial gcd that after replacing the
pencil by T+X, all seven eigenvectors have profile [1,3,7]. This example
does not prove that a better eigenvector always exists.

## Commands and results

From the PC-91649 directory run

    python3 -B profile_checks.py

Full successful output is in `results/profile-checks.txt`. The exact symbolic
computations use SymPy; the pencil perturbation also receives a NumPy check
with a stated numerical rank tolerance. For T+X in the real example the
seven filtration dimensions are exactly [1,3,7], as shown by the nonzero
minor modulo the characteristic polynomial. In the local projection example,
the exact first nonreal word is CXXXXYX, with trace i, after all shorter
words on C,X,Y have been exhaustively checked.

The initial `python3` command failed because the system interpreter lacks
NumPy. The first run using the existing `swift` environment exposed a
`row_join` API mistake, which was corrected to `Matrix.hstack`; the command
above then completed successfully. An exploratory one-liner attempted
`sympy.det(..., method=...)` and failed because the method option belongs
to `Matrix.det`; that was corrected in the reproducible script. Another
seven-vector selection gave a zero determinant and was replaced by the
recorded nonzero minor. No new upper bound for the open odd case is claimed
here.
