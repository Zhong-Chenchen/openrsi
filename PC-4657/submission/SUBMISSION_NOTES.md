# PC-4657 submission notes

The principal statement is a **partial** single-tracer result, for each fixed
finite d>=2: almost-sure termination of every Delaunay center chain, finite
basins and complete allocation, together with the explicit fixed-radius
annulus variance and size-bias TV bounds. The numerical coefficient table is
an application of established Poisson–Delaunay spherical moment identities,
not a claim to those identities or to a dimension-uniform bound.

In d=2 the separate exact lune calculation gives state/start singleton
probabilities approximately 0.52616075/0.23979359. Their event difference
is approximately 0.28636717; an interval certificate shows the unconditional
TV distance on complete marked states exceeds 0.28609. Complete allocation
gives dQ/dP=rho V, so the marked and scalar V total variations are equal; the
new positive-tail interval certificate strengthens both bounds to >0.295. The
closed-form planar shape log variance is 0.0703224001317142..., and its
improved fixed-Z=1 variance bound exceeds 0.05376954. See solution.md for
assumptions and proofs. The earlier finite two-particle diagnostic does not
establish a collective many-body result. The new finite_n_extension.md adds an
exact finite-n theorem for a deliberately decoupled no-pair map and a
same-trajectory criterion for the pair-coupled LP on a separated sector.
