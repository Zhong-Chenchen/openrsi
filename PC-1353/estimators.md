# What reassignment can change

Fix all pin positions $P$, temperature and a set of tracked mobile identities. For a lag $h$ define $Z_i=|X_i(t+h)-X_i(t)|^2/(d/2)^2$ using unwrapped trajectories, and let $A_i,B_i$ be indicators of the same region at the two ends. A region can be either of the near and far sets defined by distance to $P$. The statistic comparing all qualifying particle–origin pairs pools numerators and denominators.

## Reversible null

Suppose the conditional path law at fixed $P$ is stationary and invariant under time reversal. Let $M_A=\sum_i E[A_i Z_i\mid P]/\sum_i E[A_i\mid P]$, and define $M_B$ using $B$ with both denominators positive. Then

$$
M_A(h;P)=M_B(h;P).
$$

Indeed, reversing the path exchanges the two indicators and preserves $Z_i$, even for paths with periodic windings. This gives equality of each pair of expectations. A trajectory sampled at a fixed equilibrium time with its initial membership also has this same ratio of expectations. The statement extends to the difference of near and far MSDs for each $P$, and to any common weighting of the pin layouts. A finite-record ratio has a random denominator. The complete pooled estimators themselves have the same distribution under reversing a symmetric origin grid, conditional on both being defined. There is no need for independence of origins or particles.

For equilibrium random-scan Metropolis the one-step proof uses the symmetry of the trial displacement and the fixed distribution of mobile identities. Multiplying the off-diagonal transition density by the Gibbs density gives the symmetric proposal factor times $\min(e^{-\beta U(x)},e^{-\beta U(y)})/\mathcal Z_P$. Rejections are diagonal. Taking a fixed number of powers preserves detailed balance. A separately specified finite warm-up gives no proof of equilibrium.

## Boundary crossings in a finite sample

Write $n_A=\sum A_i$, $n_B=\sum B_i$ with the sums now including all chosen origins. The exact endpoint effect is

$$
\widehat M_B-\widehat M_A=
\frac{\sum (B_i-A_i)(Z_i-\widehat M_A)}{n_B}.
$$

To see this, substitute $\sum A_i(Z_i-\widehat M_A)=0$ in the numerator. Only entrants and leavers contribute. The centring includes the change of denominator. Taking the difference of the two region identities gives the complete relabelling contribution to the signed excess. The identity holds without equilibrium, reversibility, or a particular interaction.

The fixed cohort across **later** time origins instead uses membership at an earlier reference time $t_0\le t$ for the segment $[t,t+h]$. Reversal puts the label **after** that segment. Stationarity alone does not turn this into membership at $t$ or $t+h$. Selecting only particles that stay in a region over the window or computing distances from time-averaged positions also changes the conditioning event. The source notes that changing membership as particles move could affect a long-time comparison. A distinction between these implementations is essential to test that suggestion. [EPJ Special Topics §5.3](https://kops.uni-konstanz.de/server/api/core/bitstreams/b23ca6ed-1761-4d48-9a9b-458d44c51330/content)

## Motion and occupancy budgets

Let a sample be a mobile identity and one admissible start time. It belongs to band $r$ at that time and has squared displacement $Z$ over the specified lag. All samples, including those that leave the band, stay in that denominator. For any mutually exclusive, exhaustive partition $s$ of the trajectories and any common constant $c$ within a realization, define

$$
C_s(c)=\frac{\sum_{N,s}(Z-c)}{n_N}-\frac{\sum_{F,s}(Z-c)}{n_F}.
$$

Summing yields $\Delta=M_N-M_F$ because $\sum_s \#(r,s)=n_r$. Changing the baseline shifts the individual terms by $-c(p_{Ns}-p_{Fs})$. Report both $c=0$ (raw displacement sum) and $c=M_F$ (motion beyond the common far mean). A positive raw contribution can come entirely from a larger number of marked windows. A more conservative check is that **at most** $\sum_{N,s}Z/n_N$ of a positive excess could be removed by reducing only those near-window squared displacements, keeping every other term fixed and all new squares nonnegative. This bookkeeping bound does not bound a dynamical intervention that also affects other windows.

The occupancy partition in [joint.py](src/joint.py) uses the highest applicable category in this order, evaluated at every stored frame including endpoints.

1. The mover ever forms an isolated 5–7 component.
2. The mover ever belongs to a connected matched 2+2 component.
3. The mover has non-sixfold coordination at some sample.
4. The mover is always sixfold at the sampling resolution.

The same calculation is repeated at one sample per Brownian time. A separate two-way partition asks whether the set of Delaunay neighbours at the final endpoint differs from the original one. A sixfold mover can change neighbours. A mover whose neighbours return to their original identities can have undergone intermediate swaps. The history records changes visible every four sweeps. Faster changes can be missed.

For each mover use its initial Delaunay neighbours, including pins. With unwrapped displacement $u_i$, neighbour mean $v_i$, and $w_i=u_i-v_i$,

$$
|u_i|^2=|w_i|^2+|v_i|^2+2w_i\cdot v_i.
$$

The reported cage, collective and cross terms divide these three by $(d/2)^2$. The identity is checked sample by sample. To diagnose local deformation let $x_{ij}$ be the minimum-image initial bond and $y_{ij}=u_j-u_i$. The least-squares linear gradient $G$ minimizes $\langle |y-Gx|^2\rangle_j$, hence $G=\langle yx^T\rangle\langle xx^T\rangle^{-1}$. A singular bond matrix fails the check. Report the minimum mean residual in the same MSD units, squared deviatoric strain measure $(G_{11}-G_{22})^2+(G_{12}+G_{21})^2$ and squared trace $(\mathrm{tr}\,G)^2$. These are diagnostics of change, including thermal motion. The linearized strain measures do not establish stress relaxation or partition the MSD. [Pilot budget](results/joint_pilot.csv)
