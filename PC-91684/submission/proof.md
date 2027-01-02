# An infinite family with six channels

For every integer k ≥ 6, consider the tensor product of the diagonal unitary minimal model M(k−1,k) with the Ising model, and the four-point function of X = (1,3) ⊗ σ. The diagonal modular invariant supplies a self-conjugate scalar primary. Its fusion square has exactly the six multiplicity-one channels (1,1), (1,3), (1,5), each tensored with 1 or ε. The conformal weights in the two factors are

    h_(1,3) = 1 − 2/k,     h_(1,5) = 4 − 6/k,
    h_σ = 1/16,             h_ε = 1/2.

The permitted fusion channels, the general 3×3 crossing matrix and the Ising two-channel matrix are stated in Govindarajan et al., §3.4 and §5.1. For k = 6 their §5.1 explicitly discusses the resonance and the three nonzero blocks. The general minimal-model fusion ranges and field identification are given in Cheng, Gannon and Lockhart, §8.1. The three selected labels are distinct under that identification. The tensor-product OPE coefficients are nonzero, and the product of the positive diagonal four-point pairings gives the positive channel pairing. The channel lines are the OPE lines.

## The scalar equation and its indicial roots

For these diagonal minimal-model fields the factor blocks are nonlogarithmic solutions of regular-singular BPZ equations. The product blocks solve the tensor-product regular-singular differential system. They have nonzero leading coefficients and the six distinct leading exponents

    ρ_ab = a + b − (4/3)(1/16 + 1 − 2/k),
    a ∈ {0, 1/2},    b ∈ {0, 1−2/k, 4−6/k}.

Indeed, for k ≥ 6 the six sums are strictly ordered as 0, 1/2, 1−2/k, 3/2−2/k, 4−6/k, 9/2−6/k. Distinct leading exponents imply linear independence. The six product blocks therefore form a basis of a rank-six differential module over C(z), and the Wronskian construction gives a scalar order-six equation with rational coefficients. Its additional finite singularities are apparent and regular, since all six solutions are analytic there. Regular-singular growth of the tensor system gives regularity at the original singularities, including infinity. At zero, the leading Wronskian is a nonzero Vandermonde in the distinct ρ_ab times z^(Σρ_ab−15). Consequently the scalar equation is Fuchsian at zero and its six indicial roots, counted with multiplicity, are precisely these exponents. Integer differences do not alter this argument, and no logarithmic basis is substituted for the physical OPE blocks.

## Field calculation

Set q = exp(πi/k), t = q² = ζ_k, and [n] = (q^n−q^(−n))/(q−q^(−1)). The cited normalized 3×3 matrix has entrywise squares

    [ 1/[3]²       1/[3]             [5]/[3]²          ]
    [ 1/[3]        [6]²/([3]²[4]²)  [2]²[5]/([4]²[3]) ]
    [ [5]/[3]²     [2]²[5]/([4]²[3]) [2]²/([3]²[4]²)  ].

All denominators are nonzero for k ≥ 6. For odd n, [n] is a Laurent polynomial in t. Also [2]² = t⁻¹(1+t)² and [6]/[4] = t⁻¹(1−t⁶)/(1−t⁴). Hence every square above lies in Q(ζ_k). The Ising normalized crossing matrix has every squared entry equal to 1/2. Orthonormal product bases give the Kronecker product of the two crossing matrices, so all 36 squares are in Q(ζ_k), and the product matrix is real orthogonal.

Let N be the least common multiple of the reduced denominators of all six ρ_ab. Their difference ρ_(0,1−2/k)−ρ_(0,0) is (k−2)/k. Thus k/gcd(k,2) divides N, and consequently k divides 2N. Therefore Q(ζ_k) is a subfield of Q(ζ_(2N)), proving the required field inclusion for every entry in this infinite family.

For example, k=6 gives h_X=35/48, N=36 and exponents (−35, −17, −11, 7, 73, 91)/36 in increasing order. The three-channel squared matrix is [[1/4,1/2,1/4],[1/2,0,1/2],[1/4,1/2,1/4]], and each block of the six-channel squared matrix is one half of it. This example includes integer-separated exponents and a vanishing crossing entry.

This proof uses the published minimal-model crossing formula. It gives a six-channel infinite family, not the conjecture for arbitrary CFTs or for all minimal-model primaries. The cited work already treated the three-channel factor and Ising factor; the tensor-product construction, physical six-block check and field-divisibility argument are the contribution recorded here. No claim of exhaustive novelty is made.
