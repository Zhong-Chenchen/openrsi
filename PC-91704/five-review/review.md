# Review of the five-site strengthening

The argument for a fixed three-site core under F(n) = o(n/log log n) survives the checks below, conditional on the clock and fluid-limit arguments in §§1 and 4 of the pinned #18611 manuscript. I found no counterexample to the proposed endpoint selection. The conclusion is conditional and does not establish that any five-site interval satisfies the hypothesis.

The same reasoning gives the central limiting fractions 1/4, 1/2, 1/4 if the odd-site share converges to 1/2. Under the weaker hypothesis, the asserted O(n/(log n)^b) central leakage rate in #18611 does not follow from the estimate below. In either endpoint case the selected triple has o(n) leakage, but no o(n/log log n) leakage rate follows here, so the theorem in PC-91704/submission/proof.md cannot be invoked to strengthen its profile without another argument.

## Max-clock step

Write H_i = W(L(i)), R = Y_(3,2) - Y_(-1,0), S = Y_(-3,-2) - Y_(1,0), and Q = max(0,R,S). There is a finite path-dependent constant E such that |H_2-H_0-R| and |H_(-2)-H_0-S| are at most E for all times. The initial local-time offsets and the two bounded outgoing clock martingales are included in E.

If Q increases on a transition, that transition is either 3 to 2 or -3 to -2, and its increase is bounded by the corresponding inverse-weight increment. If it is 3 to 2, the new value of R equals Q. Therefore H_2 >= H_0-E and H_2 >= H_(-2)-2E at the new time. The reflected statement holds for -3 to -2. Although Q can also decrease, its value is bounded by its initial value plus its total positive increments.

Since F=o(n), parity makes max(L(-2),L(0),L(2)) >= n/6-o(n). The fixed E clock gap and the constant-ratio regular-variation estimate for W force the exterior site at every sufficiently late positive-Q increment to have local time at least c n, for any fixed c<1/6. Its pre-arrival local time has the same lower bound after reducing c. Charge each 3 to 2 or -3 to -2 step to the immediately preceding visit outside [-2,2]. The weighted excursion estimate in PC-91704/submission/proof.md then gives total positive Q increments o(ell(n)), including the one-step shift. Thus Q=o(ell(n)), and both H_2-H_0 and H_(-2)-H_0 are at most o(ell(n)).

If L(0) were at most (1/6-epsilon)n along a subsequence, one exterior local time would be at least n/6-o(n). The corresponding W difference would be at least a positive constant times ell(n), a contradiction. Consequently liminf L(0)/n >= 1/6. This establishes the hypothesis needed in the fluid-limit analysis in §4 without a preliminary positive limsup argument.

## Contraction and weighted summation

Fix eta>0 on an interval with A,B>=eta times the current time. The fluid-limit result of §4 gives C+D=o(n) uniformly at sufficiently late such times, and gives a uniform positive lower bound c_eta ell(u) on the Y_(-1,0) gain over a full doubling. Choose b>0 and kappa in (1/2,1) so that e^(-b) log(2 kappa) exceeds log 2-c_eta by a positive margin, with any required slack in c_eta.

In the final-segment proof let C_end=C_(2u), and suppose C_end >= max(K F(2u),u/(log u)^b) and C_end>2 kappa C_u. From the first time C reaches approximately C_end/(2 kappa), every adverse arrival has pre-arrival local time at least a fixed multiple of C_end. Thus the adverse inverse-weight sum is at most

    O(F(2u) ell(C_end)/C_end) = O(ell(u)/K).

The O constant includes the fixed kappa and one-step rounding. Choose the fixed K large enough relative to the strict margin, uniformly over late doublings. This gives

    C_(2u)/(2u) <= kappa C_u/u + O(F(2u)/u + (log u)^(-b)),

and the reflected inequality. The analogous final-partial-block argument uses J>2 with e^(-b) log J>log 2, and gives C_v <= J C_u + O(F(2u)+u/(log u)^b) for u<=v<=2u. The gain of Y_(2,1) is bounded by O(ell(u)[C_u/u+F(2u)/u+(log u)^(-b)]) because A>=eta u. Repeat symmetrically.

For iteration, set e_j=F(2u_j)/u_j+(log u_j)^(-b), u_j=2^j s. The total weighted forcing satisfies sum_j ell(u_j)e_j=o(ell(t)), uniformly as s tends to infinity. For F this is the dyadic block estimate behind (5) in PC-91704/submission/proof.md, applied also to an endpoint partial block. The other term is handled as in (4) of #18611. When summing the geometric convolution, use Potter bounds for slowly varying ell to control ell(u_j)/ell(u_i) by a fixed multiple of rho^(j-i), with rho>1 chosen so kappa rho<1. The initial term costs O(ell(t)(C_s+D_s)/s), which is o(ell(t)) by §4. Include the bounded errors from the exchanged outgoing clocks. This yields the uniform §5 oscillation bound (10).

## Endpoint selection

Let r=A/(A+B). Its increments tend to zero because A+B=n/2+o(n). If its liminf and limsup differ, choose two distinct levels strictly inside their interval and on the same side of 1/2, and choose traversals from the level nearer 1/2 to the other one. Both odd sites are macroscopic throughout these traversals, including small overshoots. The absolute value of W(A)-W(B) increases by a fixed positive multiple of ell(t), in conflict with (10), regardless of whether a limiting endpoint equals 0 or 1. Hence r converges.

For an interior limit, apply (10) on intervals with a fixed sufficiently late start and send the end to infinity, then send the start to infinity. This forces the limit to be 1/2. Section 4 gives m/n->1/2 and C,D=o(n), and parity gives A/n,B/n->1/4. If r->1, B=o(n) and counting arrivals at -2 gives D<=B+F+O(1)=o(n), so [0,2] is a fixed core. If r->0, use the reflected core [-2,0]. The choice depends on the limiting path and is fixed in time.

## Check of the proposed bare F=o(n) refinement

The proposed local estimate in §5 is valid with a uniform bounded outgoing-clock martingale error. On [u,v] with v<=2u and A>=eta u, put E=L_v(3). Edge crossing balance and exchange at 2 yield

    N_(3,2)[u,v] <= 1 + w(E) (N_(2,1)[u,v]/w(A_u) + O(1))
                     <= 1 + w(E) (O(C_v/w(eta u)) + O(1)).

Here N_(2,1)<=C_v+O(1). If F=o(n), then E=o(u), w(E)/w(eta u)=o(1), and w(E)=o(u/ell(u)). If C_v>=u/(log u)^b, this shows N_(3,2)=o(C_v). On the final segment where C is bounded below by a fixed multiple of C_v, its inverse-weight cost is therefore o(ell(u)). This does recover the full and partial §5 contractions with O((log u)^(-b)) forcing on intervals with both odd sites macroscopic, without the F rate. The reflected estimate is identical.

For a §3 crossing interval with m,C both at least c times the terminal scale, the same edge exchange gives N_(3,2)=o(t), because N_(2,1)<=O(t), w(m)>=w(ct), and L_t(3)=o(t). Since C is at least ct throughout, the adverse inverse-weight cost is o(ell(t)). This does not by itself handle times when m is sublinear, and does not establish the bare-F theorem without that remaining step.

## Finite check

`check.py` enumerates all nearest-neighbor paths of length at most 13 from five starting locations relative to the center, with exact rational clocks and the monotone diagnostic weight w(k)=k+1. It verifies the positive-increment edge selection, the increment bound, and the winner's bounded clock gap, and counts decreases of Q. Its output is in `check_output.txt`. This finite algebraic check does not verify the probability-one martingale estimates, regular variation at the problem's weight, or the infinite-time result.

## Addendum — audit of the revised five.md

I checked §§1–3 and §5 of `PC-91704/submission/five.md`, including the variable center-ratio contraction. The argument needs the following correction in the proof of §2 summation. I found no need for a quantitative rate on the five-site exterior count in these sections.

**Incorrect iteration as written.** Equation (5) contracts U/P. It does not directly imply a one-step contraction of U/u with the same kappa, since P_(2u)/(2P_u) can exceed one. The claimed bound on U_(u_i)/u_i is nevertheless valid up to a fixed multiplicative constant after iterating the correct quantity. Set z_i=U_(u_i)/P_(u_i) and e_i=(log u_i)^(-b). Equation (5) gives z_(i+1)<=kappa z_i+O(e_i). Since eta u_i<=P_(u_i)<=2u_i+O(1),

    U_(u_i)/u_i <= O(kappa^i U_s/s)
                   + O(sum_(h<i) kappa^(i-1-h) (log u_h)^(-b)).

The convolution is O((log u_i)^(-b)) uniformly for late s, by splitting the sum at i/2 and using geometric decay. The subsequent dyadic weighted sum and the conclusion (8), including (9), then follow as stated. In particular this correction preserves the variable center-ratio argument and does not assume P_(2u)/(2P_u)<=1.

**Event-equivalence wording.** The sentence claiming agreement of the existence events “for a fixed five-site interval and for a fixed three-site set” can be read as asserting equivalence for any independently prescribed five-site interval and three-site set. The proof establishes that, for each fixed five-site interval, its concentration event equals the union of the concentration events of the three consecutive triples it contains, up to a null event. After taking the countable union over locations, existence of a concentrated five-site interval is equivalent to existence of a concentrated three-site set. An arbitrary disconnected three-site set is handled by the isolated-site counting argument in §5.

The §2 return estimate uses L(j+3)=o(k) uniformly at late times, regular variation and monotonicity to get w(L(j+3))=o(w(u)). The additive martingale error in (7), after multiplication by w(L(j+3)), is o(U_v) whenever U_v>=u/(log u)^b because w(u)=o(u/(log u)^b). No rate for the outside count enters this estimate. In the full-doubling contradiction, the inequality involving r=P_(2u)/P_u is uniform on the compact interval [r_0,r_1], and the strict margin allows the o(ell(u)) adverse contribution to be absorbed.

In §3, the first ratio crossing bounds m below by a positive multiple of time. For the winning side C/m>K also bounds C below, and C<=A+F+O(1) then bounds A below using F=o(n). Conditional transition probabilities yield positive gains of m and A over full doublings. Thus §2 applies with (Q,P,R,U,V)=(m,A,C,L(3),L(4)); U_s/s=o(1) and V=o(k) follow from F=o(k). The gain of Y_(3,2) is o(ell(t)). No estimate of the form F=O(n/(log n)^a) is used.

The selection argument covers limiting odd-site shares 0, 1/2 and 1, including oscillations whose liminf or limsup is an endpoint. In §5, applying the simultaneous fixed-center statements to the random selected triple is justified by countability. Its middle site has density 1/2 by parity, so §3 applies to the shifted five-site window. In an endpoint case the remaining adjacent pair has equal limiting shares 1/2 by parity. This audit treats the vanishing-center proof in §4 as an input to §5.
