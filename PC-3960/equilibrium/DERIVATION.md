# Finite-lattice helical equilibrium baseline

This note is an independent derivation, in one Fourier normalization, of the
existing Gaussian absolute-equilibrium prediction. It is a baseline, not a
claim that the forced flow is in equilibrium.

Use a periodic cube of side 2π and write `u(x)=Σ_k u_k exp(i k·x)`, with
`u_{-k}=u_k*`, `u_0=0`, and all integer wavevectors in the sphere `0<|k|≤K`.
Both signs are counted in the sums

```text
E = (1/2) Σ_k |u_k|²,     H = (1/2) Σ_k u_k* · (i k×u_k).
```

Let `P(k)=I−kkᵀ/k²`, `J(k)v=i k×v/|k|`, and the two Hermitian projectors
`P_s(k)=[P(k)+sJ(k)]/2` for s=±1. Then each `P_s` has trace one and projects
onto the curl eigenstate s|k|. In the canonical ensemble proportional to
`exp(−αE−βH)`, realness removes duplicate degrees of freedom and the covariance
of a signed Fourier mode is

```text
C(k) = Σ_(s=±1) v_s(k) P_s(k),
v_s(k) = 1/[α(1−s Kr |k|/K)],     Kr=−βK/α,     |Kr|<1.
```

For measured `E,H` on the *same* spherical set, solve the strictly monotone
finite sum

```text
H/(K E) = [Σ_(k,s) (s|k|/K)/(1−s Kr |k|/K)]
          /[Σ_(k,s) 1/(1−s Kr |k|/K)],
α = [Σ_(k,s) 1/(1−s Kr |k|/K)]/(2E).
```

Normalizability requires `E>0`, `|H|<KE`. Matching `E,H` means matching
their *ensemble expectations*, not imposing a microcanonical energy and
helicity on each Gaussian sample. If inputs and cutoff are not obtained from
the same band, the result is a different comparison and must be labeled.
The PDF of the 2017 paper also discusses another possible empirical Kr
estimate based on a shellwise helicity-to-energy ratio; it need not equal
the finite-sphere moment-matched value in a nonequilibrium DNS.

The Euler right-hand side at nonzero k is

```text
N_i(k) = −(i/2) Σ_(p+q=k) B_iab(k) u_a(p) u_b(q),
B_iab(k) = k_a P_ib(k) + k_b P_ia(k).
```

The sum includes both ordered pairs and requires `0<|p|,|q|≤K`. For the
zero-mean complex Gaussian above, the two nonzero Wick contractions give

```text
D_ij(k) = <N_i(k) N_j(k)*>
        = (1/2) Σ_(p+q=k) B_iab B_jcd C_ac(p) C_bd(q).
U_s(k) = tr[P_s(k) C(k)],     D_s(k) = tr[P_s(k) D(k)],
τ_s(k) = sqrt[U_s(k)/D_s(k)].
```

Repeated Cartesian indices are summed. For the full vector use P in place of
`P_s`. The exact lattice sum automatically retains finite truncation and
box geometry; it does not need an isotropic continuum approximation.
`equilibrium.py` implements the equations above. The nonhelical limit agrees
with the published continuum result after accounting for the different factor
of 1/2 used in energy and acceleration spectra: `D/(E k² U)→7/15`.
For a stationary differentiable process,
`Re Γ_k(t)=1−(t²/2)D/U+o(t²)`, with numerator and denominator averaged
before taking their ratio. In a finite, nonequilibrium record, the same ratio
from the directly evaluated RHS is an instantaneous curvature diagnostic;
its interpretation as a time-correlation curvature requires stationarity.

The figures in Cameron, Alexakis and Brachet (2017), section IV B, use a
*half-height* autocorrelation time. It is not the `τ` above unless an
additional shape model is justified. Their helical and nonhelical results
are therefore a qualitative reference for the comparison only. Neither the
canonical formula nor its simulation verifies that a forced Navier–Stokes
flow, a nonspherical band, or an infinite scale-separation limit is described
by this baseline.

Sources directly inspected: [Cameron, Alexakis & Brachet, arXiv:1705.05281](https://arxiv.org/abs/1705.05281),
especially equations 3–10, 15–17 and 24–29, and [Alexakis & Brachet,
arXiv:1812.06294](https://arxiv.org/abs/1812.06294), Appendix B.
