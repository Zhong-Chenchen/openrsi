# Independent review of the uniform drift and exterior-impulse criterion

## Verdict

The current `PC-91706/submission/impulse.md` repairs the principal gap in the earlier proposed sharp-tail argument. Its two smooth tracks have endpoints uniformly close to the same median, so their time-averaged smooth defects must agree up to the drift-law error. They also bracket each solution's sharp exterior impulse. This gives the sharp-tail formula for each solution before the two solutions are compared. I found no definite counterexample to the resulting formulas during this review.

My earlier objection concerned subtracting two independent smooth bounds directly. That objection does not apply to the revised proof, which first uses the common median to relate the two smooth defects for each solution. The revised deduction is substantive and should be kept explicit. The remaining points below are checks and places where more detail would make the proof independently verifiable.

The reviewed statement is the original problem archived in `research/submission-refresh/round17/refresh-20270101T171655Z/issues-91706.json`, and the cited concentration and kernel input is GJZ arXiv:2602.20131v1, archived in `research/submission-refresh/round17/sources/2602.20131.txt`. The order of limits is `limsup_epsilon limsup_T`, so all drift errors must be uniform in time.

## The sharp cutoff argument is valid

For a fixed `a>0`, choose a wide profile with `chi'=1` on `[-3a/2,3a/2]` and support in `[-2a,2a]`, and a narrow profile with `chi'=1` on `[-a/3,a/3]` and support in `[-2a/3,2a/3]`. For all sufficiently small epsilon, their respective tracks satisfy `|X_wide-Z|+|X_narrow-Z|=O_a(1/L)` and the pointwise defects obey

`P_wide(t) <= P_a(t) <= P_narrow(t)`.

Integrating the same smooth drift law for both tracks gives

`(Z(T)-Z(0))/T = V + (E/2) average(P_wide) + O_a(delta + 1/(LT))`

and the same equation with `P_narrow`. Because `E>0`, the bracket yields the same formula with `P_a`. In particular the weighted time-averaged difference between the two smooth defects is `O_a(delta+1/(LT))`. A pointwise annulus estimate is unnecessary. The endpoint error is absorbed into `O_a(delta)` for `T>=1`. The same argument works for every fixed a, with constants depending on a.

Applying this formula separately to both members of an equal-energy pair, then subtracting, gives the claimed criterion. Since `E/(2L) -> 1/(4 pi)` and the scaled tail averages remain bounded, the equality of the two double limsups is justified. No convergence of a solution's individual speed or tail average is needed.

## Independent checks of constants

With `d=(r-r',z-z')`, `p=sqrt(rr')`, and the physical velocity signs stated in the draft, F1 symmetrization gives

`(1/(4 pi)) double-integral (F1(s)/p) [(f_r/r-f'_r/r') d_z - (f_z/r-f'_z/r') d_r] w w'`.

For `f=sqrt(r)(z-X)` on the core, the bracket is `(d_z^2+d_r^2)/2` to leading order. Since `s^2 F1(s)->1`, the contribution is `1/(8 pi)+o(1)` regardless of the core's pair-angle distribution. The source asymptotics give `F2(s)-F(s^2)/2 -> 1/2`, so the stated F2 contribution `R^(-3/2) E/2 + 1/(4 pi)+o(1)` is consistent.

The denominator has expansion `D=1-P_chi+sqrt(R)-R^2+o(1/L)`. Both `R^(-3/2)` and `1+sqrt(R)-R^2` equal `1-3(R-1)/2+O(L^-2)`, cancelling the potentially order-one radial displacement times E. The net constant is `1/(8 pi)+1/(4 pi)=3/(8 pi)`.

For the axial impulse moment, `f=r^2 z` gives the F1 leading core term `(2-3A)/(4 pi)`, while F2 gives `E/2+1/(4 pi)+o(1)`. This verifies the displayed formula `J'=E/2+3(1-A)/(4 pi)+o(1)`. In the localized cross moment, the core F1 contribution is `(1-2A)/(4 pi)`, and the leading F2 contribution is cancelled by the time derivative of the tracked test. With bounded cross moment and uniform `X'=E/2+O(1)`, this is consistent with the claimed time-averaged `A=1/2+o(1)` and `J` drift.

## Kernel and localization checks

The proof of the three bounds in (4) is more than a direct application of GJZ Lemma 2.8. The split

`log_+(p/|d|) <= L + log_+ p + log_+(epsilon/|d|)`

uses the weighted tail bound twice for the first two terms of the tail-tail integral. The last term is bounded by integrating the transported pointwise estimate `w(y)<=C r' epsilon^-2` on `|x-y|<epsilon`, giving `C(1+r^2)` uniformly even near the axis. Integration against the weighted tail then gives the remaining `O(1/L)`. This explains why the tail-tail bound improves on the immediate `O(1)` obtained by applying the general potential estimate with only one tail weight. For core/far-tail pairs, the `|d|>delta/4` split yields the claimed `O((1+log L)/L)` with global weighted moments.

The F1 error estimate must retain the factor `p` after using `|s^2 F1(s)|<=C`. The draft's bound `p(r+r') <= C(r^2+r'^2)` then makes pairs meeting the tail integrable using both unit moments and the weighted tail. This avoids assuming bounded radial support at long times. For the localized cross moment, its support lies near `r=1`, so dividing its spatial derivatives by r is harmless.

The implicit definition of X uses a positive derivative near the concentration ball, while its global monotonicity gives a unique zero. The concentration center itself need not depend continuously on time, and no differentiation of it is required. The initial data are smooth and compactly supported, which supports differentiating the moment equations on finite intervals. For the unbounded test `r^2 z`, the draft correctly invokes a cutoff beyond transported support on each finite time interval. A reader may appreciate an explicit sentence that compactness of transported support follows from continuity of the flow map on the initial compact support over each finite interval.

## Remaining verification boundaries

1. The draft states several `O(delta)` estimates after kernel splitting. A full publication proof should retain an explicit line showing which interaction region produces each term, especially `sqrt(epsilon)L`, `delta/L * L`, and `(1+log L)/L`, and state that the profile-dependent constants are fixed as epsilon varies.
2. State explicitly that the lower median lies within the concentration ball's axial projection because that ball contains more than half the total circulation. This also covers a non-unique median interval.
3. For the localized virial, state that `A` is the full-product pair average as in the draft, and that replacing it by the core-pair expression costs `O(1/L)`. Its diagonal is product-measure null for the smooth solutions.
4. Confirm the normalization `E=K/pi` against the physical velocity and energy formula in the final presentation. The constants in this review use that normalization.

These are requests for explicit justification, not identified fatal gaps. This audit is not an independent formal proof of every regularity and weighted-integrability assertion, and it does not resolve whether equal-energy pairs have matching exterior impulses at order `1/L`.

## Review of `submission/rearrangement.md`

The derivation of the deficit bound is internally consistent with the preceding drift theorem. I found no definite error in the coefficients or the stated equal-energy construction. This assessment is conditional on the drift theorem and the cited GJZ concentration estimate, and is not a complete independent proof of the full Euler regularity theory.

For the coordinates `u=(r^2-1)/(2 epsilon)`, `v=z/epsilon`, the Jacobian is `r/epsilon^2` and `f=epsilon^2 w/r`. Thus `f du dv=w dr dz`, and conservation of `w/r` along the Euler flow together with preservation of `r dr dz` makes the evolving f equimeasurable. The initially compact support maps into a fixed disk and the rearranged profile is also supported there. The standard Riesz rearrangement inequality applies to the nonnegative radial decreasing kernel `k=[log(5/|U|)]_+`, including by monotone approximation at the logarithmic singularity. Burchard, *A Short Course on Rearrangement Inequalities*, Theorem 2.10, states the required inequality for nonnegative measurable functions vanishing at infinity and a nonincreasing radial kernel tending to zero. I checked this theorem in the cited notes. Since initial and rearranged supports have pair distances below 5, equation (11), deficit nonnegativity and uniform initial deficit bounds follow. The author-hosted source is https://www.math.toronto.edu/almut/rearrange.pdf.

The core logarithm needs only a one-sided bound. Writing `b=mu(B)`,

`integral_(B x B) log(1/|U-U'|) <= H(f_0^*) + log(5)(1-b^2) = H(f_0^*)+O(1/L)`.

This remains valid even when the negative part of the core logarithmic integral has size O(L). Because `R>0`, multiplying this upper bound by `R=1+O(1/L)` costs only `O(1/L)`, using the uniform boundedness of `H(f_0^*)`. Replacing the pair coefficient `p` by R separately costs `O(sqrt(epsilon)(1+L))` after an absolute logarithm bound. These observations justify the potentially subtle core upper estimate.

The radial penalty and far-pair constants also check. With `m=integral sqrt(r) dmu` and conserved `M0=M2=1`,

`4(1-m) = integral (r^2+3-4 sqrt(r)) dmu`.

The factorization `r^2+3-4 sqrt(r)=(sqrt(r)-1)^2(r+2 sqrt(r)+3)` is exact. Using `1-m=O(1/L)` yields `(L+c)(1-m^2)=(L/2) integral (r^2+3-4 sqrt(r)) dmu+O(1/L)`. For `F_a x B` and its reversal, the two ordered pair contributions cost `2L integral_(F_a) sqrt(r) dmu+O_a(1/L)`, because the core sqrt(r) mass is `1+O(1/L)` and the far sqrt(r) mass is `O(1/L)`. Adding the nonnegative radial penalty restricted to F_a gives exactly `(L/2) integral_(F_a) (r^2+3) dmu`. This validates the displayed coefficient in (9). The calculation does not by itself establish optimality of that coefficient over actual Euler evolutions.

The deduction `P_a <= 2 D_epsilon/L + O_a(L^-2)` is valid since `r^2<=r^2+3`. Combining it with `E=L/(2 pi)+O(1)` and the one-sided smooth drift law gives the constant `D_epsilon/(2 pi)` in (10). Because both drift defects are nonnegative modulo the common vanishing error, the difference of two defects is bounded by their maximum, as claimed.

The nontranslation construction also checks. A centered radial profile has `integral u f=0`, so `M2=1` exactly for every epsilon. With b in a fixed compact subinterval of `(0,1/2)`, inverse-coordinate supports satisfy the physical epsilon-disk condition for sufficiently small epsilon and the amplitude constants are uniform. The scaling identity `H(f_{j,b})=H(f_j)-log b` has the stated sign. The two fixed bracketing intervals produce target residuals `H_0 +/- log 2`, while the initial energy remainder is uniformly `O(epsilon L)` there. Continuity in b and the intermediate value theorem therefore give exact equal energy, even without monotonicity of the finite-epsilon energy. Different radial shapes up to dilation remain different after an axial translation.

The final L1-continuity extension is sound under the explicitly retained uniform boundedness and support assumptions. It is helpful to display the estimate `|H(f)-H(g)| <= C ||f-g||_1` for such densities, since the logarithmic potential is uniformly bounded on their fixed support. The same applies to their rearrangements by L1 contraction.

The precise Burchard citation was checked against the cited notes. No independent literature search has been completed, so novelty and possible duplication remain unverified.
