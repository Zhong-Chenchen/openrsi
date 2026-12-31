# Force and defect audit

The original experiment and published simulation do not provide tagged particle trajectories together with per-particle forces. The following values are generated from the local dipolar Metropolis model. For a mobile particle at position x and a pinned position p, the pin contribution uses the derivative of the shifted dimensionless interaction,

$$
\boldsymbol f_{\rm pin}=\frac{3\Gamma}{\pi\sqrt\pi}\sum_{p:r<10a}\frac{p-x}{r^5},
$$

with minimum-image vectors and force measured in inverse-ell units of $\beta V$. The constant energy shift has no force. The reported pin energy is the corresponding shifted pair energy. All seven pins are included. A region farther than $24d=8.024\ell$ is outside the $10a=5.642\ell$ cutoff, so its direct pin force is exactly zero in this model.

For each stored origin separated by one Brownian time, classify mobile sites from the periodic Delaunay degree labels at that frame. The primary displacement uses the same origin and lag as the PRL bin, 16 or 64 Brownian times. Categories regular, isolated 5–7, connected matched 2+2, other non-sixfold and single five/sevenfold sites form an exhaustive partition. The per-origin contribution is the sum of category displacements divided by the complete regional denominator. The pooled particle-origin table weights each origin by its regional denominator and then averages the 15 independent layouts. It gives an exact closure of the primary near-minus-far MSD.

At Γ=85.47008547, near force averaged 13.128, near force versus displacement correlation averaged about −0.076, and the pooled category contributions were regular −0.12186, isolated +0.01130, connected 2+2 +0.03528, other +0.04870 and single +0.00031. Their sum is −0.02626. At Γ=70, near force averaged 10.857, the correlation was about −0.071, and the contributions were −0.04609, +0.03871, +0.05594, +0.14055 and +0.00210, summing to +0.19121. These are conditional occupancy and force diagnostics. A force correlation within a near band does not identify a causal relaxation pathway.

The direct pin force is a model diagnostic. It does not reconstruct an experimental force field, and it does not imply that the far group is free of elastic or defect-mediated forces from mobile particles.
