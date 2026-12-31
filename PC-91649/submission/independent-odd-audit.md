# Independent audit of the odd-dimensional upper bound

This audit checks `odd.md` against the earlier proof and the even lift.
No counterexample to its argument was found. It is a hand audit supplemented
by exact finite tests, not a machine-checked proof. The following are the
points at which an invalid inference or a missing word-count allowance would
invalidate the result.

1. **Reducible blocks.** For a block of dimension at most `d-2`, the earlier
   interpolation cost is at most `3d-7`. For a `d-1` block, subtracting the
   scalar block preserves the trace hypothesis. A pair remains realifiable:
   in a real form of the pair, the common eigenspace for the scalar block's
   eigenvalues has a real basis, and a unitary inside that joint eigenspace
   moves the scalar line to a real line while leaving the pair unchanged.
   The spectral promise restricts to the block. The earlier dimension
   `d-1` bound is therefore available.
2. **Profiles and the terminal plane.** The branching filtration leaves
   either the one-terminal-vector profile already handled by the terminal
   lemma, or the profile ending in `(d-3,d-3)`. For this second profile the
   Gram product of those vectors costs `3d-7`, but a generator entry between
   them costs `3d-6`. It is essential to retain the possible imaginary
   skew form on that plane. An exact plane example and the degree count are
   in `odd_independent_check.py`.
3. **No short core-supported operator.** If `D` is supported on the real
   core, let `j` be its shortest nonzero core product on the linking vector.
   The truncated cyclic span has dimension at least `j+1`. For
   `j <= d-4`, `Z*D*DZ` has degree at most `2(d-4)+5`; for `j=d-3`,
   the core has dimension `d-2`, so `D` has rank one. A real skew matrix
   cannot have rank one; a real symmetric rank-one matrix satisfies
   `D^2=Tr(D)D`. Multiplying by the three-letter test `X H Y` costs at most
   `2d <= 3d-7` and yields imaginary part
   `(p*Rp) h_H z_X^t J z_Y`. Exact rank-one and skew examples exercise each
   distance in dimensions 7, 9 and 11.
4. **Projection and the two cases.** For `C` in the link kernel, a scalar
   plane compression would give a forbidden core-supported operator. Its
   quadratic characteristic polynomial, evaluated at `C`, is a real
   symmetric degree-two operator supported on the core; it vanishes, so an
   affine transform of `C` is a projection with rank one on the plane.
   If its imaginary plane component is nonzero, the plane blocks of all
   short words on the real subspace are symmetric. The successive
   commutator tests force the core-link vectors to vanish. Joint spectral
   interpolation then yields exactly three joint points, or else a forbidden
   degree-two core operator.
5. **Compressed simple spectrum.** In the previous case, if every compressed
   combination had a repeated eigenvalue, then for every `x` above the three
   scalar poles the positive matrix `G(x)` would have a repeated eigenvalue.
   Its reciprocal tends to infinity along suitable choices as `x` tends to
   infinity. The resolvent eigenspace bijection would give infinitely many
   parameters where the full Hermitian pencil has repeated eigenvalues,
   contradicting its nonzero discriminant. This checks the direction and
   multiplicity needed to apply the unrestricted theorem in rank `r`.
6. **Vanishing imaginary link kernel.** In the second case, the tests using
   `CH` and `CH^2` diagonalize the plane compressions. The identity involving
   `Im Tr(X^2[C,H])` forces `Cp=0`; the exact test gives 0 for `Cp=0` and
   -2 for an example with `Cp=p`. After `[C,H]=0`, both `CXC` and `UXU`
   (after scalar shifts) are supported on the core. Their squares have
   **five**, not six, letters because `C^2=C` and `U^2=U`; the exact `d=7`
   example attains the full `3d-7` budget. The remaining block-path reduction
   is valid because `H` vanishes on the `C` space, `Z` switches the two
   spaces, and every excursion through the `C` space contributes `Z^2`.

The exact arithmetic log is `results/odd-independent.txt`. It also contains
an independent counterexample to a tempting shortcut: pairwise realifiability
of the original states does **not** imply that a simple real combination is
pairwise realifiable with each original state. Set
`A=diag(0,1,3)`, `B=[[0,1,2],[1,0,3],[2,3,0]]`,
`u=(1,i,1+i)^t`, and `C=uu*`. The three density matrices are
`rho1=(A+I)/7`, `rho2=(B+6I)/18`, `rho3=(C+I)/7`. The first two are real
together, and any Hermitian matrix and a rank-one perturbation of a scalar
matrix are realifiable together. Yet `T=rho1+rho3` has discriminant
`1101/117649`, while `Im Tr(T^2 rho2 T rho2^2)=-5/111132`. These states do
not satisfy the short-trace hypothesis; the example rules out only that
shortcut, not the stated theorems.
