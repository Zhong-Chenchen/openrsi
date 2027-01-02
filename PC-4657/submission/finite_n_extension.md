# Finite-n collective extension and an exact interaction-free criterion

The analytic result above concerns one tracer. This note adds a finite-n statement that separates the effect of adding configuration-space coordinates from the effect of excluded-volume pair constraints. The first proposition is an exact result for a deliberately decoupled no-pair protocol. The second is an exact sufficient condition under which the pair-coupled LP follows the same trajectory on a measurable separated sector. Neither proposition asserts a thermodynamic-limit result.

## Proposition 1: exact product factorization for a decoupled no-pair protocol

Fix a finite-volume domain D and one obstacle realization. Let F be a deterministic single-particle preparation map defined almost everywhere, with terminal states b and basins

    B_b = {x in D : F(x) = b},       v_b = |B_b|.

For labelled particles define the decoupled map coordinatewise,

    F^(n)(x_1,...,x_n) = (F(x_1),...,F(x_n)).

For an ordered terminal tuple b=(b_1,...,b_n),

    B_b^(n) = B_(b_1) x ... x B_(b_n),
    V_b^(n) = product_a v_(b_a).

This follows directly by taking the inverse image of the ordered tuple and applying the product-measure theorem. Suppose there are finitely many states and each has positive basin volume. Let P be the uniform state-counting law and Q the volume-biased law. The corresponding ordered n-particle laws are P^n and Q^n. Therefore

    Var_(P^n)(log V_b^(n)) = n Var_P(log v_b),
    Var_(P^n)(n^(-1) log V_b^(n)) = Var_P(log v_b)/n.

The complete ordered state labels retain at least the single-particle state-versus-volume discrepancy,

    TV(P^n,Q^n) >= TV(P,Q),

because projection to the first coordinate cannot increase total variation. This is a statement about the full ordered state mark. After averaging over a common random obstacle realization, the coordinates are generally correlated. If m(omega) and s^2(omega) are the conditional mean and variance of log v_b, then

    Var(log V_b^(n)) = n E[s^2(omega)] + n^2 Var(m(omega)),

whenever the moments exist. Thus the conditional product identity does not imply an unconditional 1/n law.

Qian's [#18681](https://github.com/OpenRSI-Foundation/physics-commons/issues/18681) already gives an interacting ascent model with product basins and increasing conditional weight dispersion. The product calculation above is included as a reference for the specific coordinatewise protocol considered here.

## Proposition 2: exact same-trajectory criterion for the pair-coupled LP

Fix n, an obstacle realization, an initial configuration and a trust region. At any common state, use the same selector on the two compact optimal faces. Require that if the selector picks x from a face F, it also picks x from any restricted optimal set G contained in F that still contains x. Fixed lexicographic minimization of the coordinates suffices, as does minimizing the same strictly convex secondary objective. A unique no-pair optimum also suffices at that step. Suppose the two exact protocols use the same common radius, objective, obstacle constraints and deterministic update and stopping functions of the state and selected solution. At every state visited by the no-pair trajectory, suppose its selected solution satisfies every pair constraint, including all periodic images. Then the pair-coupled and no-pair trajectories are identical.

Indeed the coupled feasible set is a subset of the no-pair feasible set. If the selected no-pair optimum is in that subset, both optima have the same objective value. The coupled optimal set is the intersection of the original optimal set with the added constraints. The selector therefore picks the same point, so the states agree by induction through termination or at every finite step.

Determinism alone would leave a gap. Maximize y on [0,2] × [0,1] and select the midpoint of the optimal segment. Adding x ≤ 1 retains the original choice (1,1) as a feasible optimum but changes the selected point to (1/2,1).

For a one-step update, the pair tangent constraint is

    u_ab dot (Delta x_a - Delta x_b) + |x_a-x_b| - 2r - 2 Delta r >= 0.

On a flat periodic torus, this must hold for every image used by the implementation. If each coordinate displacement is bounded componentwise by tau, and the candidate radius is at most R_max, the sufficient separation condition

    |x_a-x_b| >= 2 R_max + 2 sqrt(d) tau

ensures feasibility when imposed on the nearest periodic image of each pair. The projected relative displacement is bounded below by −2 sqrt(d) tau by Cauchy–Schwarz, and all other images have at least the nearest distance. Equality may give a binding constraint. On a measurable set S where this holds at every step and the trajectories terminate, the two protocols induce the same terminal map. If the common-radius no-pair terminal map also agrees with the coordinatewise map of Proposition 1 on a product basin contained in S, that basin contributes its product volume to the coupled terminal basin. Other starts can add to that volume.

## Relation to the present computation

The run_multibody.py experiment uses a common growing radius and a common LP increment, so its no-pair trajectories are not automatically the coordinatewise map in Proposition 1. The current HiGHS implementation also has tolerance clipping, retries and backtracking, and its tie-breaking has not been proved invariant under adding pair constraints. The propositions are therefore analytic extensions and audit criteria, not reinterpretations of the 12,000-start LP frequencies as basin volumes. Establishing a positive-measure separated sector for the exact coupled protocol remains a concrete next step toward the many-particle question.

