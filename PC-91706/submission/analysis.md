# Historical reflection test for PC-91706

**Limitation.** The two explicit profiles below are axial translates: \(w_-(r,z)=w_+(r,z+2b)\). Translation invariance makes their forward solutions translates, so they have the same long-time speed. This example is not a counterexample or a nontrivial comparison of shapes. The original text is retained unchanged in `history/reflection-original.md`.

This note gives an exact admissible family and an exact reduction for its reflected pair. It does not establish the long-time limit in PC-91706, and we do not claim a new solution or an improvement of the stated O(1) bound.

## Exact initial data

Let B(s) = exp(-1/(1-s)) for s < 1 and 0 otherwise. Define

    I0 = integral_0^1 B(s) ds,
    beta = integral_0^1 s B(s) ds / (2 I0),
    rho = epsilon/4, b = epsilon/3,
    a = sqrt(1 - beta rho^2).

For 0 < epsilon <= 1/2, define on r > 0

    w_plus(r,z) = B(((r-a)^2+(z-b)^2)/rho^2) / (pi rho^2 I0),
    w_minus(r,z) = w_plus(r,-z).

Both are smooth and nonnegative. Polar coordinates centered at (a,b) give M0 = 1, the mean of r-a is 0, and the mean of (r-a)^2 is beta rho^2. Thus M2 = a^2 + beta rho^2 = 1 exactly, for each profile. Since 0 < beta < 1/2 and 1-a <= beta rho^2, their supports lie inside the epsilon-disk around (1,0): |1-a| + b + rho < epsilon. Their maximum is (pi rho^2 I0 e)^-1, a fixed multiple of epsilon^-2. The profiles are away from the symmetry axis.

Total kinetic energies agree exactly, even though their numerical value is not fixed in advance. The energy kernel in Guo–Jeong–Zhao (1.4) depends on z and z' only through (z-z')^2. Reflecting both axial coordinates therefore leaves the double integral and its physical kinetic-energy normalization unchanged. The axial marginals are strictly positive on their support interiors and symmetric around b and -b. Their unique initial medians are b and -b. The initial difference 2 epsilon/3 is **not** a long-time speed difference.

## What reflection says about the target

Let w(t) be the global solution originating from w_plus, with axial lower and upper medians L(t), U(t), meaning the endpoints of the set of medians. In the setting of the cited global well-posedness theorem, reflection combined with reversal of time gives

    w_minus(r,z,t) = w_plus(r,-z,-t).

A reflected measure exchanges the lower and upper medians. Hence the lower median of w_minus at t equals -U(-t), and the difference asked for in the problem is exactly

    |L(t) + U(-t)| / t.

The cited concentration theorem puts more than half of the total vorticity inside a ball of radius sqrt(epsilon) for all real times when epsilon is small enough. Consequently all medians at that time lie in the ball's axial projection and 0 <= U(t)-L(t) <= 2 sqrt(epsilon). Thus

    limsup_(t -> infinity) |L(t) + U(-t)|/t
      = limsup_(t -> infinity) |L(t) + L(-t)|/t.

In particular, a positive answer to PC-91706 would force the right-hand side, subsequently followed by limsup epsilon -> 0, to vanish for every admissible family. Conversely, a family with a positive double-limsup on that right-hand side would furnish a counterexample by reflection, with exact energy and moments automatically matched. This is a necessary test and counterexample reduction, not a proof that such a family exists. The reduction also applies to the explicit smooth family above.

The uniform concentration theorem controls L(t) - t |log epsilon|/(4 pi) by O(1+|t|). For negative time, it controls L(-t) + t |log epsilon|/(4 pi) similarly. The leading terms cancel but the residual yields only an O(1) bound after division by t. The missing step is a uniform sublinear-in-t control of their sum, or a construction that violates it. Neither is supplied by the initial data or the numerical check.

## Energy check

The Python script uses Simpson quadrature for the two one-dimensional bump integrals and seeded Monte Carlo integration for an illustrative physical kinetic energy K. The numerical K estimates are not rigorous error bounds. The exact equality between plus and minus energies is established by kernel symmetry, independently of quadrature. For the paper's energy E, K = pi E under the definitions in the problem, because K = (1/2) integral u·curl A = pi integral psi w dr dz and E = integral psi w dr dz. The samplewise comparison uses the full circular Green kernel, not a near-core expansion.
