# PC-1335 independent geometric audit

## Scope and result

Consider a stationary, locally finite, connected, straight-edge tessellation of the plane. Assume its cells are bounded simple polygons meeting edge to edge, with three edges at every vertex, and with unit vertex intensity. A typical edge, counted once per edge, has finite positive mean length $\mu$ and coefficient of variation at most $a$. Take the angular RMS over typical vertices and suppose $b=0$. Use the area centroid or the arithmetic mean of the vertices of each cell as its center. Assume the number of centers in a bounded window has finite second moment. Use the unconnected, pair-normalized sixth-order correlation of the centers, including any singular radial shells.

* With **shared-edge neighbors**, the decay condition fails for every $c$ if
  $$a\le\sqrt{192456/802009}=0.4898646567\ldots.$$
* For **assigned progenitors** with the same incidence and RMS displacement $\delta\mu$ from the cell vertex means, the exclusion is $a^2+8\delta^2/3\le192456/802009$ provided the assigned points are distinct, jointly stationary, and retain the same six shared-edge incidence. At equality, distinctness gives $Q>0$ and Cauchy--Schwarz equality with $\mathbb E H>0$ gives $H>0$ before the same six-side contradiction. Without these equality hypotheses, use the strict inequality.
* With **Delaunay neighbors recomputed on the geometric centers**, a sufficient exclusion is $a\le1/\sqrt{2310}$, for any stationary choice of planar Delaunay triangulation.
* With **exact centroids of the triangles of a progenitor triangulation as network vertices**, and the corresponding dual incidence, $b=0$ forces two independent periods regardless of $a$. This exclusion by Bragg peaks works even if the correlation is measured on progenitors.

Each conclusion makes the feasible set empty in the indicated class, including the target $\chi_2=\pi^2/32$. No spectral cutoff calculation is needed when the disorder test already fails. These are sufficient exclusions. They do not identify the optimal threshold or treat $b>0$.

The problem uses cell centers without specifying their positions or neighbor rule. The local numerical diagnostic uses vertex means and shared edges. In the paper the order parameter uses the **progenitor** coordinates and their triangulation edges. The network starts from triangle centroids and the second optimization can subsequently move its vertices. An arbitrary final network has no prescribed map back to its progenitors. See the problem statement and the method sections on network generation and bond-orientational order in the paper, cached TeX lines 300–338 and 590–642. [PC-1335](https://openrsi.foundation/openrsi-physics/commons/p/PC-001335/) · [Steinegger et al., arXiv:2607.13199](https://arxiv.org/abs/2607.13199)

## The global frame and sampling convention

The expected nonnegative sum of squared angular errors in each unit box is zero. A countable cover therefore rules out even a single angular defect almost surely. A bare assertion about zero-density exceptional defects of one deterministic configuration would need further justification. Every cell has interior angles $2\pi/3$, so the simple-polygon angle sum gives six sides, and the cells are convex. Crossing any edge propagates the same six directions. For any unit inward normal $n$ write $U=e^{6i\arg n}$. It has modulus one, is translation invariant within each realization, and is the same for every edge there.

An average over a typical cell means the expected sum over centers in a unit square divided by the center intensity. This counts cells equally. Each face touches six vertices and each vertex touches three faces, so the face intensity is $\lambda=1/2$. A uniformly selected side of a typical face has the typical edge length law. Its opposite face-side incidence has the same distribution. These are stationary counting identities. To see them, send one unit, or the relevant nonnegative mark, from each incident object to its partner. Sum over all translated unit squares. Translation invariance makes the expected total sent from the origin square equal to the expected total received there. Neither long edges nor large faces require a uniform bound. This also avoids the area bias of choosing the cell containing a uniformly sampled location.

For $a=0$ all edges have length $\mu$ almost surely by the same zero-expectation argument. Propagation across edges then yields the regular honeycomb. At unit vertex density its edge is $\sqrt{4/(3\sqrt3)}$, and its shortest reciprocal vector has magnitude $4\pi/(3\mu)$. Its disorder test fails.

## Exact local geometry for arbitrary positive lengths

Label a face counterclockwise and rotate so the six side tangents are $u_j=(\cos(j\pi/3),\sin(j\pi/3))$. Set $n_j$ to the left normal. Closure gives

$$
\ell_j=p_{j\bmod 3}+(-1)^jt,\qquad (p_0,p_1,p_2)=(p,q,r),\qquad p,q,r>|t|.
$$

Indeed $u_0-u_1+u_2=0$ spans the relations among the first three tangents, so the three opposite length differences are $(2t,-2t,2t)$. Define

$$
m=(p+q+r)/3,\qquad V=((p-m)^2+(q-m)^2+(r-m)^2)/3.
$$

The mean squared side deviation from $\mu$ in this cell is $(m-\mu)^2+V+t^2$. Its typical-face expectation is at most $\mu^2a^2$, and $\mathbb E m=\mu$.

Let $M_j$ be the side midpoint, $P$ the vertex mean and $C=P+s$ the selected center. For the vertex mean $s=0$. For the area centroid set $S=pq+pr+qr$, $D=S-t^2$. The polygon has area $\sqrt3D/2$ and

$$
s=\left(\frac{pt(q-r)}{2D},\frac{\sqrt3t(pq+pr-2qr)}{6D}\right).
$$

One direct derivation sets $v_0=0$, $v_{j+1}=v_j+\ell_j u_j$, $P=\sum_{j=0}^5v_j/6$, $w_j=v_j-P$. Triangulate about $P$ and sum the areas $[w_j,w_{j+1}]/2$ and first moments $[w_j,w_{j+1}](w_j+w_{j+1})/6$, where the brackets denote a two-dimensional determinant. Substituting the lengths gives the displayed expressions. Thus

$$
|s|^2=\frac{t^2\{S^2-3pqr(p+q+r)\}}{3(S-t^2)^2}\le \frac{t^2}{3}.
$$

For the inequality put $x=pq,y=pr,z=qr$. Each is at least $t^2$, so $xy+yz+zx\ge t^2 S$. In particular $3(xy+yz+zx)\ge 2t^2S-t^4$. This estimate covers very small or skinny cells.

Write $h_j=(C-M_j)\cdot n_j$ and $x_j=(C-M_j)\cdot u_j$. For $P$ the components at side zero are

$$
h_0^P=\frac{\sqrt3}{4}(q+r-2t/3),\qquad x_0^P=(q-r)/4.
$$

Obtain the others by cyclic permutation of $(p,q,r)$ and flipping $t$ with each side. For $C$ add $s\cdot n_j$ and $s\cdot u_j$. Denoting the uniform six-side average by $\langle\cdot\rangle$, direct squaring gives

$$
\langle h\rangle=\frac{\sqrt3}{2}m,\quad
\langle h^2\rangle=\frac34m^2+\frac3{16}V+\frac1{12}t^2+\frac12|s|^2,\quad
\langle x^2\rangle=\frac3{16}V+\frac12|s|^2.
$$

The linear terms in $s$ cancel by opposite pairs and $\sum_j(-1)^jn_j=0$. The squared projections of $s$ average to $|s|^2/2$ in either frame. For any weight $w\ge3$ this gives

$$
\langle h^2+w x^2\rangle\le \frac34m^2+\frac{3(1+w)}{16}(V+t^2),
$$

since $1/12+(1+w)/6\le3(1+w)/16$.

## Adjacent center directions

Choose a typical face-side incidence with cell $F$ and opposite cell $G$. The two local frames are negatives of each other. In the $F$ frame the normal and tangent components of $C_F-C_G$ are $H=h_F+h_G>0$ and $X=x_F+x_G$. The sixth power is unchanged by reversing this vector. Write $L=(1+w)/4\ge1$. By the two-incidence counting identity and $(z+z')^2\le2(z^2+z'^2)$,

$$
\mathbb E H=\sqrt3\mu,\qquad
\mathbb E(H^2+w X^2)\le 3\mathbb E[m^2+L(V+t^2)]\le3\mu^2(1+La^2).
$$

Cauchy–Schwarz applied to $H/\sqrt{H^2+wX^2}$ and $\sqrt{H^2+wX^2}$ implies

$$
\mathbb E\frac{H^2}{H^2+wX^2}\ge\frac{1}{1+La^2}.
$$

Let $\theta$ be the angle from the normal to the center displacement and $y=\sin^2\theta$. For $w=11/2$ and $B=85750/24057$, the polynomial identity

$$
wB-2(3-4y)^2(1+(w-1)y)=\frac{(29-27y)(108y-11)^2}{2187}\ge0\qquad(0\le y\le1)
$$

gives $1-\cos(6\theta)=2y(3-4y)^2\le B wX^2/(H^2+wX^2)$. Define the mark $\psi_F$ as the mean of $e^{6i\arg(C_G-C_F)}$ over the six neighbors. Then

$$
\mathbb E_{\rm face}\operatorname{Re}(\overline U\psi_F)\ge 1-\frac{BLa^2}{1+La^2}=\frac{1-(802009/192456)a^2}{1+(13/8)a^2}=:q(a).
$$

All expectations use ordinary counting weights. Anisotropic individual realizations and random global rotations are allowed. No cell was discarded for having an exceptionally small area.

### Assigned progenitor points

More generally, assign one distinct point $C_F$ to each face, jointly stationary with the tiling, with the same adjacency and a finite local second count moment. Put $\delta^2=\mathbb E_{\rm face}|C_F-P_F|^2/\mu^2$, relative to the vertex mean $P_F$. The exact side identities hold for any shift $s$. Retaining the term $(1+w)|s|^2/2$ and bounding the remaining terms as before gives

$$
\mathbb E(H^2+wX^2)\le3\mu^2[1+L(a^2+8\delta^2/3)].
$$

Indeed the two-incidence inequality multiplies the shift term by four, and $2(1+w)=8L$. The mean normal component is unchanged and Cauchy–Schwarz allows signed $H$. With distinct assigned points the angle and denominator are well defined. The same projected bound holds with $a^2$ replaced by $a^2+8\delta^2/3$. This is one way to use actual progenitor coordinates when their Delaunay graph still describes shared edges after refinement. The paper supplies no general bound on $\delta$. For area centroids the preceding sharper estimate already absorbs the shift in the $t^2$ contribution.

### Equality at the threshold

At the stated threshold the displayed rational bound is zero. For the shared-edge theorem with vertex means or area centroids, if the projected mean were zero, every inequality leading to it would be an equality. In particular $m=\mu$ almost surely because $L>1$ and the coefficient on $\mathbb E(m-\mu)^2$ was increased from 1 to $L$.

Cauchy–Schwarz equality forces $H^2+wX^2=kH$ for one positive constant $k$. For vertex means and area centroids, $H>0$ because the centers lie in opposite convex cells. For assigned points, distinctness gives $Q>0$ and the equality relation together with $\mathbb E H=\sqrt3\mu>0$ gives $H>0$. Equality in the angular polynomial forces $y\in\{0,11/108\}$. Thus $H=k(1-y)/(1+(w-1)y)$ takes precisely the two possible levels indexed by $y$. Since the six-side mean of $H$ is fixed in every equality face, the proportion of $y=0$ sides is the same in every face and has the form $n/6$. At $y=11/108$ the value of $\cos(6\theta)$ is $-7267/19683$, so zero projected mean instead requires proportion $7267/26950$. This is not a multiple of $1/6$. The contradiction proves strict positivity also at equality.

## From the projected mark to a radial obstruction

For the center process $\Phi$, define a radial measure $\eta$ by counting ordered pairs with first point in a fixed unit square and second point distinct at distance in the radial test set, then taking the expectation. Define $\eta_\psi$ the same way with weight $\operatorname{Re}(\psi_x\overline{\psi_y})$. Write $g_6=d\eta_\psi/d\eta$. This is the real part of the pair ratio in the paper. The limit to zero is understood on the support of $\eta$, up to $\eta$-null sets. In particular an atomic family of shells must not be omitted. A finite local second count moment makes both measures locally finite.

Let $W_R$ be a disk of radius $R$, $A_R$ its area, $N_R$ its center count and $Z_R=\sum_{x\in\Phi\cap W_R}\psi_x$. If the projected mean is at least $q>0$, stationarity and $|U|=1$ give

$$
\mathbb E|Z_R|^2\ \ge\ |\mathbb E[\overline U Z_R]|^2\ \ge\ \lambda^2 A_R^2 q^2.
$$

By stationarity the pair expectation disintegrates into Lebesgue measure for the first point and a displacement measure. Integrating first over that point yields

$$
\mathbb E|Z_R|^2=\mathbb E\sum_{x\in\Phi\cap W_R}|\psi_x|^2+
\int |W_R\cap(W_R-r e_1)|\,g_6(r)\,\eta(dr).
$$

The disk overlap depends only on distance, so this step needs no isotropy of individual realizations. The diagonal costs at most $\lambda A_R$. If $g_6\to0$, choose $r_0$ so the absolute tail is bounded by $\epsilon$. The bounded part costs at most $A_R\eta([0,r_0])$, and the tail at most $\epsilon\mathbb E N_R^2$. Covering the disk by $O(A_R)$ unit squares and applying Cauchy–Schwarz to the counts gives $\mathbb E N_R^2=O(A_R^2)$. Dividing by $A_R^2$ and sending $R$ to infinity and then $\epsilon$ to zero contradicts the lower bound.

This argument uses the full correlation without subtracting the realization's mean. Isotropy can make $\mathbb E\psi$ vanish, while the phase $U$ cancels the coherent rotation. The proof uses neither decorrelation nor ergodicity. For per-realization CV constraints, apply the normalized first-moment estimate within each translation-ergodic component using its own $\mu$. On combining components their strictly positive projected means are weighted by their face intensities, so the resulting mean stays positive, including at the endpoint. If the decay test is imposed componentwise one can apply the disk argument there directly. For a single globally defined edge Palm CV the displayed expectations already apply to the whole law.

## Recomputing Delaunay neighbors on final centers

Normalize $\mu$ to one in this section. Call a cell good if $|\ell_j-1|\le d=1/6$ for every side. Since $\ell_j=p_{j\bmod3}+(-1)^jt$, Cauchy–Schwarz gives

$$
\max_j |\ell_j-1|^2\le4[(m-1)^2+V+t^2].
$$

Indeed each $(p_j-1)^2$ is at most three times the mean of the three such squares. Thus a typical cell is bad with probability at most $144a^2$.

Consider a shared edge with midpoint $O$ and horizontal tangent. Let the incident cells be $F,G$ and the third cells at its two endpoints be $J,K$. Suppose all four cells are good. Set $h_*=\sqrt3/2$. The center error at any side of a good cell satisfies

$$
|(C-M_j)-h_*n_j|\le h_*d.
$$

To check it, $|p_i-1|\le d-|t|$ for each opposite pair. In the formula for $x_0^P,h_0^P$, the squared contribution of $q-1,r-1$ alone is $[(q-r)^2+3(q+r-2)^2]/16\le 3(d-|t|)^2/4$. The $t$ term and $s$ contribute at most $(\sqrt3/6+1/\sqrt3)|t|=h_*|t|$ by the triangle inequality.

The disk with diameter $C_FC_G$ lies in the disk about $O$ of radius $h_*(1+\sqrt2 d)$. Indeed, if the two center errors are $e,f$, the increase from $h_*$ is at most $(|e+f|+|e-f|)/2\le\sqrt{|e|^2+|f|^2}$. Every boundary point of the four-cell union is at distance at least $(\sqrt7/2)(1-d)$ from $O$. For details place $F$ above the common edge and consider its right half. Its first outer side begins at a point with coordinates at least $(1-d,h_*(1-d))$ and has direction $(-1/2,h_*)$. Its projection onto the unit vector along $(1,h_*)$ increases along the side, proving the bound there. The opposite horizontal side has height at least $2h_*(1-d)$. Reflecting covers the remaining sides of $F$ and $G$. The right flank cell has an upper exterior side starting at the same point and directed to the right, followed by a side with first coordinate at least $2(1-d)$. Reflections give the remaining flank sides. The common midpoint is interior to the union, so this boundary bound protects the full disk.

For a flank center, use its side from the common endpoint into the upper cell boundary. That side has midpoint with horizontal displacement from $O$ at least $3(1-d)/4$ in the outward direction. Its inward normal times $h_*$ contributes $3/4$ more. The center error costs at most $h_*d$. Hence both flank centers are outside the diameter disk. The strict inequalities are

$$
h_*(1+\sqrt2 d)<\frac{\sqrt7}{2}(1-d),\qquad
h_*(1+\sqrt2 d)<3(1-d)/4+3/4-h_*d.
$$

Every other center lies inside its own cell and outside this patch. The diameter disk thus contains only its two defining centers on the boundary and no other center anywhere inside or on it. This makes their edge mandatory in every Delaunay triangulation, directly by the strict nearest-pair tie at the disk center.

In a uniform directed incidence, each of the four cell roles has the typical face distribution. For the flank role, each of the six vertices of a face has exactly one edge leaving that face and precisely one orientation starting there. Therefore the mean fraction of missing shared-edge neighbors is at most $4\cdot144a^2=576a^2$. A stationary planar triangulation has mean degree at most six. To verify this, count only edges of length at most $T$ from centers in a disk of radius $R$ and use the induced planar graph in the disk of radius $R+T$. The directed edge count is at most six times its vertex count. Take expectations, let $R\to\infty$ for fixed $T$, then let $T\to\infty$.

Let $M,E$ count missing and extra neighbors of a typical center relative to the six shared-edge neighbors. Then $\mathbb E E\le\mathbb E M$. The difference of the two normalized means of unit complex numbers is bounded by $2(M+E)/6$. This follows by retaining denominator six first and then changing it to the new degree, which costs at most $|M-E|/6$. The projected mean for Delaunay neighbors is consequently at least $q(a)-2304a^2\ge1-(2304+BL)a^2$, strictly positive up to and including $a=1/\sqrt{2310}$ since $BL<6$. The same disk correlation proof applies.

## Exact triangle-centroid network before vertex refinement

Assume each face corresponds to a progenitor $x$ with cyclic triangulation neighbors $y_0,\ldots,y_5$, and its six network vertices are exactly $z_i=(x+y_i+y_{i+1})/3$. Then $z_{i+1}-z_i=(y_{i+2}-y_i)/3$, so the sums over even sides and over odd sides vanish separately. Three vectors with directions separated by $120^\circ$ and zero sum have identical lengths. Each hexagon therefore has alternating lengths, say $A,B,A,B,A,B$.

At either end of a chosen edge the adjacent edge in each incident face has the same length as its counterpart at the other end, by alternation. A vertex with its three outgoing directions and lengths determines the complete incident star at each neighboring vertex. Reflection in the perpendicular bisector of any edge identifies the two endpoint stars. Propagating this equality over the connected graph proves that the reflection is a global symmetry.

Each face has threefold rotational symmetry, and the three distinct edge-bisector axes pass through its vertex mean. Two adjacent faces have different centers on their common bisector. For each of the two other axis directions their bisectors are parallel and distinct. Composing the two parallel reflections gives a translation perpendicular to that axis. The two translations are linearly independent. Local finiteness now gives a periodic network with a finite motif, hence nonzero reciprocal-lattice Bragg peaks in the vertex measure. Otherwise Fourier uniqueness on the period torus would make the atomic measure uniform.

At unit vertex density in the individual periodic realization the decorated medium is periodic and nonconstant as well. For alternating faces $p=q=r=m$ and $|t|<m$. Their area $\sqrt3(3m^2-t^2)/2\le3\sqrt3m^2/2$ and their center-to-side distances are at least $\sqrt3m/3$. Some face has area at least the mean 2, whence $m\ge\sqrt{4/(3\sqrt3)}$. Its center has distance greater than 0.24 from every wall centerline and vertex. An open disk there is uncovered, while the vertex disks have positive area. At least one nonconstant Fourier coefficient of the phase indicator is therefore nonzero. Global random rotation cannot eliminate these peaks in individual realizations.

## Evidence and limitations

The geometric baseline and formula checks are recorded in [the local log](log.md). The algebra is independently reproducible with [geometry_audit_check.py](geometry_audit_check.py). The pair argument concerns the unconnected correlation of actual marks. An angular RMS that is positive, an externally supplied progenitor configuration after unrestricted refinement, a different center rule, or a deterministic empirical limit without the stationary assumptions would require an additional argument.
