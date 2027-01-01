# Bounds for an H-fraction readout change

The H atomic fraction Z is the fraction of sites in a target crystal that are hydrogen. A constant site contribution changes a mean-pooled crystal prediction by kZ. I computed distribution-free loss bounds from the published residual histograms and the exact Z frequencies of the 13,863 structure-only H set. Every assignment of Z to residual-bin positions is allowed. No H formation energy is used.

The lower bounds below are directional. The positive column allows k >= 0 and the negative column allows k <= 0. The smaller directional value is the universal lower bound for an arbitrary slope. An optional intercept c is included in the affine rows.

| Histogram information | Scale | k >= 0 | k <= 0 | c + kZ, k >= 0 | c + kZ, k <= 0 |
|---|---:|---:|---:|---:|---:|
| trusted single bins | 1% | 0.219490 | 0.283796 | 0.056643 | 0.058097 |
| trusted single bins | 33% | 0.190374 | 0.826060 | 0.098204 | 0.091751 |
| trusted single bins | 100% | 0.231349 | 1.609608 | 0.141298 | 0.135458 |
| trusted endpoints | 1% | 0.219490 | 0.283796 | 0.056653 | 0.058143 |
| trusted endpoints | 33% | 0.224158 | 0.826060 | 0.130495 | 0.125284 |
| trusted endpoints | 100% | 0.311322 | 1.638719 | 0.183520 | 0.164754 |

The endpoint interpretation therefore rules out a pure kZ mechanism for bringing the full-size marginal below the 1% raw MAE of 0.292922 eV/atom. The single-bin interpretation leaves that comparison inconclusive. Allowing both c and k makes the lower bound smaller, so the aggregate plots do not rule out a two-parameter affine readout law.

The 90% retention stress mode weakens these floors to 0.182401 and 1.521663 for the full-size slope, and 0.021874 and 0.011729 for the two affine directions. It therefore cannot establish the same exclusion without the count and pooling assumptions. The exact rational certificates, dual rounding penalties and all scales are in results/affine_fraction.json.

The proof sorts residual support intervals and Z values in opposite orders for the lower gain and in the same order for the upper gain. The rearrangement inequality makes these extremal couplings valid for any marginal coupling. A concave gain envelope in |k| is optimized at a weighted median of the endpoint ratio x+/Z. The affine calculation adds a free intercept and verifies the resulting dual inequality over all support endpoints and unbounded tails. This is a marginal obstruction. It does not identify a neural-network site energy or establish that a trained model follows the fitted law.

Replay from PC-6824:

    python scripts/h_fractions.py > local/replay/h_fractions.json
    python scripts/fraction_bounds.py > local/replay/fraction_bounds.json
    python scripts/affine_fraction.py > local/replay/affine_fraction.json

