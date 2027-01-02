# A simultaneous bound on mesoscopic axial leakage

This is a conditional extension of the energy and concentration estimates in [Titov, issue #18690](https://github.com/OpenRSI-Foundation/physics-commons/issues/18690), especially equations (4), (5), and the proof of (9). The underlying Euler estimates and their application here require expert review. It concerns the same smooth nonnegative solutions and normalizations. Put L=|log ε|, dμ=w dr dz, and Δ=I(f*)−I(f) for the initial area-coordinate profile in #18690. Let Z be the least axial median and define

    Q(r) = 3+r²−4√r,
    H(t,s) = ∫_{|z−Z(t)|>2e^(−s)} √r dμ_t,
    H₀(t) = ∫_{|z−Z(t)|>4√ε} √r dμ_t.

Then, uniformly for t≥0 as ε↓0,

    Δ + O(log L/L) ≥ (L/2) ∫ Q(r) dμ_t
                         + L H₀(t) + 2∫_0^(L/2) H(t,s) ds.       (A)

As a consequence, for every fixed a∈(0,1/2), uniformly in time,

    Δ + O(log L/L) ≥ (L/2) ∫ Q(r) dμ_t
        + 2(1−a)L ∫_{|z−Z(t)|>2ε^a} √r dμ_t.                    (B)

The same assertion holds with threshold ε^a rather than 2ε^a, at the cost of an O_a(log L/L) error. The bound controls every fixed exponentially small axial window, and (A) charges all the windows at once. The factor 2(1−a) is relevant for general nonzero deficits. These claims add a range of scales to #18690, which bounds the impulse outside a disk of radius c/√L. The weighted circulation here differs from impulse and should not be conflated with it. For example, on r≤R, the impulse outside the stated axial window is bounded by R^(3/2) times the weighted circulation. Thus (B) bounds L times that restricted impulse by R^(3/2)Δ/[2(1−a)] up to a vanishing error.

## Proof

Let C be the concentration disk of radius √ε from #18690 (5), centered at (r*,z*). It obeys |z*−Z|≤√ε and ∫_{Cᶜ}(1+r²)dμ=O(1/L). Define A=∫√r dμ and A_C=∫_C√r dμ. Since the total mass and impulse equal one, A≤1, A_C=1+O(1/L), and

    2L(1−A) = (L/2)∫Q(r)dμ.                                      (1)

Write d(x)=|x−(r*,z*)| and let E={d>2√ε}. For x∈E and x'∈C, |x−x'|≥d(x)/2. The kernel bound in #18690 §2 and the concentration estimate imply, after integrating in x and x',

    ∫_{E×C} √(rr') [B−F] dμ dμ'
       ≥ ∫_E √r [L/2 + ∫_0^(L/2) 1_{d>e^(−s)} ds] dμ − O(1/L), (2)

where B=L−log 8+c₀ and c₀=log 8−2. To see the coefficient, the angular kernel satisfies F≤C+log_+(√(rr')/|x−x'|). If 2√ε<d≤1, this is at most log(1/d)+log_+√(rr')+O(1). If d>1, it is at most log_+√(rr')+O(1). Hence B−F is at least L/2+∫_0^(L/2)1_{d>e^(−s)}ds, apart from O(1+log_+√(rr')). Its weighted integral over E×C is O(1/L), because E⊂Cᶜ and √r(1+log_+r) is bounded by a constant times 1+r². Replacing A_C by 1 in the leading term costs O(1/L) since ∫_E√r dμ=O(1/L). This also proves the same inequality on C×E.

For all remaining pairs outside C×C, #18690 §4 bounds the positive part of √(rr')(F−B) after integration by O(1/L). On C×C the proof of #18690 (9) applies unchanged: the integrable truncated logarithmic kernel and equimeasurability give at most log 8+I(f*)+O(1/L). Consequently

    2K ≤ BA² + log 8 + I(f*)
         −2∫_E √r [L/2+∫_0^(L/2)1_{d>e^(−s)}ds]dμ + O(1/L).

Subtract the initial energy 2K=L+c₀+I(f)+O(εL). Since 1−A=O(1/L), B(1−A²)=2L(1−A)+O(1/L). This proves the radial-distance version of (A), with d>2√ε and indicator d>e^(−s).

If |z−Z|>4√ε then d>3√ε, so this set is contained in E. If also |z−Z|>2e^(−s), for 0≤s≤L/2, then d≥|z−Z|−√ε>e^(−s). For s≤L/2−log 2, the condition |z−Z|>2e^(−s) also implies |z−Z|>4√ε. In the remaining interval of length log 2, the unrestricted H(t,s) is O(1/L) by concentration. Thus adding that interval costs O(1/L), and these inclusions give (A). For the fixed window |z−Z|>2ε^a, each point contributes at least (L/2)+(1/2−a)L=(1−a)L to the bracket, giving (B).

To replace the factor 2 by 1, use d≥ε^a−√ε on the axial tail, instead of the coarser inclusion. For fixed a<1/2, this changes log d by O(ε^(1/2−a)) and the inequality loses only a vanishing amount after integration. The kernel and concentration error remains O(log L/L).

## Scope and consistency check

The calculation uses the precise global rearrangement bound and concentration hypotheses of #18690. It does not prove the arbitrary-data mean-speed conjecture, or that the available deficit is spent at any scale. Smooth transported flows are assumed, as in the cited argument. The simple planar configuration in `check.py` shows the factor 2(1−a) is the natural cost of separating an O(1/L) circulation fraction to distance ε^a. It is an algebraic kernel check, not an Euler solution or a proof that the bound is attainable dynamically.

For the planar check, take density (1−m)/π on a unit disk and m/π on a disjoint unit disk at distance d>2, with 0<m<1/2. Its symmetric decreasing rearrangement puts the larger density on the unit disk and the smaller density on 1<|y|<√2. Angular averaging gives unit-disk self-interaction 1/4, annulus self-interaction −1/4, disk–annulus interaction 1/2−log 2, and separated-disk interaction −log d. Therefore its exact deficit is

    2m(1−m)(log d + 1/2−log 2) − m²/2.

Set m=γ/L and d=exp((1−a)L). The deficit tends to 2γ(1−a). This does not establish optimality in the Euler class, where the vorticity must be dynamically reachable from the stipulated initial support and conserve energy.
