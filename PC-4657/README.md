# PC-4657: Delaunay basin heterogeneity and collective constraints

This repository contains a reproducible partial solution to Physics Commons problem PC-4657. For a single tracer in every fixed finite dimension d>=2 it proves complete Poisson–Delaunay basin allocation and explicit positive fixed-radius variance and state-versus-volume bounds. In d=2 it independently recovers the singleton-basin law also established in Kuang's [#19342](https://github.com/OpenRSI-Foundation/physics-commons/issues/19342) and gives an adjacent-predecessor law. A periodic Delaunay CALiPPSO implementation reproduces the planar basin accounting; a two-particle joint linear-program protocol supplies a limited collective diagnostic.

## What is established

For a state-intensity Palm root, write Z=rho*kappa_d*R^d and let X be its unit-circumradius simplex volume under the standard X-weighted well-centered shape law, with mean mu, variance sigma^2 and maximum M=(d+1)^((d+1)/2)/(d^(d/2)d!). At almost every R>0,

    Var(log V | R) >= exp[-(2^(d/2)-1)Z] sigma^2/M^2,
    TV(P_R,Q_R) >= exp[-(2^(d/2)-1)Z] sigma^2/(M mu),

where Q_R is P_R size-biased by V. An empty shell from R to sqrt(2)R isolates the root simplex; its exact probability gives the common submeasure behind both inequalities. Every forward chain terminates and every basin contains finitely many simplices almost surely; hence lambda_stable E_state[V]=1. The rigorous proof and determinant-moment formulas are in [submission/general_dimensions.md](submission/general_dimensions.md); 72-digit interval values and independent checks are in [results/dimensions.json](results/dimensions.json) and [results/dimensions_independent.json](results/dimensions_independent.json).

The standard Gamma(d,1) radius law and volume-weighted spherical shape law were already known. The bound is for each fixed d and decreases rapidly with d; it does not establish an asymptotic collective effect.

For an acute stable root triangle with circumradius R and angles A,B,C, its basin is exactly that triangle if and only if three disjoint Poisson lunes, cut from the edges' diameter disks by the root disk, are empty. If N counts adjacent direct predecessors, then conditional on the root geometry it is the sum of three independent Bernoulli variables with probabilities 1-exp[-rho R^2 g(A)], 1-exp[-rho R^2 g(B)] and 1-exp[-rho R^2 g(C)], where g(A)=(pi/2)sin^2(A)-A+sin(A)cos(A). The exact singleton probability is exp[-rho R^2 G], with G=sum g; integrating over Palm shapes and radii gives 0.52616075435... by numerical quadrature.

For any obstacle intensity rho>0, the stationary state-intensity Palm law of stable triangles satisfies, for almost every R>0,

    Var(log V | R) >= C_log exp(-a Z),    Z=rho*pi*R^2,
    C_log = pi^2/6 - 2 + 2 log 2 - 2(log 2)^2 = 0.0703224001317142...,
    a = (1+pi/(6sqrt(3)))*(53/48+1-2(pi/8+2/pi))/(pi*C_log).

The exact shape log variance C_log yields a bound of 0.05376954803247... at Z=1; outward-rounded arithmetic proves it exceeds 0.05376954. The result is for a typical stable root by intensity, with the conditional statement holding at almost every radius. The earlier, weaker certificate is retained:

    Var(log V | R) >= C exp(-rho*R^2*G_max),
    C = (16/27) [53/48 - (pi/8 + 2/pi)^2] > 0.02647,
    G_max = pi/8 + 3*sqrt(3)/4.

The proof keeps the singleton-induced shape bias and bounds its common submeasure using G<=G_max. For rho=1 and radius bands of half-width 0.04, 0.08 and 0.12 around 1/sqrt(pi), the lower bounds exceed 0.01542, 0.01534 and 0.01521. A separate empty-annulus argument gives a weaker all-radius bound and is retained with its independent shape-moment check. See [submission/solution.md](submission/solution.md), [results/lune_singleton.json](results/lune_singleton.json) and [results/lune_geometry_independent.json](results/lune_geometry_independent.json).

The Palm law chooses a typical stable state by spatial intensity. It differs from choosing disorder samples equally and then choosing a state within each sample, and from the volume-weighted distribution induced by uniform starts. Folena et al. established the Delaunay basin construction, the radius law and empirical single-simplex frequencies. Kuang's [#19342](https://github.com/OpenRSI-Foundation/physics-commons/issues/19342) gives the same exact singleton criterion and conditional probability, and derives a planar small-basin tail. The present bounds concern bulk variance and state-versus-volume distance, and the allocation argument covers each fixed finite dimension.

For two fixed acute shapes, 3,000 independently simulated Poisson neighborhoods gave zero discrepancies between lune occupancy and Delaunay predecessor enumeration. The existing 12 finite, fixed-obstacle-count periodic samples contain 425 singleton basins among 777 states (0.54698 pooled); this is a descriptive comparison with the infinite-Poisson prediction, not an independent-state significance test.

The exact singleton formula also separates state counting from uniform initial positions. Integrating over the Palm shape and radius gives the following; the uniform-start denominator includes all positions, and the separate allocation proof establishes almost-sure termination.

| Sampling rule | Infinite Poisson prediction | Existing 12-sample mean |
|---|---:|---:|
| Count stable states equally | 0.52616075 | 0.54462301 |
| Choose a uniform initial position | 0.23979359 | 0.24574748 |

At almost every fixed R, the total-variation distance between the state-Palm law of V and its V-size-biased law is at least 0.03340 exp(-rho R^2 G_max). Complete allocation gives the unconditional marked-state density dQ/dP=rho V, which depends only on V; consequently its TV equals the scalar V marginal's TV. Both exceed 0.295 by the retained event-gap certificate and a new outward-rounded positive-tail lower sum. Independent numerical integration gives approximately 0.297569398 and 0.432386281 for the lower and upper integral bounds, respectively; these are not certified decimal values of the TV. See [submission/solution.md](submission/solution.md), [results/log_area_certificate.json](results/log_area_certificate.json), and [results/log_area_independent.json](results/log_area_independent.json).

Separately, a six-point family holds the central geometry near an equilateral triangle while varying its neighbors: a reference basin-area ratio is at least 2.385640646, and outward-rounded interval arithmetic certifies a ratio greater than 2.38 over open placement neighborhoods. This family isolates the influence of the environment; the 500+500 perturbation draws at eta=0.001 are empirical checks, separate from the delta=1e-5 interval proof. Its [all-20-triple certificate](results/interval_geometry.json) and earlier quantitative Palm bounds are retained.

The two-particle coupled LP includes mobile-mobile contacts and uses the same obstacles and starts as its no-pair control. An independent assembly of all 12,000 full-precision terminal LPs found 11 raw infeasible LPs; the other 11,989 solved. With negative gaps up to 5e-8 clipped to zero, all 12,000 LPs solved with maximum increment 6.873e-14; 8,357 records used clipping, and preparation incurred 28+2 retries. These are bounded, linearized numerical checks, not jamming certificates. Near-contact nullity and rounding split continuous terminal families into many keys, so their empirical log-key frequencies cannot establish many-particle basin-volume broadening or suppression.

The [finite-n extension](submission/finite_n_extension.md) records an exact decoupled product baseline and a conditional pair-LP comparison. Qian's [#18681](https://github.com/OpenRSI-Foundation/physics-commons/issues/18681) already gives an interacting ascent example with product basins and increasing conditional weight dispersion. The present product calculation uses a coordinatewise no-pair map. For an exact pair-coupled LP, a consistent optimizer selector and the stated separated-sector condition give identical trajectories after adding pair constraints. The numerical common-radius implementation has not been shown to meet these conditions, and its 12,000 frequencies do not identify basin volumes.

## Reproduce

The [2027-01-02 independent replay](verification/release-20270102/README.md) records the log-area certificate and fixed-dimensional checks performed on the release code and numerical data.

Run from this PC-4657 directory using Python 3 with NumPy, SciPy, Shapely, mpmath and SymPy. The harness accepts `PYTHON` or `PYTHON3`; otherwise it uses `python3` from `PATH`. Set `CHECK_MODE=logarea` to reproduce the deterministic new results without simulations or LPs; the full harness reruns historical simulation checks. The commands below use `python3` as the portable default and write to new replay directories, retaining the recorded files:

    PYTHON=python3
    PYTHONPATH=src "$PYTHON" src/dimensions.py --out results/replay_dimensions.json
    PYTHONPATH=src "$PYTHON" src/verify_dimensions.py --reference results/replay_dimensions.json --out results/replay_dimensions_independent.json
    PYTHONPATH=src "$PYTHON" src/certify_marked_tv_taylor.py --out results/replay_marked_tv.json
    PYTHONPATH=src "$PYTHON" src/certify_log_area.py --gap results/replay_marked_tv.json --out results/replay_log_area_certificate.json
    PYTHONPATH=src "$PYTHON" src/verify_log_area.py --out results/replay_log_area_independent.json
    PYTHONPATH=src "$PYTHON" src/lune_singleton.py --out results/replay_lune.json
    PYTHONPATH=src "$PYTHON" src/verify_lune_geometry.py --trials 1500 --seed 46570202 --out results/replay_lune_geometry.json
    PYTHONPATH=src "$PYTHON" src/compare_lune_baseline.py --prediction results/replay_lune.json --out results/replay_lune_baseline.json
    PYTHONPATH=src "$PYTHON" src/compare_sampling_laws.py --out results/replay_sampling_laws.json
    PYTHONPATH=src "$PYTHON" src/verify_sampling_laws.py --reference results/replay_sampling_laws.json --out results/replay_sampling_independent.json
    PYTHONPATH=src "$PYTHON" src/shape_isolation.py --out results/replay_shape_isolation.json
    PYTHONPATH=src "$PYTHON" src/verify_shape_isolation.py --out results/replay_shape_independent.json
    PYTHONPATH=src "$PYTHON" src/interval_geometry.py --out results/replay_interval.json
    PYTHONPATH=src "$PYTHON" src/geometric_family.py --trials 500 --eta 0.001 --delta 1e-5 --out data/replay_motif
    PYTHONPATH=src "$PYTHON" src/run_baseline.py --M 64 --samples 12 --starts 100000 --validation-samples 2 --out data/replay_baseline
    PYTHONPATH=src "$PYTHON" src/run_multibody.py --M 9 --samples 2 --starts 3000 --n 2 --out data/replay_lp
    PYTHONPATH=src "$PYTHON" src/independent_lp_recheck.py --terminals data/replay_lp/terminal_records.npz --runs data/replay_lp/runs.csv --out data/replay_lp_recheck
    PYTHONPATH=src "$PYTHON" src/independent_verify.py --out results/replay_independent.json
    PYTHONPATH=src "$PYTHON" src/angle_density.py --out results/replay_angle.json

For the original Swift environment, set `PYTHON=...` before running `check_harness.sh`; the package itself does not require that environment, `issue.md`, an absolute path or a temporary directory.

Set SKIP_LP=1 when running the harness to reuse the recorded LP audit without solving new LPs; this was the mode used in the final dimensional audit. The independent verifier previously compared 3x3 and 5x5 periodic image layers, checked simplex assignment and audited LP minimum gaps. Every single-tracer basin row also records simplex count, depth, full-triangle shape factor, simplex circumradius and path bottleneck; pooled shape/count correlations are descriptive and are split by disorder sample in results/results_tables.md. The work log records experiments, commands, seeds, failures and limitations. A [selected research-tool trajectory](trace/README.md) contains timestamped calls and results from part of the research.

## Layout

- submission/solution.md: exact lune law, variance and shape-moment derivations, annulus and six-point proofs, coupled protocol and limitations.
- submission/general_dimensions.md: all fixed dimensions, moment formulas, infinite-chain termination, finite basins and allocation.
- submission/finite_n_extension.md: exact decoupled finite-n product theorem and pair-coupled same-trajectory criterion.
- src/dimensions.py and src/verify_dimensions.py: interval coefficients and independent determinant/barycentric checks.
- src/certify_marked_tv_taylor.py: outward-rounded marked-TV event-gap certificate.
- src/certify_log_area.py and src/verify_log_area.py: rigorous tail lower sum, symbolic beta derivatives and independent numerical angular integrals.
- src/rlg_delaunay.py: periodic Delaunay/CALiPPSO map and exact clipped basin areas.
- src/geometric_family.py and src/interval_geometry.py: six-point family, interval enumeration and perturbation audit.
- src/shape_isolation.py and src/verify_shape_isolation.py: outward-rounded constants, independent angular quadrature and seeded Poisson-annulus check.
- src/lune_singleton.py, src/verify_lune_geometry.py and src/compare_lune_baseline.py: conditional law, independent Delaunay tests and existing-data comparison.
- src/compare_sampling_laws.py and src/verify_sampling_laws.py: state versus uniform-start singleton probabilities, finite-sample areas and independent quadrature.
- src/lp_calippso.py and src/run_multibody.py: collective LP and no-pair control.
- src/independent_verify.py and src/angle_density.py: independent layer/assignment/LP and Jacobian checks.
- data/: raw CSV/JSON outputs, seeds, metadata and retained failed attempts.
- results/: independent verifier, Jacobian audit and result tables.
- results/head_replay_summary.json: deterministic replay command, tested historical revision, hashes and certified metrics.
- notes_official.md and notes_literature.md: official snapshot, source and overlap audit.
- check_output.txt: transcript of the recorded deterministic log-area checks; PC-4657 has no official checker.
- [trace/](trace/README.md) contains 163 timestamped tool calls and 159 corresponding result records. The selection includes redacted text, selected output fields and omission markers. Four web calls lack results.
- [Independent replay](verification/release-20270102/README.md) records the January 2 checks of the planar and fixed-dimensional calculations.

## Sources actually opened

Folena et al., The geometry of jamming algorithms in the random Lorentz gas, arXiv:2410.05784, https://arxiv.org/abs/2410.05784, published full text https://pmc.ncbi.nlm.nih.gov/articles/PMC12625824/. Suryadevara, Casiulis & Martiniani, The Basins of Attraction of Soft Sphere Packings Are Not Fractal, arXiv:2409.12113, https://arxiv.org/abs/2409.12113. Official problem page: https://openrsi.foundation/openrsi-physics/commons/p/PC-004657/. The six related Physics Commons issues used for overlap boundaries are listed in submission/solution.md and notes_literature.md.

For the prior Gabriel-edge criterion and its relationship to Delaunay critical edges, see David Aldous, *Spatial Networks* (2013), https://www.stat.berkeley.edu/~aldous/206-SNET/p1-73.pdf, and Draganov, Edelsbrunner, Rosenmeier and Saghafian, *Expected length of the Euclidean minimum spanning tree and 1-norms of chromatic persistence diagrams in the plane*, https://pub.ista.ac.at/~edels/Papers/2026-06-EMSTlength.pdf. Both PDFs were opened during the source audit. Their texts are available at the linked sources and the overlap audit is in notes_literature.md.

Edelsbrunner, Nikitenko and Reitzner, *Expected Sizes of Poisson–Delaunay Mosaics and Their Discrete Morse Functions*, https://arxiv.org/pdf/1607.05915, supplies the prior radius, critical-simplex intensity and spherical cone-moment results. The original PDF was opened during the source audit.

Gusakova and Thäle, *The Volume of Simplices in High-Dimensional Poisson-Delaunay Tessellations*, https://arxiv.org/pdf/1909.05589, study logarithmic simplex volumes for general typical and volume-weighted simplices. Their sampling and observables differ from the acute-root basin volume here; general simplex log-moment results are prior work. The paper was opened during the source audit. The third-party PDFs and their extracted texts are omitted from this public package.

The all-dimension proof is limited to a single tracer, while the two-particle calculation is a finite diagnostic. No universal suppression by collective coordinates is claimed.


## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
