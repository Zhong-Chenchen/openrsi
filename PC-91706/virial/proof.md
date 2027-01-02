# A virial identity for the mean speed of a confined vortex ring

This is a conditional result. It does not answer PC-91706 under its stated hypotheses. The additional assumption below controls the entire support for all positive times, whereas the concentration theorem of Guo, Jeong and Zhao (GJZ) controls almost all of a weighted mass and permits long filaments. In particular, neither the latter theorem nor the initial support condition implies our additional assumption.

## Statement

Use the definitions and normalization of GJZ (1.3), (1.4), and (2.1). Let a smooth nonnegative solution have M0=M2=1 and finite energy E. Let B(t) be its axial mean and Z(t) any axial median. Suppose that for every t≥0 its entire vorticity support lies in

    {|r-1| ≤ δ, |z-b(t)| ≤ δ},     0 < δ ≤ δ0,

for some function b(t), with δ0 a sufficiently small universal constant. No stationary-profile, velocity, or symmetry hypothesis is imposed. Then, with a universal C,

    |[Z(T)-Z(0)]/T - (E/2 + 3/(8π))|
       ≤ C δ(1+E) + C δ/T + C δ²/T.                    (1)

Consequently, for two PC-91706 families with identical energies, if each obeys the displayed full-support condition with δ=δ_ε and δ_ε |log ε|→0, then their required double-limsup is zero. This conclusion does not require either individual mean speed to converge. The standard initial support and amplitude hypotheses imply E=O(1+|log ε|). The result also holds if δ depends on the family, provided the larger radius has this decay.

## Exact symmetrized identities

Write x=(r,z), y=(r',z'), p=rr', d²=(r-r')²+(z-z')², s=d/√p, Δr=r-r', Δz=z-z'. The GJZ energy kernel and auxiliary kernels are

    F(s²) = ∫₀^π cos(a)/√(s²+2-2cos(a)) da,
    F1(s) = ∫₀^π cos(a)/(s²+2-2cos(a))^(3/2) da,
    F2(s) = ∫₀^π (1-cos(a))/(s²+2-2cos(a))^(3/2) da.

Set

    B = ∫ z w,     R = ∫ r w,
    C = ∫ (r-R)(z-B) w,
    A = ∬ (Δr)²/d² w(x)w(y) dxdy.

All integrals are over the half-plane, and the values on d=0 are irrelevant. With w=w(t), GJZ (2.1) gives the velocity kernels

    Kr(x,y) = Δz F1(s)/(2π r√p),
    Kz(x,y) = -Δr F1(s)/(2π r√p) + √p F2(s)/(2π r²).

The factor 1/r in the F1 term is essential. Symmetrizing the continuity equation yields exactly

    B' = ∬ b(x,y) w(x)w(y) dxdy,
    E  = ∬ e(x,y) w(x)w(y) dxdy,
    C' = ∬ c(x,y;R,B) w(x)w(y) dxdy,

where

    4π b = (Δr)² F1/(p√p) + √p (r⁻²+r'⁻²) F2,
    4π e = 2√p F,
    4π c = F1/√p {[(z-B)/r-(z'-B)/r'] Δz - R(Δr)²/p}
           + √p [(r-R)/r²+(r'-R)/r'²] F2.

Here F=F(s²). The formula for C' follows from differentiating the centered covariance, with the terms involving R' and B' vanishing because M0=1. Each displayed pair kernel is symmetric in x,y. For smooth compact initial data, these identities hold on each finite time interval; their weak form extends under the integrability needed to justify differentiation and symmetrization.

## Uniform remainder estimate

For 0<s≤s0, the standard GJZ small-s expansions give, uniformly,

    |F - [log(1/s)+log(8)-2]| ≤ C s²(1+log(1/s)),
    |F2 - [½ log(1/s)+(log(8)-1)/2]| ≤ C s²(1+log(1/s)),
    |s² F1-1| ≤ C s²(1+log(1/s)).

In particular, 2F2-F=1+O(s²(1+log(1/s))). The exact identity 2F2-F=s²F1 also follows directly from the integral definitions.

Under the displayed support condition, |R-1|≤δ, |z-B|≤2δ, d≤2√2δ, and r,r',√p=1+O(δ). Also

    |[(z-B)/r-(z'-B)/r'] Δz - (Δz)²| ≤ Cδ d²,
    |R/p-1| ≤ Cδ,
    |(r-R)/r²+(r'-R)/r'²| ≤ Cδ.

Substitution into the exact kernels gives the *pointwise*, uniform estimates

    |b-e/2 - [1+(Δr)²/d²]/(4π)| ≤ Cδ[1+log(1/d)],
    |c - [(Δz)²-(Δr)²]/(4πd²)| ≤ Cδ[1+log(1/d)].

Take δ0 small enough that d<1. The energy controls the remaining logarithmic integral. Indeed, F≥log(1/d)-C on the support, and √p is uniformly bounded above and below, so

    ∬ [1+log(1/d)] w(x)w(y) dxdy ≤ C(1+E).

Therefore, uniformly in t,

    B' = E/2 + (1+A)/(4π) + O(δ(1+E)),
    C' = (1-2A)/(4π) + O(δ(1+E)),
    B' + C'/2 = E/2 + 3/(8π) + O(δ(1+E)).       (2)

The first expression alone still contains a potentially order-one anisotropy. The covariance identity removes it without any assumption that the cross-section is symmetric or stationary. Because |r-R|≤2δ and |z-B|≤2δ, one has |C(t)|≤4δ². The mean and every median lie within the same axial interval, so |Z(t)-B(t)|≤2δ. Integrating (2) over [0,T], using conservation of E, and substituting these endpoint bounds proves (1).

For the prescribed initial data, rescale the initial disk by ε. The normalized rescaled density has support in the unit disk and a uniform L∞ bound. Its double logarithmic self-interaction is therefore uniformly bounded. The small-s energy expansion then gives E=(2π)⁻¹|log ε|+O(1), in particular the bound used above. The physical three-dimensional kinetic energy is K=πE, as checked in the existing submission. Thus equality of physical K is exactly equality of E.

## A spatial remainder identity with possible filaments

The exact pair formulas also yield, whenever the mean and covariance exist,

    B(T)-B(0) = (E/2+3/(8π))T - [C(T)-C(0)]/2 + ∫₀ᵀ D(t) dt,
    D(t) = ∬ [b(x,y)+c(x,y;R(t),B(t))/2-e(x,y)/2-3/(8π)] w(x,t)w(y,t) dxdy.

The constant is inside the double integral because M0=1. This identity imposes no support confinement, but D is not automatically small when a small amount of vorticity lies in a long filament or near the axis. In particular, controlling only the GJZ concentrated mass does not control this unbounded signed integrand, the covariance endpoint, or the difference between the median and the global mean. The identity gives a quantitative route to a filament-compatible theorem if those three contributions are controlled separately; it does not establish such control.

## Normalization check against a circular core

For the uniform probability density on a disk of radius ε centered at (1,0), the mean of log|x-y| is log ε-1/4. Thus E=(2π)⁻¹[log(8/ε)-7/4]+o(1), and the constant in (2) gives (4π)⁻¹[log(8/ε)-1/4]+o(1), the standard uniform-core Kelvin–Hicks constant. This check concerns the kernel expansion and normalization. It does not assert that a circular patch satisfies the all-time full-support assumption or remains stationary.

The independent deterministic angular quadrature in check.py tests 2F2-F=s²F1, its small-s limit, and the pointwise residual for asymmetric pairs. It is a numerical consistency check, not a proof or simulation of Euler dynamics.
