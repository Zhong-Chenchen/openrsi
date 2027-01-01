# Scope, derivation, numerical evidence, and limits

## Result and test

For the standard unpolarized 2D electron gas, define a=(πn)^(-1/2),
r_s=a/a_B, Θ=k_B T/E_F, and Γ_cl=e²/(a k_B T). The identities derived below
give Γ_cl=r_s/Θ and qa=√2(q/k_F). A prescription in which the quantum static
structure factor at fixed qa is determined by Γ_cl alone therefore assigns the
same value to (r_s,Θ)=(1,1) and (4,4).

The deposited PIMC values from [Kalkavouras et al.](https://arxiv.org/abs/2601.14989v2),
[RODARE 4982](https://doi.org/10.14278/rodare.4982), are:

| State and data | q/k_F | S(q) | Deposited lower–upper bars |
| --- | ---: | ---: | ---: |
| (1,1), N=14, tabulated | 2.41545 | 0.947743000 | 0.947093000–0.948392000 |
| (4,4), N=54, linear interpolation | 2.41545 | 0.909191321 | 0.908173938–0.910208777 |
| (4,4), N=34, linear interpolation | 2.41545 | 0.908417593 | 0.907426608–0.909408437 |

The N=14 minus N=54 difference is 0.038551679. Interpolating each reported
bar endpoint with the same weights and subtracting outer endpoints gives the
conditional envelope [0.036884223,0.040218062]. That envelope is **not** a
joint confidence interval: data correlations, the confidence level,
interpolation error and finite-size/time-step biases are not supplied by this
calculation. The N=54 and N=34 comparison at the second state is close
(0.000773729); it does not bound the N=14 bias at the first state. PCHIP
interpolation gives the first difference 0.038482856, a sensitivity check
rather than a rigorous interpolation bound. The two nearest original points
are (2.41545,0.947743) and (2.412,0.908791); they are not exactly at the
same wave number. Full bracket data and a second, independent implementation
are in [quantum/independent/README.md](../quantum/independent/README.md).

This is a qualified finite-system counterexample to a **naive thermal
Γ-only mapping**, not a proof that every quantum–classical mapping fails.
Real mappings may include diffraction, spin and other state dependence. No
new PIMC calculation or quantum bridge-corrected closure is claimed.

## Mapping identities

For two spin components of equal density in the continuum,
k_F²=2πn=2/a², and E_F=ℏ²k_F²/(2m)=ℏ²/(ma²). With a_B=ℏ²/(me²),
this becomes E_F=e²/(a r_s). Hence

~~~text
Γ_cl = e²/(a Θ E_F) = r_s/Θ,
k_F a = √2,             λ_T/a = √(2π/Θ).
~~~

Consequently the two states have equal Γ_cl but thermal wavelengths in
units of a differing by a factor of two. A finite classical system may also
depend on particle number and box shape; the present comparison uses
unmatched N and does not remove that dependence.

## Classical baseline and numerical conventions

We separately solve the classical one-component liquid confined to a plane,
with pair potential e²/r and a uniform neutralizing background. In units
a=1, n=1/π and βv(r)=Γ/r. For isotropic functions use

~~~text
f_hat(k) = 2π ∫₀∞ r f(r) J₀(kr) dr,
f(r) = (1/(2π)) ∫₀∞ k f_hat(k) J₀(kr) dk,
h = g−1,  h_hat = c_hat/(1−n c_hat),  S = 1+n h_hat.
~~~

We split u=Γ/r=u_s+u_l with u_s=Γ erfc(αr)/r, u_l=Γ erf(αr)/r, and
u_l_hat=2πΓ erfc(k/(2α))/k. Let c_s=c+u_l and γ_s=h−c_s. The HNC closure
B=0 then gives c_s=exp(−u_s+γ_s)−1−γ_s; together with OZ this is iterated
to self-consistency on a Bessel-zero grid. For the N_grid=2048, R=40a, α=1
calculation, the maximum fixed-point residual at Γ=90 is 6.18e−10, with
g peak about 2.05967 and S peak about 2.26985. Changing grid size, extent and
split parameter, and independently checking the forward transform using
FFTLog, gives the comparisons in [baseline/README.md](../baseline/README.md).
A full independent FFTLog nonlinear solve failed; the forward-transform check
does not validate it.

For the finite-cell MC, the Ewald pair potential of a plane-periodic cell of
area A is

~~~text
v_E(r) = Σ_R erfc(α|r+R|)/|r+R|
       + (2π/A) Σ_{K≠0} erfc(K/(2α)) cos(K·r)/K − 2√π/(Aα),
E = Σ_{i<j} v_E(r_i−r_j) + (N/2) lim_{r→0}(v_E(r)−1/r).
~~~

Here R and K are the two-dimensional real and reciprocal lattices. The
constant and self term include the uniform background; the interaction is
the three-dimensional 1/r law restricted to a plane. Three split parameters
reproduce the triangular-crystal energy E/N=−1.106102586715 in e²/a, and
analytic pair forces agree with finite differences to 1.16e−11 in the
recorded check. At Γ=10, N=64, two Monte Carlo seeds give the reference
convention for corrected thermal energy 0.734493 and 0.750088; the
corresponding block summary is 0.742290 ± 0.005334. N=100, one seed, gives
0.747014 ± 0.003934. These summaries are not thermodynamic-limit error bars.
The historic [Gann–Chakravarty–Chester report](https://ntrs.nasa.gov/api/citations/19780021968/downloads/19780021968.pdf)
provides the same model and baseline, but its scanned table values available
here are OCR-only and have not been visually verified.

The MC obtains S both from density amplitudes and from a particle-pair
identity; the maximum difference in the documented Γ=36 run is 3.09e−14. A
finite disk of measured g omits separations and cell anisotropy, so a naively
truncated Hankel integral need not reproduce the finite-cell S. Monte Carlo g
and S share the same configurations and are not independent measurements.
Seeds, burn-in, blocks, radii, all output and finite-size checks are recorded
in [simulation/log.md](../simulation/log.md).

## Why the classical bridge remains open

For any positive S, the long-range-subtracted direct correlation is
c_s_hat=(1−1/S)/n+u_l_hat. Thus a perturbation satisfies
δc_hat=δS/[n S(S+δS)]: small S amplifies data and low-wave-number errors.
If g is positive, the formal bridge is B=ln(g)−h+c_s+u_s; no logarithm is
assigned to zero-count bins.

On synthetic HNC data on the same grid, inversion returns max |B|=2.89e−15
on the stated positive-g region. This is a consistency check on the same
numerical model, not an independent validation of MC inversion. The first
joint g/S fit produced g_min≈−0.192. The constrained λ=0.1 rerun gives
g_min≈−1.493e−6 on r≤6.5 after tightening the soft positivity scale, with
imposed core and tail extensions. Its operational bridge transfer improves
the recorded Γ=36,N=100 RMSE from 0.12345 to 0.04286 for g and from 0.16229
to 0.05136 for S, and independent seeds and sizes are retained. A separate
paired-block OZ inversion excluding k<2 reports a 0.2017 RMSE disagreement
from the operational bridge over 1.5≤r≤4.0. The transfer improvement is
reproducible, but the bridge amplitude remains model-dependent and is not a
determined thermodynamic-limit bridge. A strict SLSQP positivity rerun was
frozen before new simulations. On unseen Ewald-MC data at Γ=20,N=64 it reduced
g/S RMSE from 0.07522/0.10042 to 0.03238/0.05423. At Γ=60,N=64 it reduced
0.17970/0.24789 to 0.07803/0.14429. The Γ=60 run has six blocks from a
shortened production run. Both direct closures overflowed and converged only
with fixed ten-stage amplitude continuation. The Γ=36 direct nonlinear solve still
overflowed before continuation was used. See [inversion/README.md](../inversion/README.md)
for all attempts and numerical comparisons.

[Dharma-wardana (2010)](https://arxiv.org/abs/1010.5175) already extracted an
effective 2D quantum-mapped bridge using quantum Monte Carlo data and a mapped
potential including diffraction and Pauli contributions. That is related
prior art, not the pure thermal 1/r OCP extraction requested here. The further
[2026 PIMC study](https://arxiv.org/abs/2607.11406) and
[RODARE 5025](https://doi.org/10.14278/rodare.5025) provide related
benchmarks; some figure curves reuse data and are not counted as independent
experiments. Full provenance, accepted-work search scope, and failures of
live status access are in [literature/FINDINGS.md](../literature/FINDINGS.md).
