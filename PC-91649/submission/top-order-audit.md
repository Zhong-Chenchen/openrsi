# Audit of the conditional `3d-8` criterion

## Verdict

The proposed conditional implication and the bound of `2n-1` additional
scalar trace conditions are valid for irreducible tuples in odd dimensions
`d>=9`, with the proof details below. The additional conditions are
adaptively chosen real linear combinations of Bargmann invariants of order
at most `3d-7`. The count is a count of these linear combinations, not a
bound on the number of individual Bargmann invariants in their expansions.
The criterion does not lower the unconditional upper bound.

## Filtration and exceptional words

Let `s=d-3`, let `V_j` be the word filtration from the chosen branching
eigenvector `v` of simple-spectrum T, and write `P=V_{s-1}` and
`r=d-dim_C P`. Irreducibility makes every step strictly increasing until it
fills the space. Since `dim V_1>=3`, the baseline dimensions give `r<=2`.
If `r=0`, all Gram entries of word vectors spanning the space are real at
cost at most `(d-1)+2(s-1)=3d-9`. Their generator entries are real at cost
at most `d+2(s-1)=3d-8`, so the real basis follows immediately.

Assume `r>0` and put `t=dim(V_{s-1}/V_{s-2})`. The dimension count gives
`t<=2` for `r=1`, and `t=1` for `r=2`. Choose original words
`B_1,...,B_t` of exactly length `s-1` whose vectors form a basis modulo
`V_{s-2}`. Set `W_{a,b}=rho_a B_b` for all `a=1,...,n` and
`b=1,...,t`. Their projections to `P^perp` span
`V_s / V_{s-1}`. This follows by decomposing every word vector of length
`s-1` into the B directions and `V_{s-2}` before applying one original
generator. Let `q` be this projected complex dimension. Irreducibility
implies `1<=q<=r`.

Every word vector of length at most `s-1` has real inner product with every
word vector of length at most s. The maximal cost is
`(d-1)+(s-1)+s=3d-8`. Gram--Schmidt therefore gives P a real orthonormal
basis in which the coordinates of all `W_{a,b}v` projected onto P are
real. The matrices compressed to P are real as their entries cost at most
`d+2(s-1)=3d-8`.

## Equivalence and count

Select q of the `nt` projected vectors that form a complex basis, and denote
their words by `W_1,...,W_q`. For each selected word and each unselected
word, and for each unordered pair of distinct selected words, impose

    Im Tr(T^(d-1) W_i^* W_j) = 0.

The eigenprojector of v is a real polynomial in T with leading coefficient
`1/chi_T'(lambda_v)`, which is nonzero. Every lower-power term in its
expansion has total word length at most `3d-8`. Hence each condition is
equivalent to `Im <W_i v,W_j v>=0`. Since all projections to P have real
coordinates, this is equivalent to reality of the corresponding projected
inner product in `P^perp`.

The conditions make the q-by-q Gram matrix of the selected vectors real
and make their inner products with every remaining projected vector real.
This Gram matrix is invertible. Consequently every remaining vector has
real coordinates in the selected complex basis, and the imaginary part of
every projected Gram product vanishes. In particular, it is essential to
include the selected-selected tests when `q=2`; requiring real products
only against unselected vectors would not suffice.

For `N=nt` vectors the number of conditions is

    q(N-q) + q(q-1)/2.

The possible cases give the following sharper counts.

| r | t | q | Number of conditions |
| --- | --- | --- | --- |
| 1 | 1 | 1 | n-1 |
| 1 | 2 | 1 | 2n-1 |
| 2 | 1 | 1 | n-1 |
| 2 | 1 | 2 | 2n-3 |

Thus the proposed uniform bound `2n-1` is correct. The choice of T, v,
the B words, and the q independent projections can depend on the tuple.
In general a single listed scalar trace expands into many words when T is
expanded in the original input matrices.

## Completing the three cases

**r=1, q=1.** Adjoin the selected projected vector to the real basis of P.
The generator entries inside P are already real. Entries from the new
vector to `V_{s-2}` fit the `3d-8` budget. Entries from the new vector to
the t directions represented by the B words are real because
`<B_b v, rho_a W_i v> = <rho_a B_b v, W_i v>`, whose imaginary part is
among the checked projected Gram products. Removing the real P component of
`W_i v` changes this entry only by a real number. The single diagonal entry
on the new direction is real by Hermiticity. This gives a common real basis.

**r=2, q=1.** Now `t=1` and `V_s` has codimension one. The same argument
makes the compression to `V_s` real, with the only new level-s direction
one-dimensional. Since each generator maps P into `V_s`, the last orthogonal
direction couples only to that new level-s direction. The one-dimensional
terminal-link lemma in `solution.md`, section 4, applies at cost at most
`2d-1<=3d-8`. It supplies a common real basis.

**r=2, q=2.** Here `t=1` and the two new directions fill the terminal
plane. The tested Gram products make the entire real span of the projected
links a real Gram space. Choosing its real orthonormal basis makes all
core-to-plane links real. The plane blocks may still have an imaginary
antisymmetric part. The two cases in `odd.md`, sections 2--4, apply directly.
Their maximal short-operator test costs `2d`, which is at most `3d-8` for
the stipulated odd dimensions `d>=9`. The compressed-pair trace bound in
section 3 is at most `3d-9`. These arguments yield a common real basis.

## Scope of this audit

This is an independent AI review of the conditional statement and its degree
counts, using the existing terminal-link and odd-dimensional proofs. It
does not give an unconditional `3d-8` bound or cover `d=7` in the two-plane
case. For a trace-based experimental protocol, obtaining the adaptive
projection ranks and choosing independent projected vectors may require
additional information beyond the stated scalar trace conditions.
