# Projection-corrected transfer bound and measured budgets

The earlier [finite-scale bound](finite_tradeoff.md) applies to the unprojected stationary equation. Here the same idea is extended to a Galerkin-projected nonlinearity and to a finite weighted collection of fields. The latter statement is an exact algebraic consistency relation for the measured transfers and residuals. It does not identify a finite record with a stationary ensemble.

## Definitions

Let $P_\Lambda$ project onto a finite Fourier disk. Let $\omega$ be any probability distribution on real mean-zero fields in this disk with the displayed moments and transfers finite, or any finite weighted collection of such fields. Let $N=-u\cdot\nabla\omega$ and use the actual projected drift $P_\Lambda N$ in **all** exports in this note. For the continuous Galerkin SDE, the forcing is additive and spatially homogeneous with Fourier covariance rates $q_p\ge0$, $q=\sum_pq_p>0$, the uniform drag is $\alpha\ge0$, and $\nu>0$. For an arbitrary collection of fields, the following Itô pumps are computed from that prescribed covariance and the empirical moments. Normalize spatial averages to one and write the collection average as $E$.

Use $H_k=e^{-|k|^2/(2K^2)}$, $G=H^2$, the functionals $B_H=E\langle[H(\omega^2)]^2\rangle$ and $S_G=E\langle(G\omega)\omega^3\rangle$, and their projected nonlinear exports $\Pi_B,\Pi_S$. Put

$$\begin{gathered}
M=E\langle\omega^2\rangle,\quad A=6qM,\quad
c=q_G/q,\quad r=M_G/M,\quad \delta=1-c,\\
d=\frac{\sum_{p,k}q_pm_kG_{p+k}}{qM},\quad
e=2(1-c-r+d),\quad
F_B=B_{H_{\sqrt2 K}}/M^2.
\end{gathered}$$

The pump rates are $I_B=2qM+4qMd$ and $I_S=3qM(c+r)$. Let $L_B,L_S$ denote the negatives of their signed drag-plus-viscosity tendencies, with no assumed signs individually. Define

$$\begin{gathered}
D_0=4\alpha E\langle\omega^4\rangle+3\nu E\langle|\nabla(\omega^2)|^2\rangle,\quad
R_0=4\alpha B_H+3\nu E\langle|\nabla H(\omega^2)|^2\rangle,\\
d_0=D_0/A,\quad \lambda=R_0/A,\quad \xi=d_0-1,\quad
\Pi_0=-4E\langle\omega^3P_\Lambda N\rangle,\quad p_0=\Pi_0/A,\\
\ell_0=(A-\Pi_0-D_0)/A,\quad
\ell_B=(I_B-\Pi_B-L_B)/A,\quad
\ell_S=(I_S-\Pi_S-L_S)/A.
\end{gathered}$$

Thus $\xi=-p_0-\ell_0$. The full fourth-moment nonlinear transfer $\Pi_0$ is generally nonzero after Galerkin projection. The residuals vanish for an exact stationary Galerkin law with the stated Itô pumps and sufficient integrability.

## The finite-collection theorem

Assume $0<r<1$, $M>0$ and $d_0>0$. Define

$$\begin{gathered}
w=(1-r)^2\min\{1,(\mathrm e/2)\log(1/r)\},\quad
\kappa=F_B/(2w),\quad h=\kappa+2/7,\\
E_*=e+\xi+4\ell_S-3\ell_B,\quad
R=(r-\delta-\xi-2\ell_S+2E_*/7)_+,\\
z_0=\frac{2R^2}{d_0+2hR+\sqrt{d_0^2+4d_0hR+4\kappa R^2}}.
\end{gathered}$$

Then

$$\boxed{\frac{\max\{0,\Pi_S,-\Pi_B\}}{A}
\ge\left(\frac{z_0-E_*}{7}\right)_+.}\tag{1}$$

No stationarity is used in this finite-collection form. The residuals contain the same measured exports as the left side, so (1) is an a posteriori consistency relation for an individual data record. It is a predictive bound for a stationary Galerkin ensemble once its projected full-moment export and the required field statistics are specified.

For an exact stationary Galerkin law, $\ell_0=\ell_B=\ell_S=0$, $d_0=1-p_0$, $E_*=e-p_0$ and $R=(r-\delta+5p_0/7+2e/7)_+$. Equation (1) then needs the one explicit global projection correction $p_0$. Setting $p_0=0$ recovers the previous unprojected theorem.

## Proof

Use an independent displacement with the positive Gaussian kernel $G$ and set $X=\omega(x)$, $Y=\omega(x+h)$, $V=X^2+Y^2$, $J=(X-Y)^2$. Define

$$\mathcal D(F,L)=4\alpha E_h[FL]+3\nu E_h[\nabla F\cdot\nabla L].$$

The same polarization as in [white_audit.md](white_audit.md) gives the exact dissipation identities

$$\frac{\mathcal D(V,V)}{2A}=d_0+\lambda,\quad
\frac{\mathcal D(V,J)}{2A}=d_0+\lambda-2L_S/A,\quad
\frac{\mathcal D(J,J)}{2A}=d_0-4L_S/A+3L_B/A.\tag{2}$$

These use the damping derivatives themselves, so they remain valid for a finite collection and for projected dynamics. Set $s=2\Pi_S/A$, $b=3\Pi_B/A$, and $D=\mathcal D(J,J)/(2A)$. Substituting the pumps and the residual definitions in (2) yields

$$D=E_*+2s-b\ge0,\qquad
(\delta+\lambda-r+s+\xi+2\ell_S)^2\le(d_0+\lambda)D.\tag{3}$$

The second inequality is Cauchy–Schwarz for $\mathcal D$. The increment-dissipation argument and Gaussian Parseval estimate in [finite_tradeoff.md](finite_tradeoff.md), neither of which uses stationarity, give $\lambda\le\kappa D$. With $m=\max\{0,\Pi_S/A,-\Pi_B/A\}$, $s\le2m$ and $-b\le3m$, so $D\le z=E_*+7m$. Consequently

$$r-\delta-\xi-2\ell_S\le\kappa z+2m+\sqrt{z(d_0+\kappa z)}.$$

Using $m=(z-E_*)/7$ gives $R\le hz+\sqrt{z(d_0+\kappa z)}$. The right side increases from zero, and its inverse is $z_0$ above. Since $z\ge z_0$, (1) follows even when $E_*$ is negative.

For a finite sampled trajectory, $\ell_B,\ell_S,\ell_0$ also include endpoint changes, the realized stochastic forcing fluctuation, time discretization and snapshot quadrature. Treating them as zero would impose stationarity on the sample. The exact identity $\xi=-p_0-\ell_0$ displays the distinction between the projection defect and that finite-record residual.

## Measurements

The trajectories are the previously saved forced annulus simulations with $q=2$, $\nu=0.003$, $\alpha=0.04$, forcing $4.5\le |k|\le5.5$, and $100\le t\le600$. The M=40 and M=60 records have step $0.01$ and seed 164101. The half-step M=40 record has step $0.005$ and independent seed 164102. These are finite Galerkin controls with a short scale separation.

The wider-filter fourth moment was computed from every recorded field on a separate square grid larger than $4M$ and compared with the previously recorded $B_H$ on the standard grid larger than $5M$. The normalization, moment estimates and corrected Gram slack were evaluated from the same trapezoidal time weights. Ten 50-unit blocks are saved alongside each whole-window average. The absolute comparison error for $B_H$ is below $4\times10^{-12}$ on the three records. The full raw snapshots and diagnostic archives remain local, while [nine representative spectra](../results/galerkin_snapshot_fixture.npz), compact output data, generator, parameters, [input hashes](../results/galerkin_input_sha256.txt) and replay commands are included.

The whole-window lower bound (1) is zero for every one of the 12 reported Gaussian widths in each of the three records. Keeping $R_0$ and the measured quartic moments gives [a stronger condition](viscous_bound.md) with positive values on eight of the 36 full-window rows. The measured projected $S_G$ export is positive at several widths. At $K=16$, for instance, M=40 gives $c=0.90193$, $r=0.87469$, $e=0.04410$, $F_B=2.95122$ and $\Pi_S/A=0.07573$. M=60 gives $r=0.87564$, $e=0.04381$, $F_B=2.91124$ and $\Pi_S/A=0.07412$. These two paths share the same noise seed, and the agreement is a resolution comparison rather than an independent-sample uncertainty estimate.

The global terms make the distinction between projection and finite-window imbalance visible. For M=40, $p_0=-0.0051541$, $\ell_0=-0.0174394$ and $d_0=1.0225935$. For M=60, $p_0=-0.0002376$, $\ell_0=0.0129702$ and $d_0=0.9872675$. The signs follow the export convention above. In these records the finite-window residual is larger than the mean projection correction. A nonzero residual is expected from a finite stochastic record and does not by itself diagnose a solver error.

At $K=16$, the ten 50-unit block values of $\Pi_S/A$ have descriptive standard errors 0.00189 for M=40, 0.00137 for M=60 and 0.00251 for the independent half-step record. These are the sample standard deviations of the block ratios divided by $\sqrt{10}$, with no independence assumption verified. The M=40 block values of $\ell_S$ range from $-0.09255$ to $0.06788$, compared with the whole-window value $-0.01509$. The normalization in each block uses that block's own $A$.

At M=40, $K=32$, the corrected normalized Gram slack in (3) is $0.050379$ while the value obtained by inserting the same measured fluxes into the uncorrected stationary expression is $0.040348$. Both are positive. The two values are different diagnostic quantities, and the corrected one is the exact finite-collection expression. The raw estimates do not determine an asymptotic cascade plateau.

At individual saved snapshots, applying the uncorrected stationary expression gives negative slack in 874 of 12,012 M=40 comparisons, 667 of 12,012 M=60 comparisons and 2,066 of 24,012 half-step comparisons. The corrected slack is positive for all of these comparisons. For the included M=60 snapshot at $t=350$, $K=40$, the uncorrected slack is $-0.0173334$ and the corrected slack is $0.0180448$. An individual snapshot does not satisfy the stationary ensemble budget, so this is a check of the need for the residual terms rather than a test of the stationary theorem. [Full scan](../results/galerkin_snapshot_scan.json)

## Reproduction

The following optional commands regenerate the full snapshot and diagnostic archives from rest. They take substantial time and disk space. Set `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, `MKL_NUM_THREADS` and `NUMEXPR_NUM_THREADS` to one before running them. The simulator refuses to overwrite a completed run.

```sh
python -B src/dns_states.py --name base --duration 600 --interval 0.5 --M 40 --alpha 0.04 --nu 0.003 --dt 0.01 --q 2 --seed 164101 --kmin 4.5 --kmax 5.5
python -B src/dns_states.py --name fine60 --duration 600 --interval 0.5 --M 60 --alpha 0.04 --nu 0.003 --dt 0.01 --q 2 --seed 164101 --kmin 4.5 --kmax 5.5
python -B src/dns_states.py --name halfdt --duration 600 --interval 0.25 --M 40 --alpha 0.04 --nu 0.003 --dt 0.005 --q 2 --seed 164102 --kmin 4.5 --kmax 5.5
python -B src/budgets.py .private/dns/base.npz .private/dns/base_diag.npz
python -B src/budgets.py .private/dns/fine60.npz .private/dns/fine60_diag.npz
python -B src/budgets.py .private/dns/halfdt.npz .private/dns/halfdt_diag.npz
```

Given those archives, the following commands save the whole-window and ten block results in JSON.

```sh
python -B src/galerkin_tradeoff.py .private/dns/base.npz .private/dns/base_diag.npz results/galerkin_tradeoff_base.json
python -B src/galerkin_tradeoff.py .private/dns/fine60.npz .private/dns/fine60_diag.npz results/galerkin_tradeoff_fine60.json
python -B src/galerkin_tradeoff.py .private/dns/halfdt.npz .private/dns/halfdt_diag.npz results/galerkin_tradeoff_halfdt.json
python -B src/galerkin_snapshot_scan.py
python -B verification/coordinator/extract_galerkin_fixture.py
python -B verification/coordinator/galerkin_independent.py
```

The independent check compares the stored estimates with the earlier budget summaries, checks the scalar root by bisection, and compares a synthetic sparse field's wider-filter result with direct Fourier convolution. It also recomputes all 12 filtered square moments for the nine included spectra on a two-sided complex FFT grid, with maximum discrepancy $2.31\times10^{-12}$ against the stored diagnostics. The source is `src/dns_states.py`; original generation parameters and limitations are in [dns_states.md](dns_states.md). The locally stored full records are required to regenerate every reported time average.
