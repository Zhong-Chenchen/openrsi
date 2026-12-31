# Independent audit of the general and special-case arguments

The earlier four proofs were read independently against the problem and the
source paper. No counterexample was found in the arguments listed below.
This is an expert-readable audit, not a formal verification, and the odd and
even results are proved separately in their respective files.

* **Reducible blocks:** the full-space spectral projector costs `d-1`; for
  a block of dimension `m` the two largest distinct growth lengths total at
  most `2m-3`. The one-dimensional complementary block contributes only
  real traces and can be subtracted. For the stronger odd bound, see the
  explicit descent of the pairwise promise in `independent-odd-audit.md`.
* **Branching:** if every simple-spectrum eigenvector has at most one
  independent new direction, the real trace test makes the proportionality
  coefficients real. Hermiticity equates them at both ends of each edge,
  and connectivity equates them globally. For a second simple pencil,
  connectedness persists on a fixed spanning tree by continuity; the
  resulting commutation relation contradicts the extra independent
  diagonal direction.
* **Last link and shortest product:** the core is cyclic from the linking
  coordinate; otherwise it and the terminal vector generate a proper
  invariant subspace. Minimality kills every first exit from the core in
  `CZ`. At the largest distance, the annihilated core subspace has
  codimension at most one, so the nonzero symmetric `C` has rank one and
  `C^2=Tr(C)C` saves one factor. The trace against a commutator is a nonzero
  imaginary number. The exact terminal tests in `odd_independent_check.py`
  also exercise the same minimum-distance and rank-one mechanism.
* **Single simple input:** a shortest nonreal excursion has internal
  vertices outside the chosen real connected component. If two candidate
  excursions meet at different positions, their nonzero spliced product is
  real by minimality; the two phase ratios then yield nonreal closed walks,
  at least one too short. Thus the internal position sets are disjoint. In
  the interpolation expansion, different parallel edges have different
  input labels; after fixing the word's labels and vertex sequence there is
  only one matrix-entry product. The short row test is a trace with a
  degree-`d-1` projector and a real cyclic vector, not an assertion about an
  arbitrary simple combination.
* **Commuting subfamily:** the line-pairing interpolation costs, including
  the long-line case, were checked. The input outside the commuting family
  is considered separately each time; the phase used for one input need not
  work for another. The simple-input walk argument only then combines the
  individually realifiable pairs with the same simple combination.
* **Rank-two commutator:** the maximal-distinct pencil has a scalar
  compression on every persistent repeated eigenspace; the rank-two
  commutator then supplies a vector annihilated by the commutator and hence
  a common eigenvector, contradicting irreducibility. Multiplication by the
  commutator eliminates all scalar copies even when an eigenvalue collides
  permanently. In codimension one, all but possibly one diagonal entry of
  the two-letter compression are tested by short units; the real `J^2`
  trace tests the remaining one. On reducing blocks, rank cannot increase;
  a restricted pair is either commuting or has one rank-two commutator
  core and is jointly real. Real traces of a finished whole block can then
  be subtracted before induction.

The reference in `baseline.py` is corrected to Theorem 3 / Appendix C.1 of
Shen, Fei and Ma. Their Eq. (15) was not the cited lower construction. The
independent `odd_independent_check.py` also gives an exact counterexample to
extending pairwise realifiability from the original inputs to an arbitrary
simple real combination; details are in `independent-odd-audit.md`.

At the final live duplicate check, accepted [issue #16738](https://github.com/OpenRSI-Foundation/physics-commons/issues/16738)
and its pinned proof were opened. The accepted submission already states the
same general upper bound, exact values for dimensions 3--5, a terminal-plane
necessary condition, and a simple-pencil subclass. Our general proof was
derived independently in the logged session, but those overlapping claims
are not new over that issue. The even equality and the odd upper bound are
the principal advances beyond its stated result.
