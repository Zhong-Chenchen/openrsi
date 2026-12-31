# Independent audit of the two-phase construction

The calculations below use the revised budgets on the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-001641/). They concern a particular family of forced, smooth periodic solutions. All spatial means are normalized on the square torus. The phase test is exact for each integer $n\ge16$. The [independent verifier](../src/phase_check.py) recomputes the Fourier identities in [eight cases](../results/phase_check.json).

## 1. Testing stationarity, including a moving profile

Write $e=(1,0)$ and $\omega=\ell+h$, with $\ell=-\cos x$. The table gives the positive-frequency terms of $h$ in the convention $\exp(i k\cdot x)$, with conjugate terms understood. Take $s=0$ for the static solution and $s=1$ for the travelling wave. Set $c=s(1,\sqrt 2)$ and $a=2n+1+1/(2n+1)$.

| Letter | Wavevector | Fourier coefficient |
| --- | --- | --- |
| $D$ | $(n,n)$ | $n$ |
| $D'$ | $(n+1,n)$ | $(1-is)a/2$ |
| $T$ | $(0,n)$ | $n/2$ |
| $T'$ | $(2,-2n)$ | $(n/2)e^{i\theta}$ |
| $R$ | $(2n,-n)$ | $2n$ |
| $R'$ | $(1-6n,3n)$ | $2n e^{i\psi}$ |

Let $u=\nabla^\perp\Delta^{-1}\omega$ have zero mean. Write $v=u_x$ for its first component, with Fourier multiplier $i b_k$ for $b_k=k_y/|k|^2$. The damping rate is $\lambda_k=n^{-4}|k|^2+(1-n^{-4})\mathbf1_{|k|=1}$, so $d_k=-\lambda_k\omega_k$. Define a fixed forcing profile by $f=-c\cdot\nabla\omega-N-d$, with $N=-u\cdot\nabla\omega$. Translate all profiles by the same argument $x-ct+X$, where $X$ is uniform on the torus. The force is prescribed once the profile and translation have been chosen.

Each frequency can be decomposed as $n$ times an integer leading vector plus an offset $j e$ with $|j|\le2$. In products of at most four factors let $[\cdot]_0$ retain zero leading vectors. A nonzero leading vector has length at least $n-8$ after the offsets, hence cannot be paired with a frequency of magnitude at most two. For two factors the stronger bound is $n-4$.

With $F=\sin x-s\cos x$ and $H=\cos x+s\sin x$ one has

$$
[v h]_0=F,\qquad [N]_0=-\partial_x F=-H=\ell-s\ell'.
$$

Indeed the difference interaction of $D,D'$ gives the prefactor $2na(b_D-b_{D'})/2=1$ of $F$. The self-pairs give zero mean for $v h$. The low part of $-c\cdot\nabla\omega-d$ is also $\ell-s\ell'$. Thus the force has no low component, including every unoccupied low mode. Its entire support lies in $n-4\le |k|\le 14n$, using $2\max|k|<14n$ for the quadratic term. The phase shift of $D'$ is essential to the moving construction. Simply translating the static zero-mean velocity produces a spurious force at $e$ when $c_x\ne0$.

For $s=1$ the flow $X\mapsto X-ct$ is ergodic for Haar measure. Every nonconstant Fourier character has nonzero frequency $k_x+\sqrt2 k_y$. The field and force process inherits this property. For a finite Fourier observable $A(X)$ the absolute error of a time average over length $L$ is bounded by

$$
\frac{2}{L}\sum_{k\ne0}\frac{|\widehat A_k|}{|k_x+\sqrt2 k_y|}.
$$

The spatially averaged budgets are independent of time for both profiles, so their time-window error is exactly zero. The moving example has discrete temporal spectrum and oscillatory correlations. The static homogeneous ensemble need not be time ergodic.

## 2. Excluding hidden phase dependence below degree five

In a word in the signed high letters let $d,t,u,r,v_*$ be the signed counts of the leading vectors of $D$ (including $D'$), $T,T',R,R'$ respectively. Put $q=r-3v_*$. Closing the leading vectors gives

$$
d=-2q,\qquad t-2u=3q.
$$

If $q\ne0$, the number of high letters is at least $2|q|+\lceil 3|q|/2\rceil+\lceil |q|/3\rceil\ge5$. If $q=0$, a nonzero $u$ requires at least three letters and carries offset $\pm2e$ at degree three. A single remaining low letter cannot close that offset, and a $D,D'$ difference requires two additional letters. A nonzero $v_*$ costs four letters and leaves offset $\pm e$. Hence every closed word of length at most four has zero powers of both phase variables.

Uniform translation enforces precisely this closure for products at arbitrary points and times. A derivative, a velocity component, a Fourier projection or a fixed time shift only multiplies each Fourier coefficient by a phase-independent factor. The full velocity moment tensors of degrees one through four coincide across all $(\theta,\psi)$ at fixed $n,s$. The same argument covers the force covariance since the prescribed force is a sum of linear and quadratic operations. The work and quadratic transfer spectra also agree mode by mode.

### A force-law distinction at order three

Two translation-invariant Fourier bispectra reveal the angles. In the unshifted profile the required nonzero coefficients are

$$
\begin{aligned}
\widehat f_{T-e}&=(n^2-1)/4, &
\widehat f_{T'}&=(\lambda_{T'}-ic\cdot T')\frac n2e^{i\theta},\\
\widehat f_{R-e}&=-n^2+1/5, &
\widehat f_R&=(\lambda_R-ic\cdot R)2n,\\
\widehat f_{R+R'}&=4n^3\big[(5n^2)^{-1}-|R'|^{-2}\big]e^{i\psi}.
\end{aligned}
$$

For example $T-e$ receives the pair $(-e,T)$, while the competing $(-T,-T')$ gives $T-2e$. The sideband $R-e$ receives $(-e,R)$ and $R+R'$ receives $(R,R')$, while $(-R,-R)$ misses by $e$. The modes $T'$ and $R$ have no quadratic source. For distinct inputs the symmetrized multiplier of $N$ is $(p_y q_x-p_x q_y)(|p|^{-2}-|q|^{-2})$, which yields the stated signs. The products

$$
\widehat f_{T-e}^{\,2}\widehat f_{T'},\qquad
\widehat f_{R-e}\widehat f_R\widehat f_{R+R'}
$$

have zero total wavevector and are nonzero known factors times $e^{i\theta},e^{i\psi}$ respectively. Thus equality of force covariances coexists with distinct third-order force statistics.

## 3. Independent derivation of the three balances

Use the abbreviations

$$
\begin{aligned}
\gamma&=2na, & M_D&=(4n^2+(1+s^2)a^2)/2, & M_o&=17n^2, & M&=M_D+M_o,\\
J&=\sum_{k\in\operatorname{supp} h}\lambda_k |\widehat h_k|^2, &
\bar\lambda&=(\lambda_D+\lambda_{D'})/2, &
\Gamma^2&=(1+s^2)\gamma^2.
\end{aligned}
$$

Here $J$ sums both signs. Define

$$
U=-\frac{n^2(3n^2+4)}{8(n^2+1)},\qquad
W=16n^3\left[-\frac35+\frac{3n^2}{(6n-1)^2+9n^2}\right].
$$

The closed-word argument gives the following low-leading-vector identities, where $\Lambda h$ denotes multiplication by $\lambda_k$.

$$
\begin{aligned}
[h^2]_0 &= M+\gamma H, & [h\Lambda h]_0 &= J+\bar\lambda\gamma H,\\
[h^3]_0 &= (3n^3/4)\cos(2x+\theta), & [v h^2]_0 &= U\sin(2x+\theta),\\
[v h^3]_0 &= \tfrac32 (M_D+\gamma H)F+3M_o F-2W\sin(x+\psi).
\end{aligned}
$$

The $T,T,T'$ terms give $U=-(2b_T+b_{T'})n^3/4$. For the last identity, conditional on $x$ the two carriers $D,D'$ share a single fast phase. For two sinusoids $a_1,b_1$ of that phase, averaging gives $\langle a_1 b_1^3\rangle=(3/2)\langle a_1 b_1\rangle\langle b_1^2\rangle$. The paired terms involving the remaining waves contribute $3M_o F$. The other unpaired quartet is $R,R,R,R'$, giving coefficient $-(3b_R+b_{R'})(4n)^4/8=-2W$. These counting arguments use only leading-vector closure, so no independence assumption on the fast phases is needed.

For the sharp projection $2\le K<n-4$, write $Q=P_K(\omega^2)=\ell^2+M+\gamma H$. Periodic incompressible advection and integration by parts yield

$$
\begin{aligned}
\Pi_C&=-4\langle \ell^3(-H)\rangle,\\
\Pi_B&=-2\langle Q' v\omega^2\rangle,\\
\Pi_S&=-\langle(-H)\omega^3\rangle-\langle\ell'v\omega^3\rangle.
\end{aligned}
$$

Here $Q'=-\sin(2x)-\gamma F$ and $[v\omega^2]_0=-\sin(2x)+s(1+\cos(2x))+U\sin(2x+\theta)$. Their first-harmonic pairing vanishes. In $\Pi_S$, $\langle\ell'F\rangle=1/2$, $\langle\ell'\ell^2 F\rangle=1/8$, and the $\ell'\ell[v h^2]_0$ term gives $3U\cos\theta/4$ after including its sign and multiplicity. This yields

$$
\begin{aligned}
\Pi_C &=-3/2,\\
\Pi_B &=-1+U\cos\theta,\\
\Pi_S &= -3/4-9M_D/4-3M_o+(3U/4)\cos\theta+W\cos\psi.
\end{aligned}
$$

The resolved values are $3/8$, $(M+1/2)^2+1/8+\Gamma^2/2$, and $3/8+3M/2$, in that order. Inserting $d=-\ell-\Lambda h$ into each functional's own derivative gives

$$
\begin{aligned}
D_C&=-3/2,\\
D_B&=-4\big[(M+1/2)(J+1/2)+1/8+\Gamma^2\bar\lambda/2\big],\\
D_S&=-3/2-3M-3J.
\end{aligned}
$$

For $D_B$ use $[\omega d]_0=-\ell^2-J-\bar\lambda\gamma H$. In $D_S$ the potentially phase-dependent term $\langle\ell h^2\Lambda h\rangle$ vanishes because the closed high triple carries offset two. Stationarity gives $I_X=\Pi_X-D_X$ separately. The verifier also evaluates all three forcing derivatives against the prescribed forcing coefficients directly.

### Continuous tuning and its size

For $n\ge16$, $3n^2/8\le |U|\le n^2/2$ and $|W|>8n^3$. The second estimate uses $45-12/n+1/n^2\ge34$. Also $a<2n+2$ gives $M_D<5n^2$ for $s=0$ and $M_D<7n^2$ for $s=1$. The part of $\Pi_S$ independent of $\psi$ has magnitude below $64n^2$ and $68n^2$ respectively. Write $L_s=64+4s$. Every pair $(\beta,\sigma)$ satisfying

$$
|\beta+1|\le 3n^2/8,\qquad |\sigma|\le8n^3-L_s n^2
$$

is attained by taking

$$
\cos\theta=(\beta+1)/U,\qquad
\cos\psi=\big[\sigma+3/4+9M_D/4+3M_o-3(\beta+1)/4\big]/W.
$$

Thus any fixed finite pair of desired $B,S$ **exports** is realized exactly for every sufficiently large $n$, with $\Pi_C=-3/2$. Finite targets generally require angles varying with $n$. For example, once $\theta$ has fixed $\Pi_B$, an $O(n^{-3})$ error in $\psi$ can change $\Pi_S$ by order one.

### Smooth-filter and locality checks

Take a real even radial multiplier $g_j=G(j/K)$ with $g_0=1$ and $|G|\le1$, initially zero on $|k|\ge n-4$. For $B$ the resolved value is the square of the filtered $\omega^2$ averaged in space. Consequently the derivative pairs $G^2\omega^2$ with $4\omega\dot\omega$. The three sharp exports acquire factors $g_1^4,g_2^2,g_1$. The $C,S$ values and damping acquire their corresponding factors, while in $B,D_B$ replace $1/8$ by $g_2^2/8$ and $\Gamma^2$ by $g_1^2\Gamma^2$. This applies even when the low weights differ. The verifier tests $g_1=2/3$, $g_2=1/5$ as well as the sharp weights.

For a noncompact filter define $\delta=\sup_{z\ge(n-4)/K}|G(z)|$. Truncating only the multiplier tail changes each export and pump by $O(n^5\delta)$, and each damping by $O(n^3\delta)$. Indeed the absolute Fourier sums of $\omega,u,N,f,d$ are $O(n),O(1),O(n^2),O(n^2),O(1)$, and each dropped term has at least one such tail factor. For $B$ place both filters on $\omega^2$ before applying the gap estimate. For a Schwartz multiplier and fixed $0<\varepsilon<1/2$ the errors are superalgebraically small throughout $n^\varepsilon\le K\le n^{1-\varepsilon}$. If $G$ is continuous at zero the three bounded target exports converge uniformly there. The absolute errors of the *separate* large pumping and damping terms can grow when $g_1-1$ is of order $K^{-2}$.

For the isolated low field the nonlinear term is zero. For the isolated high field the resolved $h$ vanishes, the $B$ export pairs a first harmonic of $[h^2]_0$ with a second harmonic of $[v h^2]_0$, and the $S$ export pairs $-H$ with $[h^3]_0$. All three single-band exports are zero. This proves that the entire **net** transfer in the gap comes from mixed low/high terms. The scale ratio of the two occupied bands grows at least as $n$. Ordered terms before symmetrization may cancel. Gap plateaus here have a concrete nonlocal origin.

## 4. Physical limits and relation to earlier work

The inverse-gap energy and enstrophy exports for the usual half-quadratic conventions are both $-1/2$. Their total inputs are $1/2+n^{-4}M$ and $1/2+J$. As $n$ increases, $J\to821/2$ for $s=0$ and $829/2$ for $s=1$. The limits of $(D_B/n^2,D_S/n^2)$ are $(-34588,-63)$ and $(-38308,-69)$ respectively. Achieving bounded quartic exports therefore involves large cancellations of forcing and damping.

A separate cancellation occurs inside the force band. Set $b=|D'|^2=2n^2+2n+1$. The energy work on each signed pair of carriers is

$$
\mathcal W_D=\frac a4(1-b^{-1})+\frac2{n^2},\qquad
\mathcal W_{D'}=-\frac{a(2n^2-1)}{4b}+\frac{(1+s^2)a^2}{2n^4}.
$$

These are $n/2+O(1)$ and $-n/2+O(1)$, with opposite signs for $n\ge16$. Enstrophy work multiplies these by the corresponding squared wavenumbers. Nonnegative work at every forced mode would require total enstrophy input at least $(n-4)^2$ times the energy input, incompatible with their finite positive limits. The fields have no occupied interval between the carriers and an independent smaller dissipation scale. These examples address constraints from matched statistics and stationary budgets. Turbulent locality, a direct-cascade limit and universality for a specified forcing law remain open.

[Challenge 4542](https://github.com/OpenRSI-Foundation/physics-commons/issues/4542) exhibits instantaneous disagreement of two functionals. [Titov's steady construction](https://github.com/DTitovAI/physics-commons-research/blob/6e9fbc32ec7e64931642a94798f2568a7c507b9b/pc-3133-matched-flux/construction.md) balances a shear with neighboring carriers. [The matched version](https://github.com/DTitovAI/physics-commons-research/blob/6e9fbc32ec7e64931642a94798f2568a7c507b9b/pc-3133-matched-flux/matched.md) provides time-ergodic examples with third-order velocity matching and different higher-order slopes. Here the test is simultaneous phase control of two stationary fourth-Casimir exports with full velocity tensors through degree four and force covariance held fixed. The two-angle argument leaves a third-order force distinction, and the translating example adds no mixing claim.
