# Reproducible stochastic Galerkin trajectories

This is a numerical control for PC-1641. The [generator](../src/dns_states.py) advances finite-dimensional Navier–Stokes dynamics. The stored quadratic balances test its normalization, forcing and time discretization. Quartic transfers require separate diagnostics. A single run from rest includes a transient.

## Equation and convention

On the $2\pi$ torus, $\omega(x)=\sum_k w_k e^{ik\cdot x}$ with $w_0=0$, $w_{-k}=\overline{w_k}$, and $0<|k|\le M$. Averages are per unit area. For the independent half of the disk, $H=\{k_y>0\}\cup\{k_y=0,k_x>0\}$, the solver implements

$$
dw_k=[(P_M N)_k-(\alpha+\nu |k|^2)w_k]dt+dW_k,\quad
N=-u\cdot\nabla\omega,\quad
\widehat u_k=i(k_y,-k_x)w_k/|k|^2.
$$

Real inverse FFTs transform $u_x,u_y,\partial_x\omega,\partial_y\omega$ together. For $M=40$ the grid is $125^2$. A quadratic product has coordinate support up to $2M$. Any wrapped frequency has at least one coordinate displacement $n$, while a genuine output in the retained disk can differ from an input sum by at most $3M$ in either coordinate. Choosing $n>3M$ therefore makes projection alias-free. The [higher-product test](grid.md) explains the larger grids required in subsequent quartic diagnostics. In particular the solver evolves $P_MN$ and discards the exterior nonlinear outputs.

The circle $4.5\le |k|\le5.5$ contains 28 signed modes, including both partners of each of $F=14$ independent pairs. The prescribed $q=2$ means $\sum_k\mathbb E|dW_k|^2=q\,dt$. Each time step of length $h=0.01$ consists of an additive half-time Gaussian kick, a full deterministic classical RK4 step and a new independent half-time kick. In a kick, each driven complex mode in $H$ receives $\delta_k=\sigma(g_k+i g'_k)$ with independent standard real normals and $\sigma^2=qh/(8F)$. Indeed, summing $2\sigma^2$ over $2F$ signed modes and two kicks gives $qh$. On each kick PCG64 (seed 164101) supplies the real vector first, then the imaginary vector, with modes in lexicographic $(k_x,k_y)$ order. This splitting treats the Gaussian increments exactly at the kick times. The finite step introduces a splitting error in the drift–noise coupling. Order-four refinement below tests the deterministic integrator alone.

## Integrated energy and enstrophy checks

For $a_k=|k|^{-2}$ and $a_k=1$, respectively, $Q_a=\sum_{k\in H} a_k |w_k|^2$ equals $E=\langle |u|^2\rangle/2$ and $Z=\langle\omega^2\rangle/2$. Orthogonal projection preserves the two instantaneous quadratic cancellations. For enstrophy, $-\langle u\cdot\nabla(\omega^2/2)\rangle=0$. For energy, integrate by parts with $(-\Delta)^{-1}\omega$ and use that $u$ is tangent to its level sets. The stage damping rate is

$$
D_a=-2\sum_{H}a_k(\alpha+\nu |k|^2)|w_k|^2.
$$

It is integrated with the same RK weights $(1,2,2,1)/6$ as the deterministic step. Every kick contributes its full jump

$$
J_a=\sum_{H} a_k\left[2\operatorname{Re}(\overline{w_k}\delta_k)+|\delta_k|^2\right].
$$

The pre-kick value enters each cross term. Over $n_s=T/h$ steps the mean input is $4n_s\sigma^2\sum_{H\cap\mathrm{ring}}a_k$, giving $Tq/2$ for $Z$ and $Tq/2$ times the ring mean of $|k|^{-2}$ for $E$. The square term alone has variance $8n_s\sigma^4\sum_{H\cap\mathrm{ring}}a_k^2$ by independence and $\mathrm{var}(g^2)=2$. Its standard deviation describes only that term. The cross terms have zero conditional mean and fluctuate with the evolving spectrum. In a single realization they can materially shift the total input.

The reported signed defect is $Q_a(T)-Q_a(0)-\sum D_a\,dt-\sum J_a$ with the RK quadrature just described. Both the maximum and sum of absolute one-step defects are retained. A small defect constrains deterministic time integration and floating-point accounting. It places no bound on stationary bias from a finite disk, splitting or a finite averaging period. The two recorded CFL proxies are the maxima over all stage grid points of $hM\sqrt{u_x^2+u_y^2}$ and $hn(|u_x|+|u_y|)/(2\pi)$, respectively.

## Reproduction

Use Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, one FFT worker and the commands below from this repository. The original Linux run used the Swift Conda environment. The memory limit is 512 MiB of virtual address space per invocation. If the results already exist, choose a fresh output basename. This code refuses to overwrite a completed run.

~~~sh
mkdir -p .private/dns
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 TMPDIR=.private/dns
prlimit --as=536870912 nice -n 12 python -B src/dns_states.py --check
prlimit --as=536870912 nice -n 12 python -B src/dns_states.py --name pilot
prlimit --as=536870912 nice -n 12 python -B src/dns_states.py --name base --duration 600 --interval 0.5 --M 40 --alpha 0.04 --nu 0.003 --dt 0.01 --q 2 --seed 164101 --kmin 4.5 --kmax 5.5
~~~

Each NPZ contains a complex128 array named **w**, indexed by time then $k_x+M,k_y+M$, along with **t** and the eight parameter scalars. Entries outside the disk and the mean mode are identically zero. Frames include both endpoints. The companion JSON records integrated budgets, software versions, runtime, source digest and CFL. The current streaming implementation keeps raw complex128 frames in a local file and atomically replaces a progress record every 20 snapshots. To resume after interruption, rerun the same command with the extra argument **--resume**. The code checks the source and numerical libraries, parameters, grid, duration, stride and the digest of the checkpoint frame, then restores the PCG64 state and budget accumulators. The large trajectories remain local.

## Controls and pilot

The complex random disk with $M=7$ exercises modes adjacent to the cutoff and both axes. Explicit summation of $\sum_{p+r=k}(p_y r_x-p_x r_y)w_p w_r/|p|^2$ agrees with the $24^2$ retained FFT coefficients to $2.01\times 10^{-16}$. Doubling the grid changes those coefficients by at most $6.21\times 10^{-17}$. For a single Laplacian eigenspace $|k|=5$, advection vanishes identically. The one-step solution with two forced kicks is $R_4(-h(\alpha+25\nu))(w+\delta_1)+\delta_2$, where $R_4$ is the fourth-degree Taylor polynomial of the exponential. Maximum deviation is $2.97\times10^{-17}$ or less. The two unforced Euler solution differences at $T=0.4$ for $h=0.04,0.02,0.01$ have ratio 15.994. These tests cover a single input and one shell control. [Numerical checks](../results/dns_states_checks.json)

The [pilot](../results/dns_states_pilot.json) starts from zero with $\alpha=0.04,\ \nu=0.003$. Over $0\le t\le10$ its integrated quadratic balances are

| Quantity | Final | Actual input | Expected input | Signed damping | Signed defect |
| --- | ---: | ---: | ---: | ---: | ---: |
| E | 0.25281925 | 0.51690017 | 0.37984085 | −0.26408093 | $3.29\times10^{-10}$ |
| Z | 5.87575800 | 13.50454507 | 10.00000000 | −7.62878716 | $9.50\times10^{-8}$ |

The integrated $Z$ kick consists of 9.98300605 from squared increments plus 3.52153902 from the pre-kick cross terms. Replacing the realized input by its mean on this short transient would give a large apparent imbalance.

## A solvable stochastic control

With forcing only at $|k|=5$ and the initial field in that eigenspace, the solution stays there. Put $\lambda=\alpha+25\nu$, $x=\lambda h$, $R=R_4(-x)$ and $q_k=q/(2F)$. The continuous stationary variance per signed mode is $q_k/(2\lambda)$. The split recurrence has variance update $V_{j+1}=R^2V_j+(1+R^2)q_k h/2$. For $|R|<1$ the relative bias is therefore

$$
\frac{V_\infty}{q_k/(2\lambda)}-1=x\frac{1+R^2}{1-R^2}-1=\frac{x^2}{3}+O(x^4).
$$

For $\lambda=0.115$, the biases at $h=0.02,0.01,0.005$ are $1.76333\times10^{-6},4.40833\times10^{-7},1.10208\times10^{-7}$. Since $x$ is small, direct evaluation with decimal arithmetic avoids cancellation. This result checks the combined kick and drift convention in a solvable linear case. The multi-radius annulus can generate other modes by advection, so its stationary bias requires a separate step-size study.

## Main path through time 600

The [main run](../results/dns_states_base.json) started from rest with the same parameters and Brownian stream as the pilot. All 60,000 steps were finite. The maxima of $hM|u|$ and the grid CFL were 1.19274 and 0.77235. The 21 shared frames agreed bit for bit. The path includes its initial transient.

| Quantity | Final | Actual input | Expected input | Signed damping | Signed defect |
| --- | ---: | ---: | ---: | ---: | ---: |
| E | 0.24422726 | 23.06201530 | 22.79045093 | −22.81778857 | $5.24\times10^{-7}$ |
| Z | 3.30216977 | 606.76670934 | 600.00000000 | −603.46463777 | $9.82\times10^{-5}$ |

The [streaming audit](dns_states_audit.md) checked each of the 1,201 full spectra and regenerated the Gaussian squared increments. Replay differed by $1.67\times10^{-13}$ for E and $1.36\times10^{-12}$ for Z. Trapezoidal damping on the saved snapshots differed from the stage integrals by −0.01526 and −0.41957. Thus coarse diagnostic sampling has a measurable effect on the budget even when the integration residual is small. Modes $|k|\ge 32$ accounted for 2.015% of trapezoidally integrated viscous enstrophy dissipation. This is a resolution diagnostic at one cutoff. [Main audit](../results/dns_states_base_audit.json) · [Pilot audit](../results/dns_states_pilot_audit.json) · [UTC log](dns_states_log.md)
