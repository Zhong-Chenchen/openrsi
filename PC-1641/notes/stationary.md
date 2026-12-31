# A stationary inverse-flux interval with independently selectable fourth-Casimir signs

## Statement and scope

Consider the vorticity equation on the square $2\pi$ torus, with area average $\langle\cdot\rangle$, mean-zero velocity $u=\nabla^\perp\Delta^{-1}\omega$, $\nabla^\perp=(-\partial_y,\partial_x)$ and $N=-u\cdot\nabla\omega$. Fix the damping and the admissible forcing support by

$$
 d=-L\omega,\qquad L=\nu(-\Delta)+(1-\nu)P_1,\qquad \nu=n^{-4},\qquad
 n-4\le |k|\le 14 n\quad\text{on supp }\widehat f .
$$

Here $n\ge16$ is an integer. We work on mean-zero fields. $P_K$ includes the circle $|k|=K$. Denote by $C,B,S$ the three resolved quartics of the [revised problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-001641/). The nonlinear export is minus the first variation in direction $N$. Quadratic exports use energy and enstrophy with factor $1/2$.

**Theorem.** For each $n$ there is a family of smooth exact, statistically stationary, spatially homogeneous solutions indexed by two phases. A version has ergodic time translations. Every member, at fixed $n$ and version, has the same joint velocity moment tensors through order four at arbitrary space-time arguments and the same force covariance, including at time lags. In particular, energy and enstrophy spectra, all their mean modal nonlinear transfers and work rates, and all three mean quartic functionals and damping terms at *every* cutoff agree. Yet on the whole interval $2\le K<n-4$ the exports can be prescribed simultaneously as

$$
 (\Pi_E,\Pi_Z,\Pi_C,\Pi_B,\Pi_S)=(-1/2,-1/2,-3/2,\beta,\sigma)
$$

for **every**

$$
 |\beta+1|\le 3n^2/8,\qquad |\sigma|\le 8n^3-68n^2 .
$$

In particular take any fixed finite $\beta,\sigma$ as $n\to\infty$. A fixed choice of phases at the corners also realizes all four sign pairs with growing magnitudes. Compact smooth filters with a flat core give the same result on a slightly shorter interval. For a Gaussian multiplier and fixed finite targets, the error tends to zero uniformly for $n^\epsilon\le K\le n^{1-\epsilon}$, $0<\epsilon<1/2$.

All of the net sharp-gap transfer comes from interactions involving both the lowest and the forced scales. The families have no occupied intermediate modes and no developed direct enstrophy range. The forcing is manufactured jointly with the solution. The result is an obstruction to inferring a common transfer direction, locality, or a change in low-order statistics from stationary plateaus and spectral support alone. The selected flows do not sample the law of an independently white-driven turbulent attractor.

The stationary stress construction is motivated by [Titov, PCR-656, construction §1](https://github.com/DTitovAI/physics-commons-research/blob/6e9fbc32ec7e64931642a94798f2568a7c507b9b/pc-3133-matched-flux/construction.md). His [matching argument](https://github.com/DTitovAI/physics-commons-research/blob/6e9fbc32ec7e64931642a94798f2568a7c507b9b/pc-3133-matched-flux/matched.md) varies an amplitude law to separate fourth-order slopes with third-order data fixed. Here two independent five-factor correlations change the exports while fourth-order data agree. [Challenge #4542](https://github.com/OpenRSI-Foundation/physics-commons/issues/4542) gives a single-time Euler test. [Bowman, §§3–6](https://www.math.ualberta.ca/~bowman/publications/t4.pdf) distinguishes the allocation and locality questions in turbulent DNS.

## 1. Modes, motion and forcing

Choose $s=0$ for the steady version or $s=1$ for the travelling version. Set $c=s(1,\sqrt2)$, $z=(x,y)$ and $e=(1,0)$. The fields below are profiles, evaluated in the solution at $z-ct+X$, where $X$ has uniform Haar law on the torus. Write

$$
 \omega=l+h,\qquad l=-\cos x,\qquad
 h=\mathop{\rm Re}\sum_j A_j e^{i p_j\cdot z},\qquad
 a=\frac{2(2n^2+2n+1)}{2n+1} .
$$

| Label | $p_j$ | $A_j$ |
| --- | --- | --- |
| $D$ | $(n,n)$ | $2n$ |
| $D'$ | $(n+1,n)$ | $a(1-is)$ |
| $T$ | $(0,n)$ | $n$ |
| $T'$ | $(2,-2n)$ | $n e^{i\theta}$ |
| $R$ | $(2n,-n)$ | $4n$ |
| $R'$ | $(1-6n,3n)$ | $4n e^{i\psi}$ |

Positive representative coefficients are $A_j/2$ and the opposite coefficients are their conjugates. Prescribe the force profile once by

$$
 f=-c\cdot\nabla\omega-N+L\omega . \tag{1}
$$

This gives exact smooth solutions, including at modes where $\widehat\omega$ vanishes. The curl can be inverted to give a solenoidal velocity forcing, since all terms have zero spatial average. Translation invariance gives stationarity and homogeneity. For $s=1$, an invariant function of $X$ has Fourier support on $k\cdot c=0$, which here only permits $k=0$. The process as a factor of this rotation is therefore time ergodic. Spatial averages of all translation-invariant diagnostics are constant at every time. There is no sampling error in their exact values. The rotation is not mixing.

### Frequency bookkeeping

Each signed high mode is $n b+\delta e$ with integral leading vector $b$ and $|\delta|\le2$. In a product of at most five factors, a nonzero leading sum cannot be cancelled by the offsets (including any low modes), since $n>10$. Write $d_0,t_0,t_1,r_0,r_1$ for the signed counts of the two D carriers combined, $T,T',R,R'$ respectively. For zero leading sum, putting $q=r_0-3r_1$ gives

$$
 d_0=-2q,\qquad t_0-2t_1=3q.
$$

For $q\ne0$ at least $2|q|+\lceil3|q|/2\rceil+\lceil|q|/3\rceil\ge5$ high letters are needed. Thus up to length four, besides opposite leading pairs there are only $TTT'$ and $RRRR'$ and their negatives. They leave residual offsets 2 and 1 respectively. Opposite D letters can leave $0,\pm1$.

Consequently any product of at most four factors with total *actual* wavevector zero has equal positive and negative counts of each phase-bearing letter. Indeed, a triple with offset 2 has at most one remaining letter, which must be low and cannot compensate it. The quartet with offset 1 has used all four. Translation averaging selects exactly the zero-total-wavevector products, even for distinct arguments and time lags. Spatial derivatives and Biot–Savart factors are fixed multipliers, and the factors from time shifts are independent of the phases. This proves the tensor matching. The force is linear plus quadratic, so its two-point tensor is covered, as are the quadratic work and transfer spectra. A quartic first variation in a linear damping direction also has degree four.

### Low support and stress

Use $[\ ]_0$ for the sum of terms with zero *leading* vector, keeping all small offsets. This is just bookkeeping in finite products. Let $v$ be the first component of $u$, so the shear contributes zero to $v$, and for each high representative $v$ has multiplier $i b_j$, $b_j=(p_j)_y/|p_j|^2$. Put

$$
 M_D=(4n^2+(1+s^2)a^2)/2,\quad M_o=17n^2,\quad M=M_D+M_o,
 \quad \gamma=2na,\quad H=\gamma(\cos x+s\sin x).
$$

Multiplying the first pair gives

$$
 [h^2]_0=M+H,\qquad [v h]_0=F=\sin x-s\cos x,
 \qquad \tfrac12(2n)a(b_D-b_{D'})=1 . \tag{2}
$$

The constant part of $[v h]_0$ vanishes by the odd imaginary multiplier. By incompressibility $N=-\nabla\cdot(u\omega)$. The slow products are independent of $y$, so

$$
 [N]_0=-F'=l-s l'. \tag{3}
$$

Since $Ll=l$, (1) has zero slow part. All other force wavevectors have magnitude at least $n-4$ and at most twice the largest occupied frequency, bounded by $14n$. Thus for any sharp cutoff in the theorem, $P_K\omega=l$, $P_KN=l-sl'$ and $P_K(\omega^2)=Z=l^2+M+H$. This also proves $\Pi_E=\Pi_Z=-1/2$ since both low quadratic gradients reduce to $l$.

## 2. Five-factor transfer

Define two signed amplitudes

$$
 U=-\frac{n^3}{4}(2b_T+b_{T'}),\qquad
 W=\frac{(4n)^4}{16}(3b_R+b_{R'}).
$$

Here $b_T=1/n$, $b_{T'}=-2n/(4+4n^2)$, $b_R=-1/(5n)$ and $b_{R'}=3n/((6n-1)^2+9n^2)$. Short products give

$$
\begin{aligned}
 [h^3]_0 &= (3n^3/4)\cos(2x+\theta),\\
 [v h^2]_0 &= U\sin(2x+\theta),\\
 [v h^3]_0 &= \tfrac32 F(M_D+H)+3F M_o-2W\sin(x+\psi).
\end{aligned}\tag{4}
$$

For the triple the positive residual receives three placements of $T'$. Marking the velocity factor replaces the coefficient 3 by $i(2b_T+b_{T'})$. For the quartet the marked coefficient is $i(3b_R+b_{R'})$ times $(4n)^4 e^{i\psi}/16$. In opposite pairs each individual cosine and its velocity component are in quadrature. The D pair is a single real harmonic in its fast angle with a slow complex amplitude. Averaging the product of one velocity and three such harmonics over that angle gives $3/2$ times the product of the two second moments (expand the four factors). A D stress times an independent opposite pair has three placements. No other slow terms survive by the count above.

Using self-adjointness and periodic integration by parts, the exports are

$$
\begin{aligned}
 \Pi_C&=-4\langle l^3(l-sl')\rangle,\\
 \Pi_B&=-2\langle Z' v\omega^2\rangle
       =-2\langle(-\sin 2x+H')(2lF+U\sin(2x+\theta))\rangle,\\
 \Pi_S&=-\langle(l-sl')\omega^3+l'v\omega^3\rangle .
\end{aligned}\tag{5}
$$

For B use $2\omega N=-u\cdot\nabla(\omega^2)$, and for S use $3\omega^2 N=-u\cdot\nabla(\omega^3)$. In S the slow part of $\omega^3$ is $l^3+3l(M+H)+[h^3]_0$. That of $v\omega^3$ is $3l^2 F+3l[vh^2]_0+[vh^3]_0$. In the first term of $-\Pi_S$ the contributions are $3/8$ and $3M/2$. The second term gives $3/8-3U\cos\theta/4+3M_D/4+3M_o/2-W\cos\psi$. Products of the fundamental with a constant or second harmonic integrate to zero. Thus

$$
\boxed{\begin{aligned}
 \Pi_C&=-3/2,\\
 \Pi_B&=-1+U\cos\theta,\\
 \Pi_S&=-3/4-9M_D/4-3M_o+(3/4)U\cos\theta+W\cos\psi .
\end{aligned}} \tag{6}
$$

The constants obey $3n^2/8\le -U\le n^2/2$, $-W>8n^3$, and $M_D<7n^2$ for $n\ge16$, by direct substitution. For instance $n b_{R'}<1/10$. The magnitude of the part of $\Pi_S$ excluding $W\cos\psi$ is below $68n^2$. First set $\cos\theta=(\beta+1)/U$. Then set

$$
 \cos\psi=\frac{\sigma+3/4+9M_D/4+3M_o-3(\beta+1)/4}{W}.
$$

Both are feasible on the claimed rectangle. For fixed bounded targets this entails $\cos\theta=O(n^{-2})$, $\cos\psi=O(n^{-1})$. The fixed phases $0,\pi$ require no such tuning for the sign result.

## 3. Resolved values and separate budgets

For a real even multiplier $G$ with $G(0)=1$ let $g_j=G(je)$ and $z_G=G\omega$. A symbol applied to a field denotes the corresponding operator. With $F$ now reserved for the stress in (2), denote a test direction by $a_0$. The three derivatives are

$$
\begin{aligned}
 C'[a_0]&=4\langle z_G^3 G a_0\rangle,\\
 B'[a_0]&=4\langle G(\omega^2)G(\omega a_0)\rangle,\\
 S'[a_0]&=\langle (G a_0)\omega^3+3 z_G\omega^2 a_0\rangle .
\end{aligned}\tag{7}
$$

For each row $A$, write $\Pi_A=-A'[N]$, $D_A=A'[d]$ and $I_A=A'[f]$. Translation invariance gives $A'[-c\cdot\nabla\omega]=0$, so (1) inserted into (7) yields $I_A=\Pi_A-D_A$. This holds at every instant. The verification scripts also evaluate $I_A$ directly from all Fourier coefficients of (1).

Suppose first that $G$ removes all $|k|\ge n-4$. Set $\lambda_j=\nu|p_j|^2$ for the six high representatives, $J=\sum_j\lambda_j |A_j|^2/2$, $\bar\lambda=(\lambda_D+\lambda_{D'})/2$, $H_2=\gamma^2(1+s^2)/2$ and $Z_0=M+1/2$. Write $P_A$ for the right-hand side of (6) for row $A$. Then

| $A$ | Value | $\Pi_A$ | $D_A$ | $I_A$ |
| --- | --- | --- | --- | --- |
| $C$ | $3g_1^4/8$ | $-3g_1^4/2$ | $-3g_1^4/2$ | $0$ |
| $B$ | $Z_0^2+g_1^2 H_2+g_2^2/8$ | $g_2^2 P_B$ | $-4[Z_0(J+1/2)+g_1^2\bar\lambda H_2+g_2^2/8]$ | $g_2^2 P_B-D_B$ |
| $S$ | $g_1(3/8+3M/2)$ | $g_1P_S$ | $-g_1(3/2+3M+3J)$ | $g_1P_S-D_S$ |

Indeed $[\omega L\omega]_0=l^2+J+\bar\lambda H$. In B pair this with $G^2(\omega^2)$, whose first and second harmonics have factors $g_1^2$ and $g_2^2$. The zero harmonic cancels out of the nonlinear transfer because $\langle\omega N\rangle=0$. The first harmonic is orthogonal to the constant and second harmonics of $[v\omega^2]_0$, leaving only $g_2^2$ in the B export. For S, $[h^2 Lh]_0$ has only second harmonics, and $\langle l\omega^2 L\omega\rangle=3/8+M/2+J$. This gives the stated damping without identifying it with that of C. In particular the term $-4Z_0(J+1/2)$ in $D_B$ is essential to the balance even at very small $K$.

For the sharp interval the terms are independent of $K$. With $n\to\infty$, $M/n^2\to21+2s^2$, $J\to821/2+4s^2$. Thus $D_S/n^2\to-63-6s^2$ and $D_B/n^2\to-34588$ for $s=0$ or $-38308$ for $s=1$. A bounded B or S flux can be the small signed difference of much larger pump and loss. The quadratic input rates in the full system are $\varepsilon=1/2+\nu M$, $\eta=1/2+J$ by the energy and enstrophy balances.

### What changes in the drive

Equal force covariances permit different higher-order forcing statistics. For example, the following coefficients of the force profile follow by substituting the mode list into (1). The representative $p_j$ is abbreviated to its label in Fourier subscripts.

$$
\begin{aligned}
 \widehat f_{T-e}&=(n^2-1)/4,&
 \widehat f_{T'}&=(\lambda_{T'}-i c\cdot p_{T'})n e^{i\theta}/2,\\
 \widehat f_{R-e}&=-n^2+1/5,&
 \widehat f_R&=(\lambda_R-i c\cdot p_R)2n,\\
 \widehat f_{R+R'}&=4n^3[(5n^2)^{-1}-|p_{R'}|^{-2}] e^{i\psi} .
\end{aligned}
$$

In the two off-support differences $T-e,R-e$ the only contributing pairs are the indicated high mode and $-e$. At $R+R'$ use the two orderings of the indicated pair. At $T',R$ the nonlinear convolution vanishes. These checks can also be made by the finite pair enumeration in the code. Products $\widehat f_{T-e}^2\widehat f_{T'}$ and $\widehat f_{R-e}\widehat f_R\widehat f_{R+R'}$ are translation invariant and distinguish the phases. Moreover if every mode did nonnegative mean work, the force band would imply $\eta\ge(n-4)^2\varepsilon$, incompatible with the limits above. The input includes signed cancellation within the band. The comparison therefore leaves open a fixed full drive law, in particular independent additive Gaussian forcing.

## 4. Smooth filters and locality

For a compact smooth radial symbol $g(|k|/K)$ equal to one for arguments through 1 and zero from 2 on, the table reproduces the sharp results exactly on $2\le K\le (n-4)/2$. More generally suppose $|g|\le1$, and define $\delta=\sup_{r\ge(n-4)/K}|g(r)|$. Replacing the symbol by zero on the high modes changes each flux or pump by $O(n^5\delta)$ uniformly in phase. Indeed the Fourier $\ell^1$ norms of $\omega,u,\nabla\omega$ are $O(n),O(1),O(n^2)$, so those of $N,f$ are $O(n^2)$. Expand (7) by multilinearity, changing one filter at a time. Every discarded term contains at least one high multiplier, even when the filter acts on a product. Damping obeys the bound $O(n^3\delta)$ since $\|\widehat {L\omega}\|_1=O(1)$. For the Gaussian $g(r)=\exp(-r^2/2)$, $\delta$ decays faster than any power of $n$ on the stated windows. There $g_1,g_2=1+O(K^{-2})$, giving uniform convergence of the bounded target exports. The individual B and S pump and damping terms can have larger absolute errors, consistent with their $n^2$ scale.

For an explicit band test let $\mathcal P(w)$ denote any of the sharp exports calculated with $u$ and $N$ rebuilt from the input $w$. In the gap $\mathcal P(l)=0$ since a shear does not advect itself. For $h$ alone, C vanishes by $P_Kh=0$. In B the first harmonic derivative $H'$ pairs with the second harmonic $[vh^2]_0$. In S the only surviving candidate is the product of $[N(h)]_0=l-sl'$ and $[h^3]_0$, again orthogonal. Quadratic exports also vanish for $h$. Thus the entire net contribution is the mixed term

$$
 \mathcal P(l+h)-\mathcal P(l)-\mathcal P(h)=\mathcal P(l+h).
$$

More explicitly for a real amplitude $a_0$, (5) gives the following degree-five polynomials, counting the low inputs even inside $N$:

$$
\begin{aligned}
 \Pi_C(a_0 l+h)&=-3a_0^3/2,\\
 \Pi_B(a_0 l+h)&=-a_0^3+a_0^2 U\cos\theta,\\
 \Pi_S(a_0 l+h)&=-3a_0^3/4+3a_0^2 U\cos\theta/4
 +a_0(-9M_D/4-3M_o+W\cos\psi).
\end{aligned}\tag{8}
$$

For any fixed separation factor $b>1$, the annulus $[K/b,bK]$ contains no input on $n^\epsilon\le K\le n^{1-\epsilon}$ for sufficiently large $n$. The mixed low–high part therefore accounts for every nonzero net transfer across that interval. Smooth compact filters give the same split, and the Gaussian tail estimate bounds any high leakage. In the direct direction $K\ge14n$ already includes all modes in $\omega,N,\omega^2$, so all three sharp exports are zero. This last fact follows by the exact full Casimir identity, with no inference about turbulent direct cascades.
