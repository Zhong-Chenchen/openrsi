# An exact fixed-force growth witness

For every integer $n\ge16$, every phase pair $\theta,\psi$, and both the stationary and travelling profiles in [stationary.md](stationary.md), there is an explicit real perturbation whose instantaneous vorticity $L^2$ norm grows at the rate

$$g_n=n(6n-1)\left(1-\frac1{45n^2-6n+2}\right)
-\frac12\left(1+\frac{45n^2-6n+2}{n^4}\right)>0.\tag{1}$$

The manufactured force is held fixed. The growth rate is $(d/dt)\log\|\delta\omega\|_2$ at the initial time. The result applies to the unprojected linearization and to a perturbation disk $|k|\le7n$. In the latter case its numerical abscissa $\mu_n$ satisfies

$$5n^2<g_n\le\mu_n\le180n^2,\qquad g_n/n^2\longrightarrow6.\tag{2}$$

Thus the order of instantaneous growth follows for the entire family and its phase choices. For $n=16$ and 32 the exact lower bounds are $1519.2797966063513$ and $6111.344929884410$. These do not determine a positive spectral eigenvalue or growth at later times. The two computed numerical abscissae in [stability.md](stability.md) are larger, as expected from maximizing over all perturbations.

## Derivation

Let $q=(0,1)$ and take the phase-bearing profile mode

$$p=(1-6n,3n),\qquad k=p+q=(1-6n,3n+1),\qquad
\omega_p=2n e^{i\psi},\quad \omega_{-p}=2n e^{-i\psi}.$$

Take the only nonzero perturbation coefficients to be

$$v_q=v_{-q}=1,\qquad v_k=-e^{i\psi},\qquad v_{-k}=-e^{-i\psi}.$$

The field is real and $\langle v^2\rangle=4$. Its wavevectors and all base wavevectors lie in $|k|\le7n$ when $n\ge16$. Put $P=|p|^2=45n^2-12n+1$ and $L=|k|^2=45n^2-6n+2$.

For the linearized Euler nonlinearity, the coefficient mapping $v_q$ to output $k$ is

$$A_{kq}=2n(6n-1)(P^{-1}-1)e^{i\psi}.$$

The reverse coefficient is

$$A_{qk}=-2n(6n-1)(P^{-1}-L^{-1})e^{-i\psi}.$$

No other occupied base mode connects any two of $\pm q,\pm k$ for $n\ge16$. Therefore the conjugate-symmetric pair of off-diagonal terms in the Hermitian part is

$$\frac{A_{kq}+\overline{A_{qk}}}{2}
=-n(6n-1)(1-L^{-1})e^{i\psi}.$$

Our sign choice makes its Rayleigh contribution $n(6n-1)(1-L^{-1})$. The damping is $-1$ on $\pm q$ and $-L/n^4$ on $\pm k$, giving the remaining term in (1). The moving-frame advection is skew-adjoint, so it has zero real Rayleigh contribution. This proves the exact instantaneous growth without any eigenvalue solver. The strict lower bound in (2) follows from $n^2\le L\le45n^2$ and direct arithmetic for $n\ge16$.

For the upper bound on the projected Hermitian part, the twelve high base modes have $n\le|p|\le7n$ and $|\omega_p|\le2n$. For $1\le|q|\le7n$, the magnitude of one linearized coupling is at most

$$|\omega_p|\,|p\times q|\left(P^{-1}+|q|^{-2}\right)
\le2n(7+7n).$$

The two low base modes have $|p|=1$ and coefficient magnitude $1/2$, contributing at most $7n+1$ to each row and column sum together. Hence both row and column sums of the nonlinear matrix are at most $168n^2+175n+1$. The damping norm is at most one for $n\ge16$, and the moving-frame term cancels from the Hermitian part. The standard row/column norm bound gives $\mu_n\le168n^2+175n+2\le180n^2$.

## Independent exact check

Run `python3 -B verification/coordinator/stability_witness.py`. The script separately differentiates the original quadratic Fourier convolution in each factor using rational complex arithmetic. It checks two nontrivial rational phase choices at $n=16,32,64,128$, both with and without the complex travelling carrier. It does not import the matrix implementation or an eigenvalue routine. The separate check in `src/stability_force_check.py` confirms force-band cancellation for the corrected carrier at its tested parameter choices.
