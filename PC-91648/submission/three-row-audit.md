# Independent audit of the three-row argument

## Assessment

No error was found in the claimed theorem, its large-length bound, the use of (R1), or the strict strip comparison. The finite computations below independently verify the displayed formula for every n from 1 through 64 using a different exact probability calculation. This is an audit of the argument, not a formal proof checker. In particular, the strip Jacobian experiments cover finitely many linearity regions and do not replace the piecewise-linear proof.

The problem statement in the saved `../research/submission-refresh/round5/pc-91648.html` concerns square rectangles. The three-row theorem is a partial result for the wider rectangular question and gives the 2-by-2 square case, rather than a resolution of the general square question.

## Checks of the argument

1. The auxiliary coordinate l satisfies 0 ≤ l ≤ s ≤ z at initialization and throughout. In a surviving step, fixing s' gives l' = l + min(z,s') − s, with l' ≤ s' ≤ z'. Conversely, s = l + min(z,s') − l' satisfies l ≤ s ≤ z, A = s' − s ≥ 0, B = z' − max(z,s') ≥ 0, and C = d' − d ≥ 0 under the displayed interlacing inequalities. On each branch the determinant in the change of variables has absolute value 1. The sum A+B+C equals the sum of the three output coordinates minus the sum of the three input coordinates. The initial density is indeed e^(−d), constant in s, and integrating over the final s' gives y₂−y₁. Boundaries have zero measure.
2. The determinant of the one-step indicator kernel has the stated interlacing support. Its composition follows by integrating the product of determinants over the ordered chamber, giving the determinant of the ordinary convolutions. Integration in d produces e^(−z)k_(n+1)(y−z), and the two-row minor equals the stated gap times the product of k_n, divided by n.
3. For the spacing formula the last table row remains correct even when Z exceeds a+b. In that range U becomes the smallest shifted value and the signed lower gap is Z−a−b, producing a(Z−a−b). Integrating all three cases gives (2). The truncated-moment identity, signs of the two integrations by parts, and the relation ∫y³f³ = nD agree with (3). The script checks the polynomial identities exactly for every n ≤ 64. Their general identities also follow by coefficient comparison. All boundary terms contain a positive power of y at zero, including n=1, and decay exponentially at infinity.
4. The bounds at n=32 were checked as exact rational inequalities, including the lower bound on the truncated exponential series for the density maximum. The ratios for M_n/n and D_n/n are correct. The inequalities for the three ranges of t hold for n≥65, and the asymptotic coefficient is 3√3/(2π).
5. In (R1), the prefix comparison uses bottom indices 1,…,a and middle indices 0,…,a−1. The suffix comparison from (a,0) uses bottom indices greater than a and the middle and top rows at indices at least a. Endpoint weights cancel, so the two events depend on disjoint weights. The two-column probability q_a follows from the symmetric continuous random-walk survival identity. The reflected bound and the edge cases lead to (R2).
6. In the strip transformation the formulas for L_i recover c, the running maxima, and then the original cumulative weights. On each full-dimensional region the map and its inverse are integer linear, so their determinants are reciprocal integers and hence ±1. The strictness example has corner weights 10, ordinary off-corner weights 1, and exceptional weight 18. The indicated exceptional path loses exactly one to the corner, while c=9, and every other competitor remains below the corner. This gives an open positive-probability set outside the image. The script checks the inverse, preservation of total weight, positivity, and Jacobian at 600 reproducible generic points with s≤6.

## Independent exact calculation

Run from `PC-91648` with Python 3:

```sh
python3 three_row_audit.py > results/three-row-audit.txt
```

The program independently constructs the three-clock survival probabilities as exact `fractions.Fraction` values, reusing only the preceding top-clock layer. It compares them against the integral formula and against the recorded outward-rounded bounds for all 64 lengths. All agree exactly or lie within the recorded bounds. It checks 1,024 rational inequalities, with maximum ratio 18/23 at (n,t)=(2,1). At n=32 it obtains M_n/n = 0.049673376873983446 and D_n/n = 0.09125227055038412. The final run passes all assertions.

## Work record

Local clock on initial inspection was `2027-01-01T04:45:54+08:00`. Read `../research/submission-refresh/round5/join.txt`, the saved problem HTML, `submission/three-row-theorem.md`, `submission/rectangles.md`, `submission/strip.md`, `three_row_exact.py`, and the first rows of `results/thin-full.txt`. The independent recurrence and checks are implemented in `three_row_audit.py` without importing `three_row_exact.py` or the existing probability code. `python3 -c 'import sympy; print(sympy.__version__)'` failed with `ModuleNotFoundError`, so polynomial checks use exact standard-library arithmetic. The first run of the new script failed because the audit script expanded the constant term of q−2q²−2n incorrectly as −2n²−n. Correcting this to −2n²−3n produced a passing run. A final run after adding the strip checks also passed and wrote `results/three-row-audit.txt`.
