# Corner maximality on every three-row rectangle

**Theorem.** With independent mean-one exponential rewards, the two corner paths are the unique individual maximizers on $\{0,\ldots,n\}\times\{0,1,2\}$ for every $n\ge1$. Their common probability satisfies
$$
P_n=\frac{3\sqrt3}{2\pi n}+O(n^{-3/2}).
$$
An exact integral below yields the scalar inequalities (R2) from [the prefix comparison](rectangles.md). The proof uses only small rational checks through 64. The separate three-clock calculation through 4,096 is a cross-check.

## 1. The probability as an interlacing integral

Write the vertex weights in column $j$ as $(A_j,B_j,C_j)$ from bottom to top, $0\le j\le n$. Compute the probability of the north-first corner. The optimal bottom and middle row values at column zero are $s=A_0$ and $z=A_0+B_0$. The prescribed top row has value $d=z+C_0$. Set $l=0$. The joint density in $0<s<z<d$ is $e^{-d}$. At the next column let $A,B,C$ be its weights. Update
$$
s'=s+A,\quad z'=\max(z,s')+B,\quad d'=d+C,\quad
l'=l+\min(z,s')-s .
$$
The top row continues to follow the prescribed path precisely if $z'<d$. Checking this at every column is necessary by optimal substructure, and sufficient by the last-passage recursion. Ties have probability zero.

For surviving transitions the triples $x=(l,z,d)$ and $y=(l',z',d')$ interlace:
$$
l\le l'\le z\le z'\le d\le d',\qquad l'\le s'\le z'.
$$
Conversely these inequalities recover $s=l+\min(z,s')-l'$ in $[l,z]$ and nonnegative $A,B,C$ by the displayed update. The map from $(s,A,B,C)$ to $(s',l',z',d')$ has absolute Jacobian one. First replace $A$ by $s'$, then replace $s,B,C$ by $l',z',d'$ at fixed $s'$. Also $A+B+C=\sum_i(y_i-x_i)$. Thus a density constant as a function of $s\in[l,z]$ becomes constant in $s'\in[l',z']$, with the interlacing indicator and that exponential weight. At the final step integration over $s'$ gives the factor $y_2-y_1$.

Write $k_n(t)=\mathbf1_{t>0}\,e^{-t}t^{n-1}/(n-1)!$. For increasing triples the one-step kernel is $\det[k_1(y_j-x_i)]$. Indeed the exponentials factor out by rows and columns and the remaining matrix of step functions has determinant one exactly on interlacing triples, zero elsewhere up to boundaries. The $n$-step kernel is $\det[k_n(y_j-x_i)]$. To compose two such kernels, the product is symmetric in the intermediate coordinates. Integrating on their ordered chamber thus gives one sixth the integral over all three coordinates. Expanding both determinants and using ordinary one-dimensional convolution gives the determinant of convolutions, since each relative permutation occurs six times. Direct integration gives $k_1*k_j=k_{j+1}$.

Consequently, writing $y_1<y_2<y_3$ for the terminal triple, we obtain
$$
P_n=\int_{0<z<d}e^{-d}\int_{y_1<y_2<y_3}
 (y_2-y_1)\det[k_n(y_j-x_i)]_{i,j=1}^3\,dy\,dz\,dd,\qquad x=(0,z,d). \tag{1}
$$
The first-step derivation also proves this for $n=1$. Determinant expansions integrated below are absolutely integrable because the remaining factors are at most polynomial in gamma variables and the exponentially weighted shifts.

## 2. Reduction to two spacings

In (1) integrate the third row over $d\ge z$. This replaces it by $e^{-z}k_{n+1}(y_j-z)$. The minor of the last two rows in columns $i<j$, after factoring out $e^{-z}$, is
$$
 (y_j-y_i)k_n(y_i-z)k_n(y_j-z)/n .
$$
Let $U,V,W$ be independent with density $f=k_n$, independent also of a mean-one exponential $Z$. In expanding the first row, assign $U$ to one of the ordered positions and $V+Z,W+Z$ to the other two, in that order, so $V<W$. The determinant sign is positive for $U$ smallest or largest and negative for $U$ in the middle. The factor from the minor is $W-V$ after multiplying by $n$.

Let $a,b$ be the consecutive gaps between the order statistics of the **unshifted** $U,V,W$. The three possible assignments satisfying $V<W$ each have probability $1/6$ conditional on the order statistics. Their contributions to $nP_n$, before that factor, are

| Rank of $U$ before shifting | Signed product of the two differences |
|---|---|
| Smallest | $b(a+Z)$ |
| Middle | $(a+b)(Z-a)$ |
| Largest | $a^2$ if $Z<b$, and $a(Z-a-b)$ otherwise |

For example, in the last row the ordered bottom gap stays $a$ until the upper shifted variable overtakes $U$, and the minor always has factor $a$. Integration over $Z$ gives
$$
nP_n=\tfrac16\,\mathbb E[a+2b+e^{-b}(a-2a^2)]. \tag{2}
$$

## 3. An exact formula with stable large-size bounds

Let $F$ be the distribution function of $f$ and $H(y)=\int_y^\infty e^{y-z}f(z)\,dz$. All remaining integrals are over $0<y<\infty$. Set
$$
 A=\int y f^2F,\quad B=\int y f^2H,\quad
 M=\int y f^2=\frac{(2n-1)!}{2^{2n}((n-1)!)^2},\quad
 D=\int y^2 f^3=\frac{(3n-1)!}{3^{3n}((n-1)!)^3}.
$$
The exact formula is
$$
\boxed{\displaystyle
nP_n=\frac{(9n+9/2)D-3nA+(18n+12)B}{(n+1)(n+2)}.} \tag{3}
$$

For details, $a+2b=3\max(U,V,W)-U-V-W$. Since $(yf)'=(n-y)f$, integration against the density $3fF^2$ of the maximum gives $\mathbb E[a+2b]/6=3A$. For the other term in (2), integrate out the largest point first to get $H$, then use
$$
\int_0^y f(x)((y-x)-2(y-x)^2)\,dx
=[q-2q^2-2n]F(y)+(3-2q)y f(y),\qquad q=y-n .
$$
This follows from the first two truncated gamma moments. The result contributes the integral of this expression times $fH$. With
$$
p=-2y^3/(n+2)+(4n+1)y^2/(n+1)-(2n+3)y,
$$
one has $p'+(n-1)p/y=q-2q^2-2n$ and $H'=H-f$. Integrating $(p fHF)'$ therefore gives
$$
nP_n=\int (3y+p)f^2F+\int ((3-2q)y-p)f^2H .
$$
Put $K=(n+1)(n+2)$ and $\mathcal D_j u=u'+(2(n-1)/y-j)u$. The two polynomial factors are
$$
3y+p=\mathcal D_2 u-3ny/K,\qquad
 (3-2q)y-p=\mathcal D_1 v+(18n+12)y/K,
$$
where
$$
u=\frac{y^3}{n+2}-\left(1-\frac{3}{2(n+1)}+\frac{3}{2(n+2)}\right)y^2,\qquad
v=-\frac{2y^3}{n+2}+\left(2-\frac{3}{n+1}+\frac{6}{n+2}\right)y^2.
$$
Integrating $(u f^2F)'$ and $(v f^2H)'$ now leaves $\int(v-u)f^3$ in addition to the $A,B$ terms in (3). This integral equals $(9n+9/2)D/K$ by $\int y^3 f^3=nD$. All polynomial boundary terms vanish at zero and infinity, including when $n=1$.

Stirling's formula gives $D/n=(2\pi\sqrt3)^{-1}+O(n^{-1})$ and $M=O(\sqrt n)$. Since $0\le A,B\le M$, (3) gives the stated asymptotic.

## 4. Uniform bounds and the finite check

Use subscripts for dependence on $n$. For $n\ge32$,
$$
M_n/n<1/20,\quad 9/100<D_n/n<93/1000,\quad \sup f_n<1/8 .
$$
Here $M_n/n$ is decreasing, as its successive ratio is $(2n+1)/(2n+2)$. The successive ratio for $D_n/n$ is $1+2/(9n(n+1))$, so the product from 32 to infinity is at most $1/(1-2/(9\cdot32))$. Indeed $1+x\le(1-x)^{-1}$ and $\prod(1-x_i)\ge1-\sum x_i$ for these nonnegative terms. The factorial formulas at 32 give $M_{32}/32<1/20$ and
$$
9/100<D_{32}/32< (93/1000)(1-2/(9\cdot32)).
$$
The density maximum is nonincreasing by convolution with $k_1$. At 32 it is $31^{31}e^{-31}/31!<1/8$ by bounding $e^{31}$ below by its series through degree 48.

In particular $B\le M/8$ since $H$ is an integral against a unit exponential kernel. In (3), $9n^2/K>8.2$ for $n\ge32$, while $(9n+9/2)n/K<9$ and $(18n+12)n/K<19$. Thus
$$
 0.58<8.2(0.09)-3/20<nP_n<9(0.093)+19/(8\cdot20)<1. \tag{4}
$$

For $n\ge65$, $1\le t\le n/2$, we have $n-t\ge33$. If $t=1$ then $q_t n/(n-t)\le65/128$. If $2\le t\le n/4$, use $q_t\le3/8$ and $n/(n-t)\le4/3$. For $t>n/4$ we have $q_t\le q_5=63/256$ and $n/(n-t)\le2$. Every case gives
$$
n q_t P_{n-t}<q_t n/(n-t)<0.58<nP_n.
$$
This proves (R2) for all these lengths.

For $1\le n\le64$ there are only 1,024 comparisons. The exact finite sums used in [three_row_exact.py](../three_row_exact.py) are
$$
 T_j=\frac{(2n+j-1)!}{3^{2n+j}((n-1)!)^2j!},\qquad
 A=M-\sum_{j=0}^{n-1}T_j,\qquad B=\sum_{j=0}^{n-1}2^{j-n}T_j.
$$
These follow by integrating the integer-shape gamma tail, $F(y)=1-e^{-y}\sum_{j=0}^{n-1}y^j/j!$ and $H(y)=e^{-y}\sum_{j=0}^{n-1}2^{j-n}y^j/j!$. The maximum exact ratio $q_tP_{n-t}/P_n$ is $18/23$ at $(n,t)=(2,1)$. This completes the three-row proof by (R1) and the edge cases. The general square problem beyond the certified finite range still requires an argument for more rows.
