# A transfer bound after removing the known drag

Use the same Gaussian filters, torus, moment assumptions and homogeneous Itô pump as in [the projected budgets](galerkin_tradeoff.md). In particular $H_k=\exp(-|k|^2/(2K^2))$, $G=H^2$, $B=E\langle[H(\omega^2)]^2\rangle$, $S=E\langle(G\omega)\omega^3\rangle$, $Z=E\langle\omega^4\rangle$ and $A=6qM>0$ with $M=E\langle\omega^2\rangle$. The projection cutoff is denoted by $\Lambda$ here to distinguish it from $M$. All transfers below use the projected nonlinear drift when the solver is projected.

## Statement

Let $x=\Pi_S/A$, $y=-\Pi_B/A$ and $m=\max(0,x,y)$. With $\ell_S,\ell_B$ as in the projected budgets, put

$$
\begin{aligned}
 h &= d_0+\lambda-4\alpha(Z+B)/A,\\
 t &= c+r-2\ell_S-8\alpha S/A,\\
 w &= 1+2d-3\ell_B-\lambda-8\alpha B/A.
\end{aligned}
$$

Then $h\ge0$ and
$$
 \boxed{w+3m\ge0,\qquad (t-2m)_+^2\le h(w+3m).} \tag{1}
$$

For exact stationarity the residuals vanish, $d_0=1-p_0$ and $\lambda=R_0/A$. Thus the inputs are equal-time field statistics, the forcing covariance, damping coefficients and, if $D_0$ is eliminated, the global fourth-moment projection correction $p_0$. For unprojected stationary solutions with the required regularity, $p_0=0$. For an arbitrary finite record the residuals contain the measured fluxes, giving an a posteriori test. The test does not infer the sign of either transfer separately.

## Proof

Take $X=\omega(z)$ and $Y=\omega(z+u)$ with independent displacement $u$ distributed by the nonnegative normalized kernel $G$. Set $V=X^2+Y^2$ and $U=XY$. The gradient below translates both points together. Use the Gram matrix on $(V,2U)$ of the bilinear form
$$
 (F,L)\longmapsto (4\alpha E[FL]+3\nu E[\nabla F\cdot\nabla L])/(2A)
$$
with expectation including space, fields and displacement. Polarizing the dissipative derivative of $E[(X+sY)^4]$ as in [the pair identities](white_audit.md) gives
$$
 Q=\frac1A\begin{pmatrix} D_0+R_0&2L_S\\2L_S&3L_B-R_0\end{pmatrix}.
$$
The part from drag alone is known exactly because $E[V^2]=2Z+2B$, $E[V(2U)]=4S$, $E[(2U)^2]=4B$. It equals
$$
 Q_\alpha=\frac{4\alpha}A\begin{pmatrix} Z+B&2S\\2S&2B\end{pmatrix}.
$$
The remaining matrix $Q_\nu$ is a Gram matrix of gradients, hence positive semidefinite. The two budgets give $2L_S/A=c+r-2\ell_S-2x$ and $3L_B/A=1+2d-3\ell_B+3y$. Consequently
$$
 Q_\nu=Q-Q_\alpha=\begin{pmatrix} h&t-2x\\ t-2x&w+3y\end{pmatrix}\succeq0.
$$

Since $x,y\le m$, the least possible absolute off-diagonal entry for these constraints is $(t-2m)_+$ and the largest possible bottom diagonal is $w+3m$. Both extrema can be realized in the matrix simultaneously with $x=\min(m,t/2)$ and $y=m$. This proves (1) and shows it gives the optimal lower bound obtainable from this matrix alone. The optimizing entries may have no realization by a velocity field.

Two alternatives replace $Q_\nu$ by $Q$ (measured loss) and $Q-Q_{\rm mean}$ (centering), where $Q_{\rm mean}=(8\alpha M^2/A)(1,r)^\top(1,r)$. The second is the matrix after removing the unconditional means of $V$ and $2U$. The matrix $Q_\alpha-Q_{\rm mean}$ is a positive multiple of a covariance matrix. Hence any pair feasible for the viscous constraint satisfies the centered and measured constraints in turn. The bound in [the previous note](galerkin_tradeoff.md) additionally uses a wider moment in place of a measured loss. We compare it numerically without claiming a universal ordering between these different input sets.

## Evaluation including degenerate cases

Write $f=\max(0,-w/3)$, $v=w+3f$ and $u=t-2f$. If $u\le0$ or $u^2\le hv$, the smallest admissible $m$ is $f$. Otherwise it is

$$
 f+\frac{2(u^2-hv)}{4u+3h+\sqrt{h(9h+24u+16v)}}.
$$

This follows by solving $(u-2s)^2=h(v+3s)$ on $0\le s\le u/2$. The left side decreases and the right side increases there. At $h=0$ the increment is $u/2$. Direct bisection of (1) provides a separate numerical verification.

## Measured values

Parameters, noise seeds and the Galerkin integrator are described in [the projected study](galerkin_tradeoff.md#measurements). For each run there is one trapezoid-weighted window $[100,600]$ and ten consecutive windows of length 50. The widths are 2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 32 and 40. The table lists all full-window entries with a positive viscous bound. All other entries gave zero.

| Cutoff and time step | $K$ | Lower bound on $m$ | Measured $m$ |
|---|---:|---:|---:|
| 40, 0.01 | 20 | 0.00020593 | 0.058532 |
| 40, 0.01 | 24 | 0.00020882 | 0.045331 |
| 60, 0.01 | 20 | 0.00097190 | 0.058009 |
| 60, 0.01 | 24 | 0.00096786 | 0.045713 |
| 60, 0.01 | 32 | 0.00057637 | 0.029669 |
| 60, 0.01 | 40 | 0.00030796 | 0.020428 |
| 40, 0.005 | 20 | 0.00033554 | 0.057390 |
| 40, 0.005 | 24 | 0.00031139 | 0.044505 |

For the measured, centered and viscous variants, respectively, 1, 2 and 8 out of 36 whole-window values exceeded $10^{-12}$. For the 360 block-width values the counts were 14, 24 and 81. These are overlapping diagnostics of the same paths. The two spatial resolutions share the noise seed, and the half-step run uses another seed. The lower bounds are small relative to the observations and sensitive to resolution. No asymptotic plateau follows from these records.

## Data and checks

[Portable input](../results/pair_moments.csv) contains $B,S,L_B,L_S$ per run, block and width. Block 0 is the whole window. Blocks 1 to 10 are in chronological order. The paired $S$ column uses $G$, so $B$ and $S$ have matching effective filters. The other inputs come from the three stored projected budget JSON files. [All bounds](../results/viscous_bound.json) · [Independent comparison](../results/viscous_check.json)

~~~sh
python3 -B src/viscous_bound.py
python3 -B verification/coordinator/viscous_independent.py
python3 -B verification/coordinator/check.py
~~~

To regenerate the CSV from the original simulation diagnostics use the generation commands in [the projected study](galerkin_tradeoff.md#reproduction), then run the first command with the additional flag --extract. The independent calculation constructs each matrix directly from the signed damping columns, tests its eigenvalues and restores the individual measured transfers before bisection. For the 36 full-window inputs it also reads the separate previous budget tables. The maximum absolute root difference for the 1,188 comparisons was $7.96\times10^{-15}$. The nine spectra and direct convolution controls in the accompanying suite check the underlying FFT diagnostics on selected samples.
