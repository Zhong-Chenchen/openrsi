# Finite-volume regularity of the rotating Vicsek model

## Statement

Consider the continuous-time model on the square torus of side length L, with N finite and positive. In units of the interaction radius and the rotational-diffusion time, write

\[
 d r_i = v(\cos\theta_i,\sin\theta_i)\,dt,\quad
 d\theta_i = \left[\Omega+g\sum_{j\ne i} 1_{d_L(r_i,r_j)<1}\sin(\theta_j-\theta_i)\right]dt+\sqrt2\,dW_i.
\]

Here angles are modulo 2π, positions are modulo L, the W_i are independent, v>0, and g and Ω are finite real numbers. The minimum-image torus distance is d_L. The same conclusions hold for any bounded measurable torque F_i(z) multiplied by g, with an arbitrary fixed finite bound for each fixed N.

**Proposition.** For each finite N and L, this process has a unique invariant probability law π. There are constants C<∞ and γ>0, depending on all the parameters including N and L, such that the total variation distance between the time-t law from any initial state and π is at most C exp(−γt). For every bounded measurable observable A, π(A) is jointly real analytic in (g,Ω) at every finite real (g,Ω), with N,L,v fixed. The result includes the discontinuous metric cutoff above.

As an exact finite-system corollary, two initial conditions cannot generate distinct invariant laws at the same parameters and positive noise. The proposition does not decide whether a nonanalyticity or multiple infinite-volume stationary states occur after taking the fixed-density thermodynamic limit. The constants below can deteriorate extremely rapidly with N and L, so the theorem provides no practical simulation equilibration time.

Prior related work: accepted Physics Commons issue [#11302](https://github.com/OpenRSI-Foundation/physics-commons/issues/11302), PC-2092, already used bounded-drift Girsanov for weak well-posedness with a discontinuous ball kernel and gave an exact two-angle von Mises benchmark in a spatially homogeneous model. Accepted issue [#8929](https://github.com/OpenRSI-Foundation/physics-commons/issues/8929), PC-90714, previously established finite-volume results and an Ω(L) ordering time for a different, discrete-time Vicsek model from its specified disordered initial law. The present claimed extension is the finite-volume invariant-law and response analysis for the chiral continuous-time disk model, together with the specific worst-case mixing obstruction (5)–(6). These results were independently derived before this cross-problem comparison and have not been certified by an external reviewer.

## Reference process and positivity

Let Q be the law with g=Ω=0. The variables of distinct particles are independent. For one particle, the smooth vector fields are

\[
X_0=v(\cos\theta\,\partial_x+\sin\theta\,\partial_y),\qquad X_1=\sqrt2\,\partial_\theta.
\]

X₁, [X₁,X₀], and [X₁,[X₁,X₀]] span the three-dimensional tangent space everywhere. Hörmander's theorem gives a smooth transition density. To establish strict positivity for sufficiently large fixed time, it suffices to exhibit a control with a nonsingular endpoint map, using the standard density-positivity criterion discussed in Section 4 of Herzog and Mattingly, https://arxiv.org/pdf/1407.3858, and the manifold formulation in Léandre, https://www.idescat.cat/sort/sort291/29.1.2.leandre.pdf. The criterion is applied here to the smooth reference diffusion, not to the discontinuous interacting drift.

Choose T>L/v+3. Given arbitrary initial and final positions and headings, select a periodic displacement representative (Δx,Δy) with |Δx|+|Δy|≤L. Fix smooth ramps from the initial heading to 0, then between headings 0, π/2, π, 3π/2, and finally to a lift of the desired final heading. The total ramp duration is one; all angular derivatives can be made zero at their endpoints. Let d be the desired displacement minus the ramp displacement, and set a=dₓ/v, b=dᵧ/v, s=(T−1−|a|−|b|)/4. Since the ℓ¹ norm of the ramp displacement is at most √2 v, s>0. Dwell at the four axis headings for times s+max(a,0), s+max(b,0), s+max(−a,0), s+max(−b,0). These positive times sum to T−1 and produce exactly d. The resulting angle path has a square-integrable angular control even when the endpoint headings are arbitrary.

The endpoint derivative with respect to angular controls is onto. A smooth angular-path perturbation supported inside the 0 dwell moves the y endpoint to first order; one supported inside the π/2 dwell moves the x endpoint to first order; a third with nonzero final value changes the final heading. These are admissible Cameron–Martin perturbations because they start at zero and have square-integrable derivatives. Thus the deterministic Malliavin covariance is nonsingular. Léandre's introduction explicitly states the endpoint-submersion positivity criterion for smooth bounded vector fields with bounded derivatives. It applies to the Euclidean lift of the *free* process, whose sine and cosine drift is not polynomial; the relevant positive lift gives positivity on the torus. The main polynomial-drift results of Herzog–Mattingly are not being applied to the trigonometric drift. Hypoellipticity gives a jointly continuous torus kernel, and compactness gives a positive uniform minimum. Independence gives the same for the N-particle kernel: for some c=c(N,L,v,T)>0 and normalized Haar measure μ on the full state space,

\[
 Q_T(z,A)\ge c\,\mu(A) \quad \text{for all states }z\text{ and measurable }A.
\tag{1}
\]

The constants in this construction may be very small. The derivation requires v>0 and angular diffusion >0.

## Bounded drift and uniform total-variation contraction

Define F_i(z) as the alignment sum. It is measurable even with a sharp interaction disk and |F_i|≤N−1. Under Q, on any finite time interval, use the bounded adapted process

\[
 u_i(t)=\frac{\Omega+gF_i(Z_t)}{\sqrt2},\quad
 \sum_i u_i(t)^2\le B^2:=\frac N2(|\Omega|+|g|(N-1))^2.
\]

Novikov's condition holds. Changing measure using

\[
 Z_T=\exp\left(\sum_i\int_0^T u_i\,dW_i-\frac12\int_0^T\sum_i u_i^2\,dt\right)
\]

constructs the interacting weak solution. For any other weak solution, the inverse change of measure recovers the uniquely defined free diffusion, so uniqueness in law holds from every initial point, including on the discontinuity surface. Weak uniqueness and the multiplicative likelihood give a time-homogeneous Markov semigroup P_t. This is a weak-solution statement; it assumes neither strong pathwise uniqueness nor a smooth interacting transition kernel. Since the stochastic exponential with integrand −u has expectation one,

\[
 E_Q[Z_T^{-1}]
 =E_Q\!\left[\mathcal E\left(-\int u\,dW\right)_T e^{\int_0^T|u|^2dt}\right]
 \le e^{B^2T}.
\]

Write X_T for the terminal state, distinct from the likelihood Z_T. Cauchy–Schwarz on the event {X_T∈A} and (1) imply

\[
 P_T(z,A)\ge e^{-B^2T}Q_T(z,A)^2
 \ge e^{-B^2T}c^2\mu(A)^2.
\tag{2}
\]

For any pair of starting states and any measurable A, at least one of μ(A), μ(Aᶜ) is at least 1/2. Equation (2) applied to the corresponding event gives the Dobrushin bound

\[
 \sup_{z,z'}\|P_T(z,\cdot)-P_T(z',\cdot)\|_{TV}
 \le 1-\varepsilon,\qquad
 \varepsilon=\tfrac14 c^2 e^{-B^2T}>0,
\tag{3}
\]

where total variation is sup_A of the absolute probability difference. The space of probability measures is complete in this norm, so P_T has a unique fixed point π. Semigroup commutation makes πP_s a fixed point of P_T for every s≥0, hence πP_s=π. Iterating (3) proves uniform exponential convergence, with the arbitrary fractional remaining time contracted by a Markov kernel.

## Analyticity in coupling and rotation

For fixed N,L,v,T, regard F_i as a bounded functional of the reference path. The density Z_T is the exponential of a polynomial of degree two in (g,Ω), whose random linear coefficients are stochastic integrals with uniformly bounded quadratic variation; its quadratic coefficients are bounded. The exponential-martingale inequality gives the linear coefficients exponential moments of every real order, uniformly in the initial state. Dominated power-series differentiation on each compact complex parameter set therefore gives an entire operator-valued P_T(g,Ω), in total-variation operator norm. Its row mass is one for all complex parameters by applying the one-variable identity theorem successively to g and Ω.

At a real parameter pair, (3) makes I−P_T invertible on the Banach space of zero-mass finite signed measures. This remains true in a sufficiently small complex neighborhood by the Neumann-series perturbation lemma. Fix any probability λ and write

\[
 \pi=\lambda+\lambda(P_T-I)\,(I-P_T)^{-1}\big|_{\{\nu:\nu(1)=0\}}.
\tag{4}
\]

The right side is an analytic finite-measure-valued function there. Integrating any bounded measurable A against it proves joint real analyticity of π(A). There is no claim of a neighborhood or bound uniform in N.

The assumptions matter. With v=0, positions never move and arbitrary invariant position distributions remain possible. With no angular noise, even N=1, Ω=0 has infinitely many invariant laws, for example uniform x, fixed y, and fixed θ=0. The bracket computation alone would not prove positivity or irreducibility; it supplies smoothness only for the free reference process. The hard cutoff is handled by the bounded likelihood, not by differentiating the cutoff.

## Explicit finite-speed obstruction to uniform mixing

The following is an additional consequence for the disk model, not a statement from the cited physics paper. Let d_N(t)=sup_z ||P_t(z,·)−π_N||_TV, with the same total-variation convention as above. For a fixed initial z, put x₁(0)=x₀. Regardless of all torques and of the noise, the first particle obeys |dx₁/dt|≤v on the circle of circumference L. For 0≤t≤L/(2v), it therefore lies almost surely in the arc A_t={x: dist_L(x,x₀)≤vt}. Because the physical disk force is invariant under common spatial translations, uniqueness implies π_N is translation invariant; hence its x₁ marginal is uniform, and π_N(A_t)=2vt/L. Thus

\[
 d_N(t)\ge 1-\frac{2vt}{L},\qquad 0\le t\le\frac{L}{2v}.
\tag{5}
\]

In particular, for 0<η<1, the worst-case mixing time t_mix(η)=inf{t≥0: d_N(t)≤η} satisfies

\[
 t_{\rm mix}(\eta)\ge\frac{(1-\eta)L}{2v}
 =\frac{1-\eta}{2v}\sqrt{N/\rho}.
\tag{6}
\]

Even without translation invariance or an invariant law, start one particle at x₀=0 in one configuration and at x₀=L/2 in another. For t<L/(4v) the possible arcs for x₁ are disjoint, so their transition laws are mutually singular and the Dobrushin coefficient is **exactly one**. This also holds for arbitrary bounded measurable torque and proves that no fixed time block contracts total variation uniformly as N→∞ at fixed ρ. The bound concerns absolute positions and worst-case initial data; it does not establish slow relaxation of a translation-invariant morphology observable, metastability, or a phase transition.

## Quantitative parameter response and the thermodynamic limit

For the disk torque and fixed T satisfying the control construction, write ε_N for the explicit contraction bound (3), and let (a,b) be a direction in (Ω,g). The likelihood-ratio score at real parameters is

\[
 S_{a,b}=\frac1{\sqrt2}\sum_i\int_0^T (a+bF_i(X_t))\,dW_i^{P}(t),\qquad
 E[S_{a,b}^2]\le \frac{NT}{2}(|a|+|b|(N-1))^2.
\]

For any event, centering its indicator and using Cauchy–Schwarz bounds the total-variation norm of the directional derivative of a row of P_T by half the square root of this variance bound. Applying the zero-mass inverse in (4), whose norm is at most 1/ε_N, gives for fixed bounded A

\[
 |(a\partial_\Omega+b\partial_g)\pi_N(A)|
 \le \frac{\|A\|_\infty}{\varepsilon_N}
       \sqrt{\frac{NT}{2}}\bigl(|a|+|b|(N-1)\bigr).
\tag{7}
\]

This is rigorous but intentionally conservative; ε_N may be extremely small and depends on N, L, and the parameters. It is not a uniform susceptibility bound. More generally, let f_N(Ω)=π_N(A_N) for uniformly bounded, parameter-independent observables A_N. If f_N converge pointwise on an interval and their Ω derivatives are bounded uniformly in N there, then the limit is Lipschitz and cannot jump. Conversely, a jump in such a pointwise limit forces the finite-size derivative suprema in every neighborhood of that jump to diverge. This observation neither proves the thermodynamic limit exists nor rules out continuous critical behavior.

## Finite-square symmetry and polar order

For the disk force on a square torus, rotate every position and every heading by π/2. This is a well-defined torus isometry and preserves distances, the equations, and the angular noise law. By uniqueness, the stationary law is invariant under the same rotation. Consequently, with p=N⁻¹Σᵢexp(iθᵢ),

\[
 \pi_N(p)=i\,\pi_N(p)=0,
 \qquad \pi_N(|p|)\ \text{may be nonzero}.
\]

Likewise, stationary expectations of the (1,0) and (0,1) density structure factors agree. Thus finite-system vector polarization vanishes by symmetry even when its magnitude is large; this does not rule out symmetry breaking after a suitable infinite-volume limit. A square torus has the stated fourfold symmetry, not arbitrary continuous spatial rotation symmetry.

## Exact collective angular character

For the reciprocal disk interaction above, pair torques cancel identically. If θ̃_i are continuous real lifts of the angles, then pathwise

\[
 d\sum_{i=1}^N\tilde\theta_i=N\Omega\,dt+\sqrt2\sum_i dW_i.
\]

Consequently, for each integer m and every initial state,

\[
 E_z\!\left[e^{im\sum_i\theta_i(t)}\right]
 =e^{(imN\Omega-m^2N)t}e^{im\sum_i\theta_i(0)}.
\]

For m≠0 the stationary expectation is exactly zero, and the stationary autocorrelation of this unit-modulus observable is exactly exp[(imNΩ−m²N)t]. The statement applies even with a discontinuous interaction cutoff, because the cancellation is pairwise. It does not identify the phase of the usual polarization vector and does not imply a particular cluster morphology.

## Disk normalization cross-check

For the microscopic equation in the proposition on L>2, a homogeneous, angularly factorized ansatz in the thermodynamic limit at number density ρ has mean alignment torque gπρ(p_y cosθ−p_x sinθ), since the interaction disk has area π in units R=1. At finite N with N/L²=ρ, the same factorization gives πρ(1−1/N) because the self term is excluded. The linear first-harmonic approximation therefore gives a real growth coefficient −1+gπρ/2. This is a calculation inside a mean-field closure, not a claim about the exact interacting critical point. The source paper's displayed microscopic equation and its definition of g identify g with the prefactor of the unnormalized sum, while the displayed hydrodynamic coefficient is −1+gρ/2. The comparison thus leaves a factor π to reconcile under these explicit conventions. A possible reparameterization is to call the microscopic coefficient g_paper/π, but the original simulation implementation was not obtained, so it is not established which convention it used.

## Explicit two-particle stationary marginal

For N=2 on a square torus with L<√2, every pair is within the unit interaction range. Set δ=θ₁−θ₂. Subtracting the angle equations gives the autonomous diffusion

\[
 d\delta=-2g\sin\delta\,dt+2\,dB_t.
\]

Its unique stationary density on the circle is exp(g cosδ)/(2π I₀(g)). Hence for every integer k≥0,

\[
 \langle\cos(k\delta)\rangle=I_k(g)/I_0(g),\qquad
 \left\langle\left|\frac{e^{i\theta_1}+e^{i\theta_2}}2\right|^2\right\rangle
 =\tfrac12\left[1+I_1(g)/I_0(g)\right].
\]

These identities hold for any Ω and any v, including the v>0 model in the proposition. They provide an independently calculable test of the SDE discretization. The two-particle geometry is a finite-system check and does not locate the many-particle morphology boundary.

## Exact equation for the two-particle Euler invariant law

At timestep h, the same two-particle angular difference obeys, modulo 2π,

\[
 \delta_{n+1}=\delta_n-2gh\sin\delta_n+2\sqrt h\,Z_n,
 \qquad Z_n\sim N(0,1).
\]

The wrapped Gaussian transition density is strictly positive, so the circle chain has one invariant law. For its Fourier coefficients m_k=E[exp(ikδ)], conditioning on δ_n and expanding exp(−2ikgh sinδ) in ordinary Bessel functions gives the exact infinite system

\[
 m_k=e^{-2k^2h}\sum_{j\in\mathbb Z}
     J_{j-k}(-2kgh)\,m_j,\qquad m_0=1.
\tag{8}
\]

This is a discrete-time result; the continuous von Mises law is recovered only as h→0. `code/two_particle_spectral.py` solves (8) at two Fourier cutoffs and independently solves the stationary equation by a 256-point periodic quadrature of the wrapped-normal kernel. At g=1.4, the two methods agree within 4×10⁻¹⁵ for the reported steps. For h=0.05, they yield m₁≈0.546132323597, compared with the continuous-time value I₁(1.4)/I₀(1.4)≈0.570422799433. These are numerical truncation checks, not certified error bounds; all cutoffs and outputs are recorded in `results/two_particle_spectral.csv`.

## Angular stiffness at the two measured initial states

Fix the positions away from the unit-distance cutoff and denote by E the actual undirected neighbor graph. At arbitrary headings, the angular drift Jacobian is −gL_w, where L_w has off-diagonal entries −cos(θⱼ−θᵢ) on E and diagonal entries Σⱼ cos(θⱼ−θᵢ). Unlike an ordinary nonnegative graph Laplacian, L_w can have negative weights and need not be positive semidefinite. Nevertheless, every positive eigenvalue λ of gL_w defines a frozen continuous linear mode exp(−λt) and an Euler one-step multiplier 1−hλ, which has absolute value greater than one if h>2/λ.

For `base_o02_s101.final` and `base_o02_s102.final`, `code/check_stiffness.py` independently builds the exact hard-disk graph using periodic spatial queries, constructs L_w, and computes the largest eigenvalue using a residual-checked symmetric sparse eigensolver. It gives λ=49.05462915 and 95.20531174, respectively, and corresponding one-mode thresholds 2/λ=0.04077087 and 0.02100723. At h=0.05 the multipliers are −1.45273146 and −3.76026559. An independent centered finite difference of the original sine torque agrees with the eigenvector Jacobian action to relative error below 7×10⁻¹⁰. Since the actual state and graph evolve and L_w need not be positive, these thresholds are neither a full-system stability certificate nor a proof of long-time error.
