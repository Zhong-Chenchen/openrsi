# An explicit spectral deficit for trapezoids

For every $\beta>0$ and every unit-area trapezoid $T$, the formulas below give a nonnegative number $L(T,\beta)$ such that

$$E_\beta(\square)-E_\beta(T)\ge L(T,\beta),$$

and $L(T,\beta)=0$ exactly when $T$ is a square. The formulas apply to every coupling and permit arbitrary shear and taper, including rectangles. They are explicit in the side parameters and the roots of one-dimensional Robin equations. They do not assert a coupling-independent constant or an optimal stability modulus.

Place the bases at $y=\pm H/2$, with their middle section centered, and write $W=1/H$ and the other sides as $x=\pm(W/2+s_\pm y)$. Assume $W\pm(s_++s_-)H/2>0$. Let $k_L>0$ solve $k_L\tanh(k_LL/2)=\beta$, and set $q=k_1$, $b=k_H$ and $\ell_\pm=\sqrt{1+s_\pm^2}$.

For $H\le1$ put $a=k_W$ and $G=a^2+b^2-2q^2$. For $H>1$ put $a=\sqrt{2q^2-b^2}$ and $G=0$. In either case define

$$
D=a\sinh(aW)-\beta\cosh(aW),\quad
M=\cosh^2\!\left(\frac a2[W+H\max(|s_+|,|s_-|)]\right)\cosh^2(bH/2).
$$

Define the vertical-trial bound for all parameters by

$$V=b^2+\beta H(\ell_++\ell_-)-2q^2.\tag{1}$$

If $H<2$, or $H\ge2$ and $a^2/\beta\le a\coth(aW)+2/H$, define the paired-trial bound

$$P=G+\frac{H(\beta-D)+\beta H[(\ell_+-1)+(\ell_--1)]}{M},\qquad L=\max(P,V).\tag{2}$$

In the remaining case set $L=V$. The paired-trial branch includes equality in its rate condition. These formulas are not claimed to be sharp. Taking the maximum where both trials apply also avoids loss of the positive bound when the vertical trial alone reaches zero.

## Proof

Use the notation and rate inequalities proved in [trapezoids.md](trapezoids.md). The rectangle comparison there gives $G\ge0$ for $H\le1$, with equality only at $H=1$. It also gives $q\le a\le k_W$ for $H\ge1$, and $a<k_W$ for $H>1$. Thus $D\le\beta$ in all branches and $D<\beta$ for $H>1$.

First consider (2). The paired-side argument in the earlier proof applies for $H<2$. For $H\ge2$ it applies whenever the explicitly displayed rate condition holds, since $a\le k_W$ supplies its other rate condition. Moreover, the argument in the earlier proof establishes that the displayed condition holds whenever $a^2>2\beta H$. At equality it also holds by continuity, or by repeating that argument with $2H<a^2/\beta$ replaced by $2H\le a^2/\beta$. The strict auxiliary inequality $4\sinh q>q(\cosh q+3)$ for $0<q\le5/2$ forces $q>5/2$. The strict inequality $q^2(\cosh q+3)<2\sinh^2q$ then gives $H<\sinh q/q$, and the remaining rate comparison is unchanged.

Let $u=\cosh(ax)\cosh(by)$. On each nonparallel side, in the paired residual displayed in the previous proof, replace the side length $\ell$ by $1$. With $z=aW$ and $v=a|s|y$, the two rate conditions imply that the resulting paired expression is at most $D-\beta$. Indeed if $D\le0$, the hyperbolic cosine term is at most $D$ and the last term is nonpositive. If $D>0$, the last term absorbs $D(\cosh(2v)-1)$ exactly as in the earlier proof. Multiplication by $\cosh^2(by)\ge1$ and integration over $0\le y\le H/2$ therefore bounds each projected side residual by $(D-\beta)H/2$. Restoring the actual length subtracts $\beta(\ell-1)\int_{-H/2}^{H/2}u^2\,dy$, which is at most $-\beta H(\ell-1)$ because $u\ge1$.

The base residual vanishes, and Green's identity gives

$$\mathcal R_T[u]+a^2+b^2\le-\frac{H(\beta-D)+\beta H[(\ell_+-1)+(\ell_--1)]}{\int_Tu^2}.$$

Every point satisfies $|x|\le[W+H\max(|s_+|,|s_-|)]/2$ and $|y|\le H/2$. Since the area is one, $\int_Tu^2\le M$. The Rayleigh principle now proves the paired bound $P$.

For (1), take $u=\cosh(by)$ and integrate over the affine section widths. The exact Rayleigh quotient is $-b^2-\beta H(\ell_++\ell_-)$, giving $V$. When the paired bound is unavailable, the preceding implication forces $a^2<2\beta H$, so $V>0$. In (2), all terms of $P$ are nonnegative. If $H<1$ the rectangle term $G$ is strictly positive. If $1<H$ then $\beta-D>0$. If $H=1$, the slope term is positive unless both slopes vanish, which is exactly a unit square. At the square, $P=0$ and $V<0$. This proves the claimed equality statement. At every nonsquare parameter point either $P$ is positive in a neighborhood where its rate conditions hold, or $V$ is positive in a neighborhood. At a boundary where the paired condition holds with equality and $V=0$, the strict paired condition follows from the endpoint argument above. Thus the bound is locally bounded away from zero near each fixed nonsquare trapezoid and coupling.

## Comparison with submission #18608

The pinned January 1, 2027 submission #18608 claims the strict comparison for every simple quadrilateral and every attractive coupling, using a product trial and a finite interval certificate. Its stated theorem contains no explicit spectral-deficit formula like (1)–(2). The result here is a quantitative refinement for a narrower family, conditional on the analytic arguments in [trapezoids.md](trapezoids.md), rather than an additional case of the comparison theorem. The residual estimates in #18608 may also imply quantitative bounds; no claim of priority or literature-wide novelty is made.
