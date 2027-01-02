# Diagonal unitary minimal models and squared recoupling coefficients

This note adds a genuine single-minimal-model infinite family and an all-label conditional reduction. It preserves the independent six-channel product result in `proof.md`. The conditional statement isolates the normalization identification that remains to be checked before claiming a theorem for all A-series primaries.

## Unconditional three-channel family

For each k ≥ 6, take the diagonal unitary model M(k−1,k) and its primary (1,3). Its self-fusion has the three channels (1,1), (1,3), (1,5). Their conformal weights are 0, 1−2/k, 4−6/k. The physically normalized real orthogonal crossing matrix is the one in Govindarajan et al., §5.1, including its resonant k=6 case. As shown directly in `proof.md`, all nine squared entries lie in Q(ζ_k). Its local core exponents are those weights shifted by −4(1−2/k)/3. Their common reduced denominator N obeys k | 2N because the difference 1−2/k occurs. Therefore all nine squares lie in Q(ζ_(2N)). This is a statement about a single Virasoro minimal model. The 3×3 matrix itself is already in the cited paper; the exponent-field inclusion is the additional claim here.

The three weights are distinct, and the BPZ equation supplies three nonzero physical blocks, including at resonance as discussed in the cited source. The distinct leading powers give the same Wronskian argument as `proof.md`, so the scalar equation has precisely these three local exponents, with any additional singularities apparent.

## An exact 6j arithmetic lemma

Let L ≥ 3, 0 ≤ m ≤ L−2, n=min(m,L−2−m), and 0 ≤ a,b ≤ n. Let q be an indeterminate and [j]=(q^j−q^(−j))/(q−q^(−1)), with [j]!=∏_(v=1)^j [v]. Define

    D_a = [m−a]! [a]!² / [m+a+1]!,
    S_ab = ∑_z (−1)^z [z+1]! /
      ([z−m−a]!² [z−m−b]!² [2m−z]! [m+a+b−z]!²),
    R_ab = [2a+1][2b+1] D_a² D_b² S_ab²,

where z ranges from max(m+a,m+b) to min(2m,m+a+b). These are the squares of the standard equal-external-spin quantum 6j recoupling coefficients, including the quantum-dimension prefactors. This formula is an explicit algebraic definition here, independent of any CFT identification. For q a primitive 2L-th root, all its denominators are nonzero: the factorial arguments in denominators are below L. Numerator factorials can contain [L] and are evaluated as zero.

**Lemma.** Every R_ab lies in Q(q²) as a rational function before specialization. Thus it lies in Q(ζ_L) after q=exp(πiu/L), with gcd(u,L)=1, provided the stated nonzero denominators hold.

Proof. Put t=q². Each [v]!=q^(−v(v−1)/2) times a polynomial in t. Each summand of S_ab is q^E times a rational function of t, where

    E = −d(z+1)+2d(z−m−a)+2d(z−m−b)
        +d(2m−z)+2d(m+a+b−z),   d(v)=v(v−1)/2.

The difference E(z+1)−E(z)=2(−2a−2b−4m+3z+1) is even. Therefore S_ab belongs to q^e Q(t) for a fixed integer e and S_ab² lies in Q(t). Similarly D_a² and D_b² lie in Q(t), since each D is q to an integer power times a rational function of t. Finally [2a+1] and [2b+1] are Laurent polynomials in t. Their product proves the lemma. Specialization is legitimate because every denominator factorial index is < L and gcd(u,L)=1. The exponent and parity argument does not rely on a finite enumeration. □

The exact script `minimal_check.py` independently evaluates the Racah sum in cyclotomic quotient rings at q=exp(πi/L), checks squared row sums and, for even L, the q→−q invariance. For odd L the two cyclotomic fields Q(ζ_2L) and Q(ζ_L) coincide. These are finite consistency checks, not a derivation of the CFT crossing matrix.

## General exponent divisibility

For the unitary model M(k−1,k), k ≥ 4, take a Kac representative (r,s), 1 ≤ r ≤ k−2 and 1 ≤ s ≤ k−1. Its self-fusion labels may be written (2a+1,2b+1), with

    0 ≤ a ≤ A=min(r−1,k−2−r),
    0 ≤ b ≤ B=min(s−1,k−1−s).

The common core shift is −4h_(r,s)/3 and the channel weights are

    h_(2a+1,2b+1) = (a−b)² + a(a+1)/(k−1) − b(b+1)/k.

Let N be the least common denominator of the core exponents of all physical channels. If A≥1, the difference between (a,b)=(1,0) and (0,0) is 1+2/(k−1), giving k−1 | 2N. If B≥1, the difference for (0,1) is 1−2/k, giving k | 2N. Therefore the compositum of the relevant Q(ζ_(k−1)) and Q(ζ_k) factors is contained in Q(ζ_(2N)). When A=0 or B=0 the corresponding recoupling matrix is 1×1 and has square 1. These divisibilities do not require all channel weights to be distinct.

The labels above are distinct after the Kac identification: one of k−1 and k is odd, so the reflection changes the parity of at least one of the two odd channel labels. Equal conformal weights of different Kac representatives would imply equality up to the same reflection, since k and k−1 are coprime. Thus the displayed channel weights are distinct. These observations and the existence of the physical channel blocks allow the Wronskian construction described in `proof.md` whenever all indicated OPE coefficients are nonzero.

## Precise conditional all-label statement

Assume for each (r,s) that every allowed self-fusion channel occurs with nonzero physical OPE coefficient, and that its physical orthogonal crossing entries squared equal, up to a rational sign, products of the R_ab above for L=k−1, m=r−1 and L=k, m=s−1, evaluated respectively at q=exp(πik/(k−1)) and q=exp(πi(k−1)/k). Then the squared crossing entries belong to Q(ζ_(2N)) for every diagonal unitary A-series self-four-point function. This follows immediately from the lemma and the divisibility argument. The sign allowance accounts for the real physical normalization when a Galois-conjugated 6j expression is negative before taking its physical square.

The physical crossing identification and nonvanishing of every diagonal OPE coefficient remain to be established for an unconditional all-label claim. The finite arithmetic checks do not establish these CFT assumptions.

A separate submission, [#18480](https://github.com/OpenRSI-Foundation/physics-commons/issues/18480), claims a negative answer to the general rational-CFT question via a seven-channel orbifold construction. It explicitly leaves the Virasoro minimal-model restriction open. The present note does not address whether #18480 is correct beyond reporting its stated scope.
