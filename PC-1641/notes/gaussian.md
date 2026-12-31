# A finite-separation sign transition under Gaussian filtering

Fix the branch of the [phase construction](stationary.md) with $(\beta,\sigma)=(2,3)$, choosing sines of the two angles nonnegative. For either motion choice and every integer $n\ge16$, take the Gaussian $G(k)=\exp(-|k|^2/(2n))$, i.e. $K=\sqrt n$. The sharp S export is $+3$. The Gaussian S export has the following **certified sign**:

$$
 \Pi_S(G)<0\quad(16\le n\le23),\qquad \Pi_S(G)>0\quad(n\ge24).
$$

This threshold concerns a fixed target and this path of cutoff values. The time-ergodic version has $\Pi_S(G)$ in $(-0.028829,-0.028828)$ at 23 and $(0.794094,0.794095)$ at 24. The static versions lie in $(-0.033388,-0.033387)$ and $(0.792026,0.792027)$.

## Independent initial observation

The separate reviewer commissioned by the project coordinator supplied two programs and a timestamped research log. The three files under [verification/coordinator](../verification/coordinator/log.md) are byte-for-byte copies of that local review. The original paths in the archived transcript refer to its parent workspace. For the self-contained copies run the following here.

~~~sh
python3 -B verification/coordinator/phase_words.py
python3 -B verification/coordinator/direct_sum.py
python3 -B verification/coordinator/direct_sum.py --positive
~~~

They use integer phase labels and a separate direct sum of 1,420 ordered closed quintets at 52 digits. The replay matched every non-timestamp character of the standalone logs. Both motion choices pass 46 sharp cases in total, including 32 corners. The last command found an opposite Gaussian S sign at 16 and the original sign at 32 and 64. Its moving values are about $-9.9909655,2.8290050,2.9766536$. These values prompted the interval calculation below.

## Rational certification

Collect the S export by the squared radius $r$ of the *filtered* leg. In a closed product with factor $N_p w_q(w^2)_t$ and $p+q+t=0$, add its negative to $a_{|p|^2}$ and minus three times its value to $a_{|q|^2}$. Hence

$$
 \Pi_S(G)=\sum_r a_r e^{-r/(2n)}.
$$

The [interval verifier](../src/gaussian.py) uses the [Laurent representation](../src/phase_check.py) before evaluating either phase. Each surviving coefficient has a rational constant part and conjugate equal real coefficients on $e^{\pm i\theta},e^{\pm i\psi}$. This follows from the phase enumeration, since the only phase-sensitive words omit the moving D carrier. Their contributions are rational after substitution of the prescribed cosines. The implementation checks this property, $a_1=3$, the absence of other low radii and $\sum_r a_r=0$ exactly.

For $16\le n<96$, the verifier reduces each positive exponent argument $x$ by repeated halving until $0\le y\le1$. The alternating Taylor sums through degrees 41 and 40 enclose $e^{-y}$ from below and above. Round outward to multiples of $2^{-160}$ and square, rounding outward again, to undo each halving. Multiply intervals by the signed rational shell weights and add exactly. All internal final widths are below $10^{-30}$. The [result table](../results/gaussian.json) stores outward-rounded endpoints in units of $10^{-15}$ and includes all rational shell weights for $n=16$. Run the following with Python 3.10 or newer.

~~~sh
python3 -B src/gaussian.py
~~~

For $n\ge96$ no numerical extrapolation is needed. The sum of absolute Fourier coefficients is bounded by $16n$ for the vorticity, by $17$ for the Euclidean velocity (the high frequencies all have length at least $n$), and by $112n^2$ for its vorticity gradient. These follow by summing the seven cosine amplitudes and using $\max |p|<7n$. Thus $\|\widehat N\|_1\le17\cdot112n^2$. The absolute contribution outside $r=1$ is bounded by

$$
 4\cdot16^3\cdot17\cdot112\ n^5\exp[-(n-4)^2/(2n)].
$$

Its logarithmic derivative $5/n-1/2+8/n^2$ is negative on this range. At 96 the same interval algorithm bounds it by $1/20$, whereas the fundamental alone contributes $3e^{-1/(2n)}>2$. This proves the remaining cases.

## Why the sign changes

At $n=16$ the Gaussian attenuates the $|k|=16$ shell by $e^{-8}$. Its unweighted coefficient is approximately $-51500.8$, so it still outweighs the fundamental. Adjacent large terms of both signs matter. The following sums are for the moving solution, grouped by the squared radius of the filtered leg. They measure spectral allocation and do not classify the five individual input frequencies by locality.

| Squared radius | Contribution to S export |
| --- | ---: |
| 1 | +2.90769970 |
| 256 | −17.27659522 |
| 257–289 | −6.58912613 |
| 290–617 | +10.96705615 |
| Above 617 | −0.0000000090 |

The [grid check](grid.md) used $K=2$, which gives a much smaller high tail than $K=4$ here. This accounts for the difference in observed sensitivity.
