# Exact triad and curvature diagnostics for the lowest modes

This note concerns a finite periodic system with unit box wavenumber, integer `kf >= 2`, and a divergence-free velocity field. It is an exact identity for the stated geometry; it is not an asymptotic closure or a claim of convergence. The six-force-mode geometry, absence of two-forced-mode low interactions, and broad LL/LF/FF/LH/FH/HH decomposition are already described by Alexakis and Brachet, [arXiv:1812.06294](https://arxiv.org/abs/1812.06294), secs. 4.1 and 4.3. Here **F denotes the velocity amplitudes at forced wavevectors**, not the externally prescribed force amplitudes. The field at those wavevectors need not be Beltrami even when the external force is.

Use Fourier series `u(x) = sum_k u_k exp(i k.x)`, `k.u_k = 0`, and `P_k v = v - k(k.v)/|k|^2`. On a nonzero target `k`, the nonlinear right-hand side is

```text
N_k = -i P_k sum_{p+q=k} (u_p . q) u_q.
```

Every physical integer pair is counted once in the ordered sum; no modular wrap or aliasing is used. Define `L={0<|p|<=kf-1}`, `F={+/-kf e_1,+/-kf e_2,+/-kf e_3}`, and `H` as all other retained nonzero modes. Label the six symmetrized contributions `LL,LF,FF,LH,FH,HH`. Their complex amplitudes add to `N_k`; their squared moduli **do not** generally add to `|N_k|^2`. In particular, with the derivative `D_k = N_k - nu |k|^2 u_k + P_k f_k`, the direct curvature denominator is `mean |D_k|^2` and includes both the nonlinear term's interference and interference with viscosity (and the force if nonzero at the target).

Set `g_a` to each of the six nonlinear contributions and the viscous and force terms when present. The Hermitian matrix `C_ab = g_a . conjugate(g_b)` gives the exact identity

```text
|D_k|^2 = sum_a C_aa + 2 sum_{a<b} Re(C_ab).
```

The real off-diagonal terms can be positive or negative. Averaging this matrix over time and/or target directions must precede interpretation; the fractional diagonals alone need not sum to 1. The target-helicity projector is `P_s(k) v = (v + s i k cross v/|k|)/2`, `s=+1,-1`. Applying it to each `g_a` before constructing the cross matrix gives an analogous identity for each helicity sector. The optional `source_helicity` array additionally applies the projectors independently to the ordered advecting and advected source modes; all four sign pairs must be summed to reconstruct a given group.

## Lowest-shell forced-mode selection

Take a target `k=e_i`. If both `p,q` are in F, their sum has magnitude 0, `sqrt(2) kf`, or `2 kf`; hence the FF amplitude is zero. If one mode is in F and its partner is in L, their sum can be `e_i` only for `p=kf e_i` and `q=-(kf-1)e_i`, up to interchanging them. Both wavevectors are parallel to `e_i`. Because each source is transverse to its own wavevector, both ordered nonlinear terms vanish: `(u_p.q) u_q = (u_q.p) u_p = 0`. Thus **LF also vanishes for each lowest-shell target** under precisely this definition of L.

The only potentially nonzero direct forced-velocity contribution is therefore FH. Its forced wavevector must be one of the four `p=+/-kf e_j` with `j != i`; its other wavevector is `q=e_i-p`, with `|q|=sqrt(kf^2+1)`. The F wavevector parallel or antiparallel to `e_i` gives collinear terms and cannot contribute. The four unforced sidebands can carry either helicity. Their actual amplitudes, phases, and cross terms with the other nonlinear and viscous terms must be measured; the geometry alone does **not** make FH dominant.

The `triad_groups` code evaluates these contributions by direct integer summation and outputs full complex vectors. `check_triad.py` compares them to an independently constructed FFT convection and pressure projection for two seeded synthetic solenoidal fields. See the output for actual tolerances; neither synthetic field is claimed to be a turbulent steady state.

## Matched constant-phase check

Translate any full initial condition and the forcing together by a constant vector `a`: `u'_0(x)=u_0(x+a)` and `f'(x)=f(x+a)`. Navier–Stokes translation equivariance gives `u'(x,t)=u(x+a,t)` for the same finite resolved trajectory. In Fourier space, `u'_p=exp(i p.a)u_p`, and every term of every RHS group transforms as `g'_a(k)=exp(i k.a) g_a(k)`. Thus all equal-time cross matrices, helical cross matrices, and properly normalized target curvature ratios agree for the two matched trajectories, up to numerical error.

For ABC or CBA, a simultaneous phase shift of the two components associated with each one of x, y, z corresponds to a translation with `phi_j=kf a_j`; the three phases can be chosen independently. Such a matched static phase change is consequently an exact numerical control, not a distinct physical mechanism. Altering the relative phases *within* a pair or changing phases in time can change the physical forcing and is not covered by this equivalence.

## An independent finite example of phase-sensitive interference

The following is a deterministic smooth, real, divergence-free initial field, not a claim about a statistically stationary trajectory. Take `kf=4`, `k=e_1`, `nu=0.1`, and include the conjugate negative of each wavevector below. Give nonzero Fourier coefficients only at

```text
p = (0,4,0),  u_p = e_1             [F]
q = (1,-4,0), u_q = exp(i phi)e_3   [H]
r = (0,1,0),  u_r = e_1             [L]
s = (1,-1,0), u_s = e_3             [L]
k = (1,0,0),  u_k = e_2             [L].
```

Every vector is transverse to its wavevector, `p+q=r+s=k`, and no other occupied pair sums to `k`. The direct force is zero there for either six-mode ABC or CBA forcing. The exact target amplitudes are `g_LL=-i e_3`, `g_FH=-i exp(i phi)e_3`, `g_visc=-nu e_2`, with all other groups zero. Consequently,

```text
|D_k|^2 = nu^2 + 2 + 2 cos(phi),
2 Re(g_LL . conjugate(g_FH)) = 2 cos(phi).
```

The target and every individual Fourier-mode energy and helicity are independent of `phi`; total energy is 5 and total helicity is 0 under `E = (1/2) sum |u_k|^2` and `H = (1/2) sum u*_k . i(k cross u_k)`. Nevertheless the complete instantaneous denominator for `phi=0`, `pi/2`, and `pi` equals `4.01`, `2.01`, and `0.01`. Positive and negative target-helicity denominators also split as tabulated by `finite_phase_output.txt`. A direct FFT RHS and the independent integer triad code both verify these identities. This explicitly shows that an **instantaneous** derivative cannot in general be recovered from modal energies and helicities alone, or by adding the LL/FH diagonal powers. It does not establish a time-averaged correlation time, a physical forcing-phase effect, or departure from an absolute equilibrium ensemble.
