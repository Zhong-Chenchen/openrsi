# Trapezoids at every attractive coupling

The comparison is true for every simple quadrilateral of area one with a pair of parallel sides, strictly unless it is a square.

## Rectangle calibration

Write $k_L$ for the positive root of $k_L\tanh(k_L L/2)=\beta$, $q=k_1$ and $K(L)=k_L^2/\beta$. The separated positive eigenfunction on an interval centered at zero is $\cosh(k_L x)$. The energy on the unit square is $-2q^2$.

Two elementary facts will be used. With $t=k_L L/2$, one has $L=2t\tanh t/\beta$ and $K(L)=\beta\coth^2t$. Consequently

$$
-\frac{d K}{d\log L}=\frac{2\beta\coth^2t}{1+\sinh(t)\cosh(t)/t}
$$

is positive and strictly decreasing with $L$, because $t$ increases with $L$ and $\sinh(t)\cosh(t)/t$ strictly increases. Strict convexity in $\log L$ gives $K(H)+K(1/H)\ge 2K(1)$ with equality exactly at $H=1$. Also $K(L)-2/L=\beta(\coth^2t-\coth(t)/t)$ is increasing. Its derivative in $t$, multiplied by $t^2\sinh^2(t)/(\beta\coth t)$, is $\sinh^2 t+t\tanh t-2t^2\ge0$ by $\sinh^2 t\ge t^2+t^4/3$ and $\tanh t\ge t-t^3/3$. The latter follows by differentiating and using $\tanh^2t\le t^2$.

## A paired side inequality

Choose coordinates so the bases are at $y=\pm H/2$ and the middle section is centered. Write $W=1/H$. The two remaining sides are $x=\pm(W/2+s_\pm y)$, where $s_+$ and $s_-$ can differ and have arbitrary signs subject to positive base lengths. Take $b=k_H$, $g(y)=\cosh(by)$ and $u(x,y)=\cosh(ax)g(y)$ with $a>0$. This function solves $\Delta u=(a^2+b^2)u$ and the Robin condition on the bases. The difference between the numerator of the Rayleigh quotient and $-(a^2+b^2)\|u\|_2^2$ is therefore the sum of the two side integrals of $u(\partial_\nu u-\beta u)$.

On a side of slope parameter $s$, write $l=\sqrt{1+s^2}$ and $z=aW$. Adding the integrands at $y$ and $-y$ for $0\le y\le H/2$, including the length element and dividing by $g(y)^2$, gives

$$
 [a\sinh z-\beta l\cosh z]\cosh(2asy)-\beta l
 - s b\tanh(by)\sinh z\sinh(2asy).
$$

Replacing $l$ by 1 increases the expression strictly if $s\ne0$. Define $D=a\sinh z-\beta\cosh z$. It suffices that

$$
 D\le\beta,\qquad aD\le (2\beta/H)\sinh z.\tag{1}
$$

Indeed, if $D\le0$ all terms have the desired sign. Otherwise bound the first two terms by $D[\cosh(2asy)-1]$. Use $\cosh(2v)-1=\tanh(v)\sinh(2v)$, $\tanh(a|s|y)\le a|s|y$, and $b\tanh(by)\ge 2\beta y/H$ by concavity. The last term absorbs the bound by (1). Equivalently (1) asks that

$$
 a\le k_W,\qquad a^2/\beta\le a\coth(a/H)+2/H.\tag{2}
$$

## Choosing the rates

For $H\le1$, take $a=k_W$. Then $D=\beta$ and $a/\sinh(aW)\le H\le 2/H$, as needed. The rectangle calibration finishes this case.

For $H\ge1$, set $a^2=2q^2-b^2$, so $q\le a\le k_W$ by the calibration. If $1\le H\le2$, then

$$
 a^2/\beta=K(1)+K(1)-K(H)\le K(1)+2-2/H.
$$

Since $v\coth(v/H)$ is increasing in $v$ and $d[q\coth(q/H)]/dH\le1$,

$$
 a\coth(a/H)+2/H\ge K(1)+H-2+2/H\ge K(1)+2-2/H.
$$

The two ranges overlap at $H=2$, and the non-strict inequalities above remain valid at that endpoint. For $H\ge2$ we have a second trial, $u=g(y)$ alone. The section length is affine in $y$ and has even part $W$. Integration gives the exact quotient $-b^2-\beta(\sqrt{1+s_+^2}+\sqrt{1+s_-^2})/W$. Thus the comparison holds whenever $a^2/\beta\le2H$. Otherwise,

$$
 2H < a^2/\beta \le 2K(1)-\beta
 = q(\cosh q+3)/\sinh q = K(1)+2q/\sinh q.\tag{3}
$$

This forces $q>5/2$. Indeed $4\sinh q-q(\cosh q+3)$ starts at zero and its derivative is $\sinh q\,(3\tanh(q/2)-q)$, nonnegative up to $5/2$ by concavity and $e^{5/2}>11$ (sum the series through order five). In this larger range $q^2(\cosh q+3)<2\sinh^2q$. After dividing the difference by $q^2$, the series is bounded below by $-2+q^2/6+17q^4/360>0$ because all higher coefficients are positive, from $4^j>(2j)(2j-1)$ for $j\ge 2$. Hence (3) implies $H<\sinh q/q$. Now

$$
 a^2/\beta\le K(1)+2q/\sinh q < K(1)+2/H
 \le a\coth(a/H)+2/H,
$$

where the last inequality uses $a\ge q$ and $H\ge2$. This proves (2) in the remaining range.

Every nonzero slope gives strict improvement in either trial. Rectangles have already been compared strictly unless square. The argument relies on a pair of parallel sides for the common integration interval. No assertion about the general case follows from the paired side calculation alone.

The interval parametrization is valid for every nondegenerate simple quadrilateral with two opposite parallel sides. Its side lengths are positive at both bases and hence throughout the interval. A nonzero side slope makes the paired residual strictly negative on a set of positive measure. For the vertical-only trial, its exact quotient is strictly below the threshold when either slope is nonzero. These strict inequalities include the case where a rate condition holds with equality.
