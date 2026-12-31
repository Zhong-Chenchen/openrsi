# Independent audit of the output-cutoff example

I checked the [seven-pair construction](truncation.md) by counting signed words and by a separate [exact convolution program](../src/truncation_audit.py). The identities hold simultaneously for every $n=200j$, $j\ge1$. Two reductions below work for every integer $n\ge16$. Six pairs retain the three distinct diagnostic thresholds. Five pairs suffice for exact zero global drift and an incorrect sign of the resolved shell export.

## 1. Sign, projection and global closure

Use the notation of the original calculation. For any differentiable resolved functional $A$,

$$
\Delta_A=\Pi_A(PN)-\Pi_A(N)=\langle Q\nabla_w A,QN\rangle.
$$

This sign follows from the negative first variation defining export. Self-adjointness and $QG=0$ remove the entire $C$ gradient and the $G(w^3)$ term of the $S$ gradient. The two remaining gradients are $4wG^2(w^2)$ and $3(Gw)w^2$. A factor supported on $|k|\le K$ times a factor supported on $|k|\le\Lambda-K$ is orthogonal to $QN$. Subtraction of that part and Cauchy–Schwarz give the two bounds in Eq. (2) of the original calculation. Pointwise evaluation of the exact trigonometric polynomial $(u\cdot\nabla w)^2$ involves four linear factors in $w$ and allows exact quadrature with sufficient padding.

Write $R=Qw^3$. Conservation under the full Euler nonlinearity gives $\langle R,QN\rangle=-d_4/4$ for $d_4=4\langle w^3PN\rangle$. Subtracting the $R$ components of the two vectors in the first display gives the sign and radicand in Eq. (3), including the special case $R=0$ by the ordinary norm bound. The radicand is nonnegative by Cauchy–Schwarz. These arguments apply to exact orthogonal projection. A noncompact diagnostic with $QG\ne0$ requires the terms omitted in this reduction.

With $d=-Lw$, $f=Lw-N$ and $\Lambda\ge m_*$, one has $Pf=Lw-PN$ identically. The full and projected equations have the same stationary field when driven by their respective forces. Each budget closes for each projection. The nonlinear export of the complementary functional $\langle w^4\rangle-A$ is $-d_4-\Pi_A(PN)$. Thus exact cancellation between the two nonlinear exports holds at the zero-drift radii. At other projected radii, the stationary forcing and damping can cancel a nonzero nonlinear global drift.

## 2. Three choices of high-frequency support

Take the same low damping and viscosity as in the original construction. Each listed amplitude is for a cosine, hence each signed Fourier coefficient is half the amplitude. Keep the following common modes.

| Letter | Frequency | Amplitude |
| --- | --- | --- |
| $e$ | $(1,0)$ | $-1$ |
| $D$ | $(n,n)$ | $2n$ |
| $D'$ | $(n+1,n)$ | $a=2(2n^2+2n+1)/(2n+1)$ |
| $H$ | $(0,6n)$ | $h$ |

Set $F_n=34n^2+16n-1$ and $\delta_0=n^2F_n/4$. The remaining frequencies and amplitudes are as follows.

| Number of pairs | $h$ | Other frequency and amplitude pairs |
| --- | --- | --- |
| 7 | $n$ | $p=j(-680,1)$ and $q=j(1080,11)$ each with amplitude $8n$, $v=j(-800,-24)$ with $b=-16\delta_0/[3(8n)^4M(p,v)]$ |
| 6 | $90n^2/F_n$ | $p=(4n,0)$ with $n$, $q=(-4n,-3n)$ with $12$ |
| 5 | $136n^2/F_n$ | $q=(-n,-4n)$ with $4$ |

Here $M$ is the unordered distinct-pair Euler multiplier of the original note. In the seven-pair case $M(p,v)=-17120(1/462401-1/640576)<-1/100$, so $0<b<2$ follows from $8n^4<\delta_0<9n^4$. The two reductions obey $5/2<h<3$ and $3<h<4$ respectively.

The common $D,D'$ amplitudes give the signed low Euler output $-\cos x$. This cancels the lowest-shell damping exactly in the definition of the forcing. The only distinct high pair with nonzero sum below the forcing band is $D'-D=e$ and its negative. For seven pairs the horizontal differences among the magnitudes $3.4n,5.4n,4n$ are at least $0.6n$. For six pairs $p+q=(0,-3n)$ and all combinations of either new mode with a $D$ carrier have horizontal magnitude at least $3n-1$. For five pairs the potentially small horizontal difference of $q$ and a $D$ carrier leaves vertical magnitude at least $3n$. In all cases $H$ is vertically separated from the $D$ carriers. Coupling $e$ to any high carrier leaves length at least $n$. Equal-letter Euler coefficients vanish. Both drives have support in $[g,12n]$ with $g=n/2$ for seven pairs and $g=n$ for the reductions. The highest occupied vorticity radius is $6n$.

### Exhausting closed quintets

For seven pairs the vertical congruence forces $r_p+11r_q-24r_v=0$ since the magnitude is at most 120 and it is divisible by 200. Rewriting as $(r_p-2r_v)+11(r_q-2r_v)=0$ gives $r_p=r_q=2r_v$ since $|r_p-2r_v|\le10$. The nonpaired case is exactly $p,p,q,q,v$ up to sign.

For six pairs let $d$ count both signed $D$ carriers at the leading-vector level, and use $r$ for the other signed counts. Small horizontal offsets have total magnitude at most five, below $n$. Closure requires

$$
d+4(r_p-r_q)=0,\qquad d+6r_H-3r_q=0.
$$

A nonzero $d$ would have magnitude four and leave one letter whose vertical component cannot cancel it. Thus $d=0$ and $r_p=r_q=2r_H$. The nonpaired quintet is $p,p,q,q,H$ up to sign.

For five pairs the equations are $d-r_q=0$ and $d+6r_H-4r_q=0$. Therefore $d=r_q=2r_H$. In the nonpaired quintet both $D$ letters must be unshifted to close the horizontal offset. This gives $D,D,q,q,H$ and its negative.

All other closed quintets contain paired leading vectors and at least one low letter. A discarded pair cannot include that low letter because $6n+1<7n$. With three low letters the other two must be a $D$ difference, which is retained. With one low letter the high letters consist of a $D'-D$ difference and an opposite pair. A $D$ carrier added to a letter other than $H$ has length below $7n$ by the triangle inequality, including the $5.41n$ bound in the original construction. The only mixed quintets with a discarded interaction are consequently $(-e,D',-D,H,-H)$ and its negative. The [affine enumeration](../results/truncation_audit.json) independently gives 16, 14, 12 closed signed five-letter multisets respectively and lists every discarded distinct pair inside them.

## 3. Coefficients, compensation and thresholds

Let $M_D=(4n^2+a^2)/2$ and $M_o$ be half the sum of squared cosine amplitudes of the other high waves, including $H$. For the sharp shell cutoff $2\le K<g$, the absence of any additional nonpaired leading-vector closure below degree five gives

$$
(\Pi_E,\Pi_Z,\Pi_C,\Pi_B)=(-1/2,-1/2,-3/2,-1),\qquad S_0=\Pi_S(N)=-3/4-9M_D/4-3M_o.
$$

For instance, writing $\ell=-\cos x$ and $w=\ell+h_{\rm high}$, the low squared field is $\ell^2+M_D+M_o+2na\cos x$. The slowly varying part of $u_x h_{\rm high}$ is $\sin x$. The mixed $u_x h_{\rm high}^3$ terms that pair with $\ell'$ contribute $(3/2)M_D\sin x+3M_o\sin x$ at the fundamental. These are precisely the paired terms in the [phase audit](steady_audit.md). At every solver cutoff $\Lambda\ge7n$, both quadratic gradients and the $C$ gradient are retained, while $6n+K<7n$ protects $B$.

Define $r_1=|D+H|=\sqrt{50}\,n$, $r_2=|D'+H|=\sqrt{50n^2+2n+1}$ and

$$
\delta_D=-\frac34 a n h^2 M(D,H),\qquad
\delta_{D'}=-\frac34 a n h^2 M(D',H),\qquad
\delta=\delta_D+\delta_{D'}=\frac{F_n h^2}{4}.
$$

Each mixed unordered pair has the product of five Fourier coefficients $-anh^2/16$. There are two orders of the remaining high factors, two signs and a factor of three from the shell derivative. The identity for $\delta$ follows from $M(D,H)=-17/6$ and $M(D',H)=-6n(n+1)/(2n^2+2n+1)+(n+1)/(6n)$. The same mixed terms in $4\langle w^3QN\rangle$ have three positions for the low factor and an overall factor of four in place of three. They therefore contribute four times the shell error.

In each pure quintet the discarded pair leaves a multiset with three permutations. Including conjugacy and the Fourier factor $2^{-5}$, the prefactor in $4\langle w^3 QN\rangle$ is $4\cdot2\cdot3/32=3/4$. The pure terms at $\Lambda=7n$ are

| Pairs | Discarded sum | Radius $r_3$ of this sum | Pure contribution |
| --- | --- | --- | --- |
| 7 | $p+v$ | $j\sqrt{1480^2+23^2}$ | $\tfrac34(8n)^4 b M(p,v)=-4\delta_0$ |
| 6 | $p+H$ | $\sqrt{52}\,n$ | $\tfrac34 n^2\,12^2h(-5/6)=-90 n^2h$ |
| 5 | $D+H$ | $r_1$ | $\tfrac34(2n)^2\,4^2h(-17/6)=-136 n^2h$ |

All three expressions equal $-4\delta$ by the chosen $h$. In six pairs $p+q=(0,-3n)$ and $q+H=(-4n,3n)$ are retained. In five pairs $D+q=(0,-3n)$ and $q+H=(-n,2n)$ are retained. In seven pairs only $p+v$ among the distinct-letter sums of the pure quintet exceeds $7n$. In all three cases this cancellation is between differently composed quintets. In five pairs the two compositions share the output $D+H$.

For every $\Lambda\ge7n$, writing $\mathbf{1}$ for an indicator, the complete cutoff dependence is

$$
\begin{aligned}
\Delta_S(\Lambda)&=\delta_D\mathbf{1}_{\Lambda<r_1}+\delta_{D'}\mathbf{1}_{\Lambda<r_2},\\
d_4(\Lambda)&=4\big(\delta\mathbf{1}_{\Lambda<r_3}-\Delta_S(\Lambda)\big).
\end{aligned}
$$

The strict inequalities implement projection onto the *closed* disk. For all three examples $d_4=0$ on $[7n,r_1)$. In the seven- and six-pair examples $r_1<r_2<r_3$, so $d_4=4\delta$ on $[r_2,r_3)$ where the shell export has already recovered. In the five-pair example $r_3=r_1$, giving $d_4=-4\delta_{D'}$ on $[r_1,r_2)$ and zero thereafter.

The sign reversal persists until $r_2$. Indeed $a>2n$ and $-M(D',H)>5/2$ imply $\delta_{D'}>(15/4)n^2 h^2$. In the seven-pair case $|S_0|<210n^2$ and $h=n\ge200$. For six and five pairs $M_D<5n^2$ and $M_o<n^2$ give $|S_0|<15n^2$ whereas $h>5/2$. Thus $S_0+\Delta_S>0$ for all $7n\le\Lambda<r_2$ and equals the negative $S_0$ once $\Lambda\ge r_2$.

## 4. Exact reproduction and scope

Run the verifier from the problem directory.

~~~sh
python3 -B src/truncation_audit.py > results/truncation_audit.json
~~~

The verifier enumerates affine signed words for the full integer ranges and separately evaluates ordered rational Euler convolutions for nine fields. It checks every threshold at and immediately below its squared radius, the stationary budgets using each projected force, both endpoints of the diagnostic gap on all occupied inputs, and removal of the compensation. The [exact output](../results/truncation_audit.json) gives these rounded comparisons.

| Pairs | $n$ | Full $S_0$ | Projected $S$ at $7n$ | $d_4$ at $7n$ |
| --- | --- | --- | --- | --- |
| 7 | 200 | −8100905.866 | 13623889094.134 | 0 |
| 6 | 16 | −2990.047 | 11823.035 | 0 |
| 5 | 16 | −2426.779 | 31398.253 | 0 |

At $n=200$ the original case gives $d_4=54527960000$ at radius 1420 and zero at 1500 and 2400, with the full shell export at each of these three radii. The comparisons concern the output projection of a prescribed stationary field with adjusted force support. They leave open convergence of trajectories at fixed forcing when the solver resolution changes, and provide no estimate of the error in another data set.
