# Two sufficient conditions for general quadrilaterals

Let $Q$ be any bounded simple polygon of area one, including a concave quadrilateral. Write $q>0$ for the root of $q\tanh(q/2)=\beta$. The square benchmark is $-2q^2$. The two conditions below do not settle the entire problem.

## A maximal normal gap

Let $\delta$ be the largest circular gap between distinct outward unit normal directions of the sides. Closure implies $\sum_j |e_j|n_j=0$. Since a nondegenerate polygon has at least three normal directions, no closed half-circle contains all its normals, and $0<\delta<\pi$. Let $w$ be the unit vector directed towards the midpoint of an empty gap and set $v=\beta w/\cos(\delta/2)$. For every side, $v\cdot n_j\le\beta$. Applying Green's identity to $u(x)=e^{v\cdot x}$ gives

$$
\frac{\int_Q|\nabla u|^2-\beta\int_{\partial Q}u^2}{\int_Qu^2}
=-|v|^2+\frac{\int_{\partial Q}(v\cdot n-\beta)u^2}{\int_Qu^2}
<-\beta^2\sec^2(\delta/2).
$$

The inequality is strict because at least one normal is not a gap endpoint. Thus $E_\beta(Q)<E_\beta(\square)$ whenever

$$
\cos(\delta/2)\le \frac{\tanh(q/2)}{\sqrt2}.
$$

For $\delta>\pi/2$, put $r=\sqrt2\cos(\delta/2)<1$ and $q_*=2\operatorname{artanh}(r)$. The condition is equivalently $\beta\ge q_*r$. This gives an explicit sufficient threshold for a fixed polygon and covers convex and concave quadrilaterals. It is consistent with the previously known competitor-dependent strong-coupling result of Clutterbuck and Larsen-Scott, Theorem 2, and does not claim a new global resolution. For four distinct normal directions, $\delta\ge\pi/2$. An angle gap bound by itself cannot cover all finite couplings near a rectangle.

## Explicit perturbations of a strict trapezoid trial

Fix $\beta>0$ and a unit-area nonsquare trapezoid $T$. For a nonrectangular $T$, let $u$ be the positive trial function selected in [trapezoids.md](trapezoids.md). For a nonsquare rectangle, use its separated ground state. Write $A=\int_T|\nabla u|^2$, $B=\int_{\partial T}u^2$, and $N=\int_Tu^2$. The strict trapezoid comparison implies

$$ A-\beta B+2q^2N<0. \tag{1}$$

Suppose a unit-area simple quadrilateral $Q$ is the image of $T$ under a piecewise affine homeomorphism $F$ that maps the four sides of $T$ onto those of $Q$ and satisfies $\|DF-I\|_{\mathrm{op}}\le\varepsilon<1$ almost everywhere. In particular, matching vertices and affinely mapping the two triangles defined by a common interior diagonal gives such a map for sufficiently small vertex perturbations. Using $u\circ F^{-1}$ on $Q$ and the singular-value bounds yields

$$
\int_Q |\nabla(u\circ F^{-1})|^2\le\frac{(1+\varepsilon)^2}{(1-\varepsilon)^2}A,\quad
\int_{\partial Q}(u\circ F^{-1})^2\ge(1-\varepsilon)B,\quad
\int_Q(u\circ F^{-1})^2\le(1+\varepsilon)^2N.
$$

Consequently the following completely explicit sufficient condition implies $E_\beta(Q)<-2q^2$:

$$
\frac{(1+\varepsilon)^2}{(1-\varepsilon)^2}A
-\beta(1-\varepsilon)B+2q^2(1+\varepsilon)^2N<0. \tag{2}
$$

By (1), (2) holds for sufficiently small $\varepsilon$, giving a computable neighbourhood of every nonsquare trapezoid, including quadrilaterals with neither pair of sides parallel. The neighbourhood depends on $T$ and $\beta$. It shrinks in this estimate near the square, where the strict gap vanishes. The local maximality theorem in the cited paper already covers a neighbourhood of the square for each fixed coupling.
