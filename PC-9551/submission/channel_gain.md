# Sharp channel response and the missing spectral factor

Lellep, Linkmann and Morozov ([model, domain and Fig. 3](https://arxiv.org/abs/2312.08091)) use an sPTT stress linear in the conformation tensor in the momentum equation. Their dimensional comparison concerns two **midplane line spectra**. We ask what the instantaneous momentum equation alone forces for these observables. The underlying slit Green problem is classical, as in [Škultéty and Morozov, §3](https://arxiv.org/pdf/1905.03049), especially Eqs. (3.5)–(3.21). The result here is the sharp gain from symmetric trace-free stress to this line observable, including the optimization over unobserved spanwise modes, and its implication for the proposed two-power shift.

## Exact mode gain

Consider the Re = 0 no-slip Stokes subproblem in half-gap units, with walls at y = ±1 and periodic x,z. At each nonzero streamwise wavenumber the input space comprises all symmetric trace-free stresses square integrable in y. The norm optimum is over this full input space. Dynamic accessibility under the sPTT equation is a separate question. Put

    k = |kx| > 0,  l = kz,  q = hypot(k,l),  a = (1−β)/(β Wi),
    A = dev C = C − (tr C) I/3,     D w = (∇w + ∇wᵀ)/2.

All complex modes use the same Fourier normalization. A mode norm is the integral in y of the squared Frobenius norm, counting both off-diagonal entries. Define the unit-viscosity no-slip velocity w by a horizontal mode of unit streamwise force at y=0. In the divergence-free weak space its defining identity is

    ∫ ∇v : conjugate(∇w) dy = v_x(0).

Centre evaluation is bounded on H¹ in y. Integration against the momentum equation and the zero velocity trace at the walls give

    u_x(0) = −a ∫ A : conjugate(Dw) dy.

The symmetric gradient is trace-free. With the same complex Fourier normalization, integration by parts for the divergence-free, no-slip test mode gives 2‖Dw‖² = ‖∇w‖² = w_x(0). Consequently the optimal squared gain divided by a² is

    M(k,l) = ½ [(k/q)² L(q) + (l/q)² T(q)],
    T(q) = tanh(q)/(2q),
    L(q) = (sinh²(q) − q²) / [4q (sinh(q) cosh(q) − q)].

In fact |u_x(0)|² ≤ a² M ‖A‖², with equality for a multiple of Dw. For a real mode pair add the complex conjugate at reversed wavevector. A sufficiently large constant isotropic background ensures pointwise positive definiteness because Dw is piecewise bounded. Smooth, compactly supported approximations in y to the symmetric deviator attain the same supremum in the limit. This optimality is over kinematically admissible inputs to Stokes, without any assertion that the polymer dynamics realize the extremizer.

To derive T, resolve the streamwise force into horizontal components perpendicular and parallel to (kx,l). The perpendicular unit-response is sinh(q(1−|y|))/(2q cosh q), solving (−∂yy+q²)w = δ₀. For the parallel response write (w_parallel,w_y) = (ψ′,−iqψ). The clamped streamfunction has weak form

    ∫ [ψ″ conjugate(φ″) + 2q²ψ′ conjugate(φ′) + q⁴ψ conjugate(φ)] dy
       = conjugate(φ′(0)).

It is odd, with ψ(0)=0, ψ″(0+) = −1/2 and ψ(1)=ψ′(1)=0. On 0≤y≤1 the homogeneous biharmonic solution, with s=sinh q and c=cosh q, is

    ψ(y) = −sinh(qy)/[4(sc−q)] + s² y cosh(qy)/[4q(sc−q)] − y sinh(qy)/(4q).

Its derivative at zero gives L. The squared direction cosines account for projection of the force and observation of the streamwise component. No periodic wall-normal transform enters.

## Optimal line bound

Define E(k) as the sum of mean squared midplane streamwise coefficients over l, and D(k) as the same sum of mean squared wall-integrated deviatoric norms. Both may be time or ensemble averages. For allowed spanwise modes write M*(k)=max_l M(k,l). Then

    E(k) ≤ a² M*(k) D(k) ≤ a² D(k) / (3√6 k).

The first inequality is sharp by concentrating all power in a maximizing spanwise mode. Zero extension of no-slip divergence-free test velocities to the whole line increases the available test space. The corresponding evaluation norms satisfy T ≤ 1/(2q) and L ≤ 1/(4q), also obtained by increasing the wall distance in the explicit solutions. Hence M ≤ (2−k²/q²)/(8q). For t=q/k≥1 the function (2/t−1/t³)/8 attains its unique maximum 1/(3√6) at t=√(3/2). The bound is asymptotically sharp even with fixed periods, by choosing l nearest k/√2 as k grows. The homogeneous three-dimensional projector rule for a single Fourier vector does not give this line gain. Here the input is a wall-integrated power and the output is evaluated at one wall-normal location.

In particular a k⁻⁴ velocity line requires at least 3√6 k E(k)/a² of wall-integrated deviatoric power. A k⁻³ envelope can suffice kinematically. An exact factorization, for nonzero denominators, is

    k² E(k)/(a² S_c(k)) = [k M*(k)] η(k) [k D(k)/S_c(k)],
    η = E/(a² M* D) ∈ [0,1].

Here S_c is the midplane trace spectrum. The projected fraction η reflects both alignment with Dw and the spanwise distribution. A constant two-power shift requires the product on the right to stay constant. Positivity and the Stokes equation alone impose no such relation. In particular the earlier same-trace construction in [solution.md](solution.md) varies E while an isotropic Fourier perturbation can vary S_c without changing E.

## Direct connection to the nonlinear equation

Write the sPTT upper-convected stretching term as (∂_j u_i)C_jk + C_ij(∂_j u_k) in components i,k. Let N be the deviator of this term minus advection and minus ε (tr C−3) C/Wi, all formed **before** taking the horizontal Fourier mode. With P(F)=∫F:conjugate(Dw)dy and b=P(A), the projected evolution is exactly

    ∂t b = P(N) + κ P(∂yy A) − (1/Wi + κ q²)b.

For a regular stationary solution with finite moments, the real part of its product with conjugate(b), averaged, gives

    (1/Wi + κ q²) ⟨|b|²⟩ = Re ⟨conjugate(b) [P(N) + κ P(∂yy A)]⟩.

Thus an observable-specific stress budget can be tested by saving the projected advection, stretching, nonlinear relaxation and wall-normal diffusion along with b. The latter diffusion has deliberately not been integrated by parts across the point-force singularity. The different contributions and the selection of a stationary exponent are unknown without fields. At finite Reynolds number the instantaneous response acquires the extra term −(Re/β)∫ (∂t u+u·∇u)^hat · conjugate(w) dy. The theorem applies to the Stokes component at finite Re.

## Check on the source domain and curves

For Lx=Lz=10, enumerate l=2πm/10, m≥0. The search stops once 1/(4q) falls below the incumbent, bounding every subsequent mode. On the nine streamwise indices n=4,…,12 in the original 2≤k≤8 fit window, the respective maximizing m are 3,4,4,5,6,6,7,8,8. The dimensionless kM* lies between 0.1321935 and 0.1360774, a spread factor below 1.030. A separate Legendre Ritz solve recovers all maximizing indices for n=1,…,15. It uses even transverse velocity and odd streamfunction, doubling the integrals on [0,1] with the appropriate essential wall and centre conditions. Orders 8, 14 and 22 are recorded in [gain.txt](../verification/gain.txt).

The paper uses Re=0.01 and vertically shifts plotted curves. Pair each Fig. 3 mean vertex to the nearest Fourier index in both panels. Use only **within-Wi shape** of Q = k² E/S_c, invariant to arbitrary per-curve multiplicative shifts. For any constant approximation the smallest possible maximum multiplicative error factor is √(max Q/min Q), achieved at the geometric midrange. The table uses exact grid abscissae and digitized ordinates.

| Wi | slope of log Q on log k | max Q/min Q | best factor |
|---:|---:|---:|---:|
|150|0.0434|1.1584|1.0763|
|120|−0.0620|1.1835|1.0879|
|100|0.2351|1.3487|1.1613|
|95|0.2681|1.3773|1.1736|
|90|0.3343|1.4981|1.2240|
|85|0.7969|2.4228|1.5565|
|80|0.8110|2.4500|1.5653|

Even if one assigned the entire response to Stokes, the shape of the optimal wall gain alone could account for at most a 1.030-fold spread. The residual product η k D/S_c would need at least a 2.35-fold spread at both Wi 80 and 85. With actual inertia, the measured Q constrains a combination including the acceleration correction. For four additional windows the best constant factor stays larger at 80 and 85 than at 120 and 150. This comparison describes plotted means. The temporal covariance and inertial correction are unavailable, so it is neither a statistical rejection nor a determination of a particular nonlinear production term.

Run from the project root with Python 3.10+ and NumPy.

    python3 -B scripts/channel_gain.py > results/channel_gain.json
    OPENBLAS_NUM_THREADS=1 python3 -B verification/check_gain.py

The first program uses elementary hyperbolic functions. The second computes the dual norms from the two variational problems and re-pairs the plots by vertex index, checking all 35 window/curve combinations independently.
