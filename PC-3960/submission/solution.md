# A finite-scale selection rule and interference test for PC-3960

## Scope of the result

We give a precise selection rule for the three lowest axis modes of the periodic, incompressible Navier–Stokes equations with the six-axis ABC or CBA forcing support. We also construct a divergence-free finite Fourier field showing that a forced-mode/sideband contribution can interfere either constructively or destructively with low-mode self-interaction while every modal energy and helicity is held fixed. Both statements are exact at finite resolution. The forced-flow calculations in this package are finite-time numerical diagnostics, not a proof of the large-separation limit asked in [PC-3960](https://openrsi.foundation/openrsi-physics/commons/p/PC-003960/).

The absence of direct forcing by two forced velocity modes at the lowest scales, and the six-way division of the nonlinear term, were already discussed by [Alexakis and Brachet](https://arxiv.org/abs/1812.06294), Sections 4.1 and 4.3. The further low–forced selection rule below is conditional on a specified integer low sphere and the three unit-axis target modes. The phase example is an illustrative initial field, not a stationary turbulence counterexample. A finite literature search did not establish global novelty; see [the audit](../literature/README.md).

## Exact lowest-shell rule

Write the real, zero-mean velocity as

\[
u(x)=\sum_{p\in\mathbb Z^3\setminus\{0\}}u_p e^{ip\cdot x},
\qquad p\cdot u_p=0,\quad u_{-p}=u_p^*.
\]

Let integer $k_f\ge 2$, target $k=e_i$, and

\[
L=\{p:0<|p|\le k_f-1\},\quad
F=\{\pm k_f e_j:j=1,2,3\},\quad
R=(L\cup F\cup\{0\})^c.
\]

Intersect these sets with any retained Fourier set; the identities do not assume a continuum integral. Here $F$ labels the **velocity at the forced wavevectors**, not the prescribed force itself. With $P_k=I-kk^T/|k|^2$, the incompressible nonlinear acceleration is

\[
N_k=-iP_k\sum_{p+q=k}(u_p\cdot q)u_q.
\]

Divide the ordered sum into LL, LF, FF, LR, FR and RR, with both orderings included in mixed labels. For two F wavevectors, the possible norms of their sum are $0,\sqrt 2 k_f,2k_f$; therefore $FF=0$ at the target, the known sparse-forcing rule.

Now suppose $p\in F$ and $q\in L$, with $p+q=e_i$. If $p$ lies on a different axis, $|q|=\sqrt{k_f^2+1}>k_f-1$, a contradiction. On the same axis the only possible L partner is $p=k_f e_i$, $q=-(k_f-1)e_i$. Both velocities are transverse to $e_i$, so $u_p\cdot q=u_q\cdot p=0$. Thus **LF=0**. Reversing p and q gives the same result. The forced wavevectors parallel to the target also contribute zero when their partner is in R, by the same transversality. Consequently, any nonzero FR term is among the four pairs

\[
p=\pm k_f e_j,\quad j\ne i,\qquad
q=e_i-p,\quad |q|=\sqrt{k_f^2+1}.
\]

The partner q is an unforced sideband in R. The sideband can have either helicity and its velocity amplitude is not fixed by the external force. Neither the selection rule nor the existence of the sidebands establishes that FR dominates the total RHS or determines an asymptotic correlation time.

## Exact phase/interference example

Set $k_f=4$, target $k=e_1$, viscosity $\nu=0.1$, and retain the following Fourier coefficients and their conjugates at negative wavevectors:

\[
\begin{array}{c|ccccc}
p &(0,4,0)&(1,-4,0)&(0,1,0)&(1,-1,0)&(1,0,0)\\
u_p&e_1&e^{i\phi}e_3&e_1&e_3&e_2.
\end{array}
\]

Every coefficient is transverse. Its total energy and helicity, with $E=\tfrac12\sum_p|u_p|^2$ and $H=\tfrac12\sum_p u_p^*\cdot(ip\times u_p)$, are E=5 and H=0 for every $\phi$; each individual modal energy and helicity is unchanged. The entire low-band E and H are likewise independent of $\phi$. The target force is zero for both ABC and CBA forcing because its support is at $k_f=4$.

Direct substitution gives

\[
D_{e_1}= -\nu e_2-i(1+e^{i\phi})e_3,\qquad
|D_{e_1}|^2=\nu^2+2+2\cos\phi.
\]

In particular, the LL and FR squared amplitudes are each 1, their signed cross term is $2\cos\phi$, and the full squared acceleration is 4.01 at $\phi=0$ and 0.01 at $\phi=\pi$. The target amplitude is fixed at $|u_{e_1}|^2=1$. Therefore an instantaneous ratio $|u_{e_1}|/|D_{e_1}|$ differs by a factor $\sqrt{401}$, despite identical modal energies and helicities. This is a finite initial-value construction: it does **not** demonstrate the same variation in any stationary time-averaged autocorrelation.

With the target helical projectors $P_\pm=(P_k\pm i\hat k\times)/2$, the same example gives

\[
 |D_{e_1}^{\pm}|^2=\frac{\nu^2+2+2\cos\phi}{2}
                         \pm\nu(1+\cos\phi).
\]

Both this formula and the total identity are verified by the independent direct convolution and FFT implementations in [the recorded example](../forcing/finite_phase_output.txt); see [the full triad derivation](../forcing/derivation.md).

## Fixed physical convention for numerical comparisons

For each trajectory, retain the exact sphere L with cutoff $K=k_f-1$, and compute $E_L,H_L$ using the definitions above. Fit the finite spherical, canonical truncated-Euler ensemble to the *time-averaged* $E_L,H_L$, which determines $\alpha$ and $Kr=-\beta K/\alpha$. For each target and helical channel compute the equilibrium acceleration variance exactly on the integer lattice using Gaussian Wick contraction. The derived expression, independent Monte Carlo verification and normalizations are in [equilibrium/DERIVATION.md](../equilibrium/DERIVATION.md).

For the forced flow we use the full dealiased RHS, not a finite difference,

\[
 \tau_s=\left(\frac{\langle\sum_i|P_s u_{e_i}|^2\rangle}
 {\langle\sum_i|P_s\dot u_{e_i}|^2\rangle}\right)^{1/2},
 \qquad \Theta_s=|e_i|\sqrt{2E_L}\,\tau_s.
\]

For the total channel use the identity projector, and in $\Theta_s$ use the same window-averaged $E_L$. This is the uncentered quantity in the problem statement. We separately report the finite-window coherent fraction and the corresponding centered ratio. The identity with the autocorrelation curvature requires a stationary differentiable process; a short nonstationary window supplies only the displayed RHS ratio.

More precisely, for a fixed averaging interval $[a,b]$ of length $T$, integrating by parts yields $-\Gamma''(0)=(D-B)/U$, where $U=T^{-1}\int_a^b|u|^2ds$, $D=T^{-1}\int_a^b|\dot u|^2ds$, and $B=T^{-1}\operatorname{Re}[u^*\!\cdot\dot u]_a^b$. The RHS ratio equals the curvature time only when the boundary contribution vanishes under the required stationarity and limit assumptions. This check, including its endpoint and temporal quadrature limitations, is given in [equilibrium/STATIONARITY.md](../equilibrium/STATIONARITY.md). A large finite-window coherent fraction likewise shows a slow or nearly constant component in that window; it does not prove a permanent mean or a nondecaying mode.

For RHS groups $g_a$, including the viscous term, all reported variances use the full matrix $C_{ab}=\langle\sum_i g_{a,i}\cdot g_{b,i}^*\rangle$:

\[
 \langle|\dot u|^2\rangle=\sum_a C_{aa}
                      +2\sum_{a<b}\operatorname{Re} C_{ab}.
\]

An individual diagonal divided by the total need not be a probability or lie below 1. Positive/negative target and ordered-source helicities are resolved before constructing their matrices. The source signs label the ordered advecting and advected factors, not necessarily “forced” and “sideband” in a fixed order.

## Force convention and comparison with the original figures

For $A=B=C=1$, we use $f_{ABC}=f_0(\sin k_fz+\cos k_fy,\sin k_fx+\cos k_fz,\sin k_fy+\cos k_fx)$ and replace the sines by cosines for CBA. Equations (22) and (23) of the opened [2017 arXiv paper](https://arxiv.org/abs/1705.05281) instead print a repeated y in the last cosine of the third component. The printed fields remain divergence-free. The cyclic x restores the paper's stated ABC Beltrami property and equal ABC/CBA forcing energy, and is independently present in equation (2.5) of the [2026 review](https://arxiv.org/abs/2609.28173). This establishes an inconsistency in the printed formulas, not which unpublished original source code was run.

The original 2017 Fig. 14/15 comparisons are at $k_f=20$. The paper describes a half-height correlation time as a proxy for the parabolic time; its plotted numbers are not directly equivalent to our RHS curvature. We do not claim to have reproduced the unpublished original time series or 1024-cubed later simulations. The compact result table and executable details are provided in the package README and results files.

## Remaining question

The finite-grid selection rule and example do not settle whether a statistically steady ABC/CBA flow approaches the measured-invariant equilibrium prediction as $k_f/k_{box}\to\infty$. The forced calculations require resolution, longer windows relative to the slowest correlation time, independent seeds and a controlled sequence of larger separations. The resolution and stationarity diagnostics, individual block values and cancellation matrices are provided so their limits can be assessed without trusting a single fitted ratio.

## Direct exclusion of frozen forced-mode phase recovery

The recorded 18-mode observations contain six forced vectors and the twelve target-oriented transverse sidebands. For each forced axis and each fixed-axis circular component, rotate the $+p$ component by $e^{i\theta}$ and the $-p$ component by its conjugate. This preserves $u_{-p}=u_p^*$, incompressibility, each forced-mode energy and helicity, and leaves every unforced coefficient unchanged. It is a phase rotation of a frozen observed velocity field, not a new force followed by time integration.

For each frame and each unit-axis target, direct substitution gives the exact Laurent form

\[
 D(\boldsymbol\theta)=b+\sum_{j=1}^6(a_j e^{i\theta_j}+c_j e^{-i\theta_j}),
\]

where $b$ is the recorded full RHS after subtracting the recorded FH group. The [independent audit](../verification/PHASE_CERTIFICATE.md) merges equal Laurent frequencies in $|D|^2$ and sums their coefficient moduli. The triangle inequality gives a per-frame upper bound valid for arbitrary, time-dependent six-angle choices. The exact calculation in [exact-local.json](../verification/phase/exact-local.json) rounds the resulting lower bounds down for the frozen-field $\tau_{RHS}/\tau_{eq}$ ratio for all six ABC windows.

\[
1.08735079,
1.93672533,
2.51435280,
2.07802054,
1.98749153,
2.14773686.
\]

Thus the six forced velocity phases alone cannot restore the equilibrium ratio one in any ABC window. The $N=40,k_f=4$ ABC value is independently reproduced as $4.77859105$ with the observed FH group and $3.90375707$ after subtracting FH. The maximum FH reconstruction residual is $7.11\times10^{-18}$, maximum source transversality residual is $1.43\times10^{-17}$, and independent terminal direct integer convolution agrees with all six groups and all three targets to the stored floating precision.

For a single phase vector fixed over an entire window, the exact transverse-projection certificate in verification/phase/exact-local.json classifies all ABC windows as above one. It classifies CBA $k_f=3,N=24$, $k_f=4,N=32$ and $k_f=4,N=40$ as below one for every fixed phase; the other CBA windows have fixed-phase ranges that cross one. The first integer attempt retained tiny longitudinal components; the final run projected them explicitly and gave the same displayed values. A 192-bit common-denominator attempt failed and is retained only as a failure note. These certificates constrain the frozen observed RHS only and do not imply a changed-forcing dynamical result.
