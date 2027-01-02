# Independent check of the two-zero-coordinate computation

Run from the repository root:

```sh
c++ -O3 -march=native -std=c++17 PC-91696/holes-review/independent.cpp -o PC-91696/holes-review/independent
/usr/bin/time -v PC-91696/holes-review/independent > PC-91696/holes-review/run.log 2>&1
cat PC-91696/holes-review/run.log
```

The recorded run exited with status 0 and returned `field=89 root=2 rows=13500 columns=7425 rank=7425`. The timing and memory use are specific to this host. The program tests that 2 has exact order 11 and verifies all nonzero field elements have inverses. It checks the dimensions and terminates with an error for a missing monomial or a rank shortfall.

The program independently enumerates monomials by their exponent vectors on coordinates 2 through 10. Each exponent uses three bits and a pair of vectors is stored as one integer key. Columns are ordered by the y exponents first and then the x exponents. Multiplier order is reversed and the slope-one row is processed before slope zero. For each multiplier of weight w, only shift d=-w can land in weight zero. The rows sum x_(j+d)y_j with coefficient 2^(-2adj), skipping deleted coordinates, for a in {0,1}. Explicit modular Gaussian elimination is performed over F_89. Lazy row entries are bounded by 88 + 7425*88*88, which fits in signed 32-bit integers. The program does not load data or code from the original implementation.

A full-rank reduction shows a nonzero 7425-minor over Z[zeta_11], because reduction at zeta_11 -> 2 is a well-defined ring homomorphism. Every nonzero slope follows via the field automorphism zeta_11 -> zeta_11^a. This certifies the stated characteristic-zero span, including for nonalgebraic physical vectors.

For the remaining support argument, if S contains three nonzero coordinates, Cauchy–Davenport gives |3S| >= 7 and |4S| >= 9 in F_11, so 3S and 4S intersect. A common sum produces a nonzero weight-zero monomial of bidegree (4,3). For a two-point support, the autocorrelation at the nonzero difference has exactly one nonzero term because 11 is odd. A single-point unit vector is a coordinate ray.

To use the lemma in Theorem 2, move the standard basis containing the prescribed rays to E and use chirp multiplication to put the other matched bases at slopes 0 and a != 0. The two prescribed rays are orthogonal, so they must be in the same actual basis of the complete MUB family. Every other vector in that basis has zeros in those two positions and is unbiased to both matched bases. The lemma identifies those vectors as coordinate rays, yielding the third standard basis. The final step depends on Theorem 1 and its cited external result, which this check does not independently verify.
