# PC-9551 solution: a projected-Stokes consistency check and a spectral sharpness proxy

The [sharp wall-bounded line gain](channel_gain.md) extends the instantaneous example below to a quantitative limit on all symmetric stress inputs, with a projected stationary sPTT budget.

## Scope and evidence

The opened 2312.08091 source archive defines the channel fluctuations by c = <c(y)>_{x,z,t} + c' and measures, at y=0,

    E_u'u'(kx) = < integral dkz |u-hat'(kx,0,kz)|^2 >_t,
    S_c(kx)   = < integral dkz |Tr c-hat'(kx,0,kz)|^2 >_t.

Thus the PC-9551 trace curve is a centre-plane line spectrum of the trace fluctuation. For kx > 0 the mean profile has no Fourier coefficient, so total trace and trace fluctuation agree there numerically; they remain different observables at kx=0 and in the total-stretch statistics.

The Poppler SVG parser and an independent QDF parser recover fourteen Fig.3 mean traces. Their first-point y coordinates differ by at most 0.00161 PDF points. The pre-roll-off interval 2 <= kx <= 8 gives the following log-log slopes, in Wi order 150, 120, 100, 95, 90, 85, 80:

| Observable | Slopes |
| --- | --- |
| velocity | -4.140, -4.207, -4.248, -4.205, -4.209, -4.247, -4.640 |
| Tr c' | -2.183, -2.146, -2.483, -2.474, -2.543, -3.044, -3.451 |

The paper's reference paths themselves fit -4.000 and -2.300. The 8 <= kx <= 40 interval has steep roll-off and is not used as a scaling interval. Fig.S1 compensation leaves near-zero residual slopes at high Wi. Fig.S2 ensemble fits over 2 <= kx <= 8 are -3.945 +/- 0.025 for velocity and -2.145 +/- 0.031 for trace; the two instantaneous representatives are -5.334 +/- 0.049 and -3.849 +/- 0.113 for velocity, and -0.335 +/- 0.235 and -2.131 +/- 0.195 for trace.

## Stokes response with the wall boundary condition

In an unbounded or triply periodic domain, applying the Fourier solenoidal projector P_iell(k) = delta_iell - k_i k_ell/k^2 to the Re=0 momentum equation gives

    beta k^2 v-hat_i = (1-beta)/Wi * i P_iell(k) k_j c-hat'_{ell j}.

This is useful for scaling, but it must not be applied mode by mode in the wall-normal direction of this channel. Only x and z are periodic. Let P_NS be the Leray projection onto solenoidal fields with zero normal trace at y = +/-1. The Stokes operator A_S = -P_NS Delta imposes no slip in its domain. The exact instantaneous channel response is the boundary-value problem

    beta A_S u' = (1-beta)/Wi P_NS(div c'),
    u' = (1-beta)/(beta Wi) A_S^(-1) P_NS(div c').

After Fourier transformation in x and z, each (kx,kz) block still requires a y-dependent no-slip solve. At nonzero Re the projected equation includes Re P_NS(partial_t u' + u dot grad u'), so it is not instantaneous. The channel papers use the Re-to-zero limit for the physical interpretation.

If the active tensor factor and its angular dependence track a scalar stress over a scaling interval, the Stokes inverse contributes one power k^(-1) to the velocity amplitude, or k^(-2) to its power. This gives a broad consistency check: velocity k^(-4) corresponds to a solenoidally active stress near k^(-2). It does not imply that S_c is that active stress spectrum.

The non-identifiability is exact in a simple tensor example. In a periodic-x, no-slip-y channel, take

    psi = y(1-y^2)^2 cos(kx),
    u = (partial_y psi, -partial_x psi, 0),

which is divergence free, vanishes at both walls, and has nonzero centreline u_x. Add the traceless anisotropic stress

    tau_add = - beta Wi/(1-beta) (grad u + grad u^T).

Its divergence cancels the viscous term instantaneously in the Stokes momentum equation. To see positivity explicitly, set a = beta Wi/(1-beta), S = grad u + grad u^T and choose m > a max ||S||_F on the compact periodic cell. Then both m I and m I - a S have the same trace 3m and are positive definite by the matrix norm bound. One may add the same smooth isotropic perturbation q I to both, with sup |q| below the positive margin. Its divergence is a pressure gradient. Thus one can also prescribe a common nonzero trace fluctuation. The centreline velocity difference remains cos(kx) for any compatible nonzero periodic k. The independent symbolic verification is in verification/check_response.py. Therefore the same trace can coexist with a changed centreline velocity. This counterexample concerns instantaneous Stokes identifiability only; it is not a constitutive evolution or a statistically stationary channel solution.

## Relation to elastic frontogenesis

The frontogenesis paper 2611.11953 defines B = C^(1/2) and a 3D shell-integrated conformation spectrum E_p. Its Eqs. (16)-(20) introduce the solenoidally active stress Theta and predict

    E_p(k) proportional to k^(-3/2),
    E_Theta(k) proportional to k^(-2),
    E_f(k) proportional to k^(-4).

The exact projected force relation in Eq. (17) is

    E_f(k) = (mu_p/(mu_f tau_p))^2 E_Theta(k)/k^2.

Only the material prefactor is squared. The spectrum appears linearly; the denominator contributes one k^2. The channel S_c is a line spectrum of Tr c' and cannot be identified with either E_p or E_Theta. The observed -2.3 trace slope is a distinct observable; it is close to, but does not prove, the scalar k^(-2) active-stress consistency suggested by the velocity response.

The front paper's local prediction uses B gradients, front normals, strain eigenvalues, and a local growth-to-thinning ratio near 1/2. No channel c(x,y,z,t), B gradient, or stress-divergence field is in the opened source archive. Consequently, no true front count, front spacing, or local amplitude-thickness exponent is claimed here.

## Spectral sharpness proxy

To provide a numerical check that uses only the available figures, I define k10 as the first kx > 5 at which the compensated Fig.S1 curve falls one decade below its median compensated level over 1 <= kx <= 5. The reciprocal ell10 = 1/k10 is an effective spectral thickness proxy.

For Wi = 80 to 150, k10 changes from 18.849 to 31.417 in the velocity panel and from 12.567 to 47.756 in the trace panel. Fits give

    k10_velocity proportional to Wi^0.5876,
    k10_trace    proportional to Wi^1.7401.

At 0.5, 1 and 1.5 decades the velocity exponents are 0.4485, 0.5876 and 0.6042. The trace exponents are 1.5542, 1.7401 and 1.3248. The largest trace exponent occurs at the middle threshold. All fits use unrounded crossing wavenumbers. The observable and threshold dependence is large enough that this is a reproducible spectral sharpness proxy, not a front-spacing law. A field-level front test would need to measure B gradients and normal profiles directly.

## Resolution and convergence evidence

Fig.S3 compares two production-resolution runs (Nx=Nz=256, Ny=1024) and one half-resolution run (Nx=Nz=128, Ny=512) at Wi=150. Vector digitisation of the summary bars gives means 6093, 5990 and 6211 for max Tr c(y=0), with overlapping intervals [5238,6948], [4870,7110] and [5465,6957]. This supports convergence of that scalar statistic while leaving front geometry unidentified.

## Reproducibility and limits

All curves, bands, hashes, commands, failed attempts and replay outputs are in the parent README, log.md, fig_extract/notes_vector_crosscheck.md, fig_extract/failed_runs.md, results/ and verification/replay_clean/. No field data or uncommitted cache is required. The reported slopes and k10 values are digitised published figures, not new DNS results.
