# A quantitative local uniqueness neighborhood in dimension 11

Let ζ = exp(2πi/11), and let E be the coordinate basis and F = B₀ the normalized Fourier basis with entries ζˣʲ/√11. Let Bₐ consist of the columns vₐ,ᵦ with components ζ^(ax²+bx)/√11, for a,b ∈ F₁₁.

## Result

Suppose an ordered complete family of twelve mutually unbiased orthonormal bases admits a single common unitary, basis and vector permutations, and individual phases so that its first two bases are E and H and the following hold.

1. H has entries ζˣʲ exp(iRₓⱼ)/√11 where R is real, R₀ⱼ = Rₓ₀ = 0, and ||R||F < 1/122.
2. For every a = 1,...,7 and b = 0,...,10, its designated ray has a representative with x-th coordinate ζ^(ax²+bx) exp(itₓ)/√11, where t is real, Σₓtₓ = 0 and ||t||₂ < 1/11.

Then H = F and every designated ray equals vₐ,ᵦ. The three remaining bases are B₈, B₉ and B₁₀, in some order. Thus the family is equivalent to the standard complete family. These are explicit bounds on dephased phase coordinates after a common alignment, not a claimed ambient operator-norm radius. The phase condition involves 77 rays in seven bases. The final three bases have no proximity requirement. The theorem is valid for arbitrary real phases, subject to the stated numerical bounds.

The standard family meets the hypotheses with R = 0 and t = 0. The intermediate rigidity conclusion also applies to any collection of individually designated rays satisfying the same hypotheses and unbiased to E and H.

## Proof of the Fourier step

Write p=11, s=sin(π/p), and ||R|| for the Frobenius norm. For x≠y, row orthogonality of H says

    0 = Σⱼ ζ^((x−y)j) exp(i(Rₓⱼ−Rᵧⱼ)) = Lₓᵧ + Eₓᵧ,
    Lₓᵧ = i Σⱼ ζ^((x−y)j)(Rₓⱼ−Rᵧⱼ).

The zeroth-order sum vanishes. Write the unitary discrete Fourier transform across j as r̂ₓ,ₖ = p^(-1/2) Σⱼ ζ^(kj)Rₓⱼ. For every k≠0, the cycle with edges x to x−k has spectral gap 4s², because p is prime and k generates Fₚ. Further, r̂₀,ₖ = 0, so Cauchy's inequality gives Σₓ|r̂ₓ,ₖ−meanₓ r̂ₓ,ₖ|² ≥ (1/p)Σₓ|r̂ₓ,ₖ|². Parseval and Rₓ₀=0 imply

    Σₓ≠ᵧ |Lₓᵧ|²
      = p Σₖ≠₀ Σₓ |r̂ₓ,ₖ−r̂ₓ₋ₖ,ₖ|²
      ≥ 4s² Σₖ≠₀ Σₓ |r̂ₓ,ₖ|²
      = 4s² Σₓⱼ (Rₓⱼ−meanⱼ Rₓⱼ)²
      ≥ (4s²/p) ||R||².

The final inequality uses Rₓ₀ = 0. Consequently ||L||₂ ≥ (2s/√p)||R||. For the nonlinear term, |exp(iu)−1−iu| ≤ u²/2 yields

    ||E||₂ ≤ Σₓ≠ᵧ |Eₓᵧ|
       ≤ (1/2)Σₓ,ᵧ,ⱼ(Rₓⱼ−Rᵧⱼ)² ≤ p ||R||².

If R≠0 then p||R|| ≥ 2s/√p. But 1/122 < 2sin(π/11)/(11√11), so the assumed bound forces R=0. The inequality follows without decimals from sin(π/11) > 2/11 and √11 < 4. This also explains why both the first row and first column are fixed.

## Proof for each remaining ray

Fix a∈F₁₁\{0} and b∈F₁₁, and let t be its designated phase vector. Unbiasedness to F makes every cyclic autocorrelation of its scaled coordinates vanish. Indeed, the inverse Fourier transform of the constant squared Fourier magnitudes gives, for k≠0,

    0 = Σₓ ζ^(2akx) exp(i(tₓ₊ₖ−tₓ)) = Mₖ + Nₖ,
    Mₖ = i Σₓ ζ^(2akx)(tₓ₊ₖ−tₓ).

A constant phase factor ζ^(ak²+bk) has been removed. Since k ↦ 2ak permutes the nonzero residues and Σtₓ=0, Parseval gives

    Σₖ≠₀ |Mₖ|²
      = p Σₖ≠₀ |ζ^(−2ak²)−1|² |t̂₂ₐₖ|²
      ≥ 4p s² ||t||².

Again by the quadratic exponential remainder,

    ||N||₂ ≤ (1/2)Σₖ,ₓ(tₓ₊ₖ−tₓ)² = p ||t||².

If t≠0, the equation M+N=0 implies ||t|| ≥ 2s/√p. Yet 1/11 < 2sin(π/11)/√11, since sin(π/11)>2/11 and √11<4. Therefore t=0. Apply this to all 77 designated rays. The family now contains E, F, B₁,...,B₇. Nietert, Szilágyi and Weiner, Corollary 1, says a completable set of d+1−k MUBs has a unique completion whenever k≤√d. Here d=11 and k=3, so the remaining three bases coincide with B₈, B₉ and B₁₀ up to order and ray phases. ∎

## Baseline and scope

The standard bases are mutually unbiased. For a≠0 the squared modulus of Σₓζ^(ax²+bx) is 11, because changing variables to u=x−y and v=x+y makes all u≠0 terms cancel. When a=0 and b≠0, the sum vanishes. Thus the starting family and all cross overlaps are established exactly, independently of floating-point calculations.

Prime Fourier matrices have zero defect and are already known to be isolated. The theorem supplies concrete phase-coordinate bounds for the whole standard eleven-dimensional family using elementary estimates. We have not established novelty of these numerical constants against every publication. The result does not classify families outside this neighborhood, and it does not settle PC-91696.

## Verification

The argument above proves the local phase bounds and invokes the cited completion theorem. `verify.py` supplements it with exact counts, modular ranks of the two linearized systems, deterministic numerical checks of their bounds, and negative controls. These checks do not certify the theorem on their own and are not an official problem checker. The script uses Python's standard library.
