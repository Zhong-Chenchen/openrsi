# PC-1641 · Higher vorticity invariants in two-dimensional turbulence

Partial result by Chen Zhong · Wuhan University for [Physics Commons PC-1641](https://openrsi.foundation/openrsi-physics/commons/p/PC-001641/). The local task package (version 1.0.0) confirms V6 expert review. All averages are per unit area. Positive transfer is nonlinear export from the indicated functional.

## Galerkin projection and finite records

The Gaussian transfer inequality now has an exact extension to finite Galerkin systems. Its stationary form includes the projected full fourth-moment export, and its finite-record form also carries the measured balance residuals. The derivation and all assumptions are in [galerkin_tradeoff.md](notes/galerkin_tradeoff.md).

We evaluated its inputs at 12 widths over $t=100$–600 on the existing M=40, M=60 and independent half-step trajectories. At $K=16$, the M=40 run gives $c=0.90193$, $r=0.87469$, $e=0.04410$, $F_B=2.95122$ and $\Pi_S/(6qM)=0.07573$. M=60 gives $r=0.87564$, $e=0.04381$, $F_B=2.91124$ and $\Pi_S/(6qM)=0.07412$. The bound using only a wider-filter moment evaluates to zero at all widths on the three whole-window records. The two spatial resolutions share a noise seed. The finite-window residuals and projection defect are recorded separately. [M=40 data](results/galerkin_tradeoff_base.json) · [M=60 data](results/galerkin_tradeoff_fine60.json) · [Half-step data](results/galerkin_tradeoff_halfdt.json) · [Nine sample spectra](results/galerkin_snapshot_fixture.npz)

## A positive finite-record bound at the same two widths in all three runs

Removing the known drag part of the pair dissipation matrix leaves a positive semidefinite viscous matrix. For $m=\max(0,\Pi_S,-\Pi_B)/(6qM)$, its smallest compatible value is positive at $K=20$ and $24$ in all three full records and at $K=32,40$ in the higher-resolution run. At $K=20$ that run has a lower bound of $0.00097190$ against a measured $m=0.058009$. Across 36 run-width pairs the number of positive lower bounds rises from 0 (wider moment alone) to 1 (measured pair loss), 2 (centering) and 8 (removing drag). The measured residuals enter the finite-record calculation, so this checks the budgets after measurement. A stationary law has zero residuals. A scale-independent plateau remains open. [Derivation and limitations](notes/viscous_bound.md) · [Portable inputs](results/pair_moments.csv) · [Independent roots](results/viscous_check.json)

## New finite-scale results and independent checks

For stationary, unprojected two-dimensional Navier–Stokes flow with homogeneous additive white forcing, uniform drag and ordinary viscosity, a quantified inequality bounds the larger of positive $S$ export and negative $B$ export using the forcing covariance, vorticity spectrum and a fourth-order statistic. For Gaussian filters, the injection remainder obeys $e\le2u(c)u(r)\le6(1-c)(1-r)$, where $u(x)=(1-x)\sqrt{(3+2x+x^2)/2}$, $c$ is the retained forcing variance and $r$ the retained vorticity variance. The explicit finite-scale lower bound, hypotheses and proof appear in [finite_tradeoff.md](notes/finite_tradeoff.md). For the illustrative inputs $c=0.99$, $r=0.5$, $B_{H_{\sqrt2K}}/M^2=3$, it gives $\max(0,\Pi_S,-\Pi_B)/(6qM)\ge0.002218825645$.

An exact four-mode perturbation of the earlier manufactured family grows instantaneously at fixed force for every $n\ge16$ and all phase choices. Its growth rate is explicitly $g_n$, with $g_n/n^2\to6$. The projected numerical abscissa satisfies $5n^2<g_n\le\mu_n\le180n^2$. This is an instantaneous $L^2$ statement. [Proof and exact witness](notes/stability_witness.md) · [Corrected numerical stability audit](notes/stability.md)

Run the portable checks from this directory with Python 3.10+, NumPy and SciPy, using one worker. They include exact challenge and construction baselines, rational independent convolution, a solvable white-noise shear, the finite-scale algebra, the projected-budget measurements and corrected $n=16$ numerical abscissae. The problem itself has no machine checker and requires expert review. [Fresh output](check_output.txt)

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B verification/coordinator/check.py
```

## Partial result for stationary flows

An exact family of forced solutions on the torus permits **independent choices of B and S export** on a widening inverse-flux interval. For any two fixed finite real targets, sufficiently separated modes realize both targets, with C export −3/2, energy and enstrophy exports −1/2 each. The velocity moment tensors through order four and force covariance match across the family. An irrationally travelling version is time ergodic. All net transfer comes from mixed low and high modes. Forcing is jointly designed with the solution and can do work of both signs. Generic white-driven turbulence, selection of a local cascade and direct-range asymptotics remain open. [Theorem and derivation](notes/stationary.md) · [Initial attempts](notes/attempts.md) · [Fixed-force linear stability audit](notes/stability.md)

Run the following commands at the repository root with Python 3.10. The second uses exact rational real Fourier coefficients at 16 steady parameter choices. Each command prints JSON for comparison with the checked-in result of the same name.

~~~sh
python3 -B src/baseline.py
python3 -B src/steady.py
python3 -B src/phase_check.py
~~~

The third command verifies both continuous phase variables by exact Laurent algebra for eight static or travelling cases. An independent physical-space test uses NumPy and SciPy with a single worker. Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B src/grid_check.py` on a platform with extended-precision long double. The first two grids are intentional aliasing controls. [Audit](notes/steady_audit.md) · [Grid and output-truncation tests](notes/grid.md)

The independent publication baseline reads Bowman's Figs. 4, 5, 9, 10 in the author's PDF and checks against a second raster calibration. The original time histories and sampling uncertainty are unavailable. [Figure audit and replication commands](notes/bowman_figure.md) · [Exact stationary budgets](results/steady.json)

## Stationary white forcing

For additive homogeneous forcing white in time, ordinary viscosity and uniform drag, the three pump and damping terms can be evaluated separately. Pair the Gaussian B at width $K$ with S at width $K/\sqrt 2$. Suppose the fraction of noise variance retained by $G(k)=e^{-|k|^2/K^2}$ tends to one, the retained fraction of vorticity variance stays strictly between zero and one uniformly, and $B_{H_{\sqrt 2 K}}/(E\omega^2)^2$ stays bounded. At each sufficiently separated scale **positive S export or negative B export** is bounded below in magnitude by a fixed positive multiple of $qE\omega^2$, where $q$ is the vorticity noise variance rate. For a sharp cutoff above the force, C has pump $6q M(K)$ with $M(K)=E(P_K\omega)^2$, and its damping magnitude is at most $(4\alpha+12\nu K^2)C_{P_K}$. These are conditional statements about the unprojected equation. The discrete approximation requires its measured global fourth-moment defect. [Proof and constants](notes/white.md) · [Independent audit and sharp-kernel counterexample](notes/white_audit.md) · [Sharp-window extension](notes/sharp.md) · [Simulation protocol](notes/dns_states.md)

With fixed finite forcing scale, increasing cutoffs and $\nu K^2M/q\to0$, the pair inequality gives a conditional one-point law. When the relevant normalized sharp B and S exports vanish on a suitable window, the normalized vorticity approaches a zero-atom plus centered-Gaussian mixture along convergent subsequences. The atom mass equals the limiting fraction of enstrophy input exported beyond the upper cutoff. A direct enstrophy-flux lower bound together with a no-concentration condition near zero therefore rules out simultaneous bounded plateaus. The precise hypotheses, stationary counterexamples and sharp-C tail criterion are in [the endpoint analysis](notes/endpoint.md) and its [independent audit](notes/endpoint_audit.md). Bernard's opened review of finite-friction direct-cascade scenarios provides the literature comparison for the Gaussian endpoint, while the present implication is derived from the three fourth-order budgets.

## Reproduced reference case

Run `python3 src/baseline.py` in this directory and compare with [the exact output](results/baseline.json). Python 3.10 and the standard library suffice. The vorticity coefficients at the three pairs ±(1,0), ±(1,1) and ±(2,0) equal 1 on the 2π torus. The sharp circular filter includes the boundary at K = 2. Exact rational convolution gives the following instantaneous results.

| Functional | Nonlinear derivative | Export |
| --- | ---: | ---: |
| Fourth moment of filtered vorticity C | 12 | −12 |
| Second moment of filtered squared vorticity B | −8 | 8 |
| Bowman's cumulative shell allocation S | 3 | −3 |
| Full fourth moment | 0 | 0 |

The first two entries reproduce the challenge and the third uses the shell formula, also summed on the complementary side. These numbers describe a single Euler field. The statistically steady question requires the forcing, damping, resolution and averaging tests in the revised listing. [Challenge #4542](https://github.com/OpenRSI-Foundation/physics-commons/issues/4542) · [Bowman (2013), Eqs. 3.10–3.13](https://www.math.ualberta.ca/~bowman/publications/t4.pdf) · [Research log](log.md)

## Filter and truncation tests

For the selected sharp target (B,S) = (2,3) and Gaussian K = √n the S export is negative at all integers 16 through 23 and positive thereafter. The independent reviewer supplied the initial observations and 52-digit quintet checks. The sign proof combines outward-rounded rational arithmetic with a tail bound. A separate exact example with just five Fourier pairs has a reversed S sign and zero global fourth-moment nonlinear drift when the nonlinear output is projected. [Gaussian certificate](notes/gaussian.md) · [Projection bounds and proof](notes/truncation.md) · [Smaller examples and thresholds](notes/truncation_audit.md)

~~~sh
python3 -B src/gaussian.py
python3 -B src/truncation.py
python3 -B src/truncation_audit.py
~~~

[Log and provenance](log.md)

## Finite white-forced diagnostics

The completed M=40, M=60 and half-step trajectories are in the local private data directory and are not included in a repository checkout. The saved aggregate JSON and CSV results are in `results/`, and [the generator and its parameters](notes/dns_states.md) describe how to regenerate the trajectories. After regeneration, their padded quartic diagnostics, equal-time block summaries and comparison table are reproducible with the following commands.

~~~sh
python3 -B src/budgets.py .private/dns/base.npz .private/dns/base_diag.npz
python3 -B src/budgets.py .private/dns/fine60.npz .private/dns/fine60_diag.npz
python3 -B src/budgets.py .private/dns/halfdt.npz .private/dns/halfdt_diag.npz
python3 -B src/block_stats.py .private/dns/fine60_diag.npz results/blocks_fine60
python3 -B src/block_stats.py .private/dns/halfdt_diag.npz results/blocks_halfdt
python3 -B src/compare_runs.py
~~~

Over $t\in[100,600]$, the M=60 full-output drift is at most $7.73\times10^{-14}$ and its solver-projected drift is at most $0.3412$. The M=40 values are $1.11\times10^{-13}$ and $2.9651$, while the independent half-step archive gives $1.71\times10^{-13}$ and $3.6112$. These are finite-system checks. The projected fourth-moment defect enters the solver budget and is not treated as roundoff.

The input-band locality run uses the same frames and recomputes the nonlinear term after removing each input band. The stride-two result has 501 frames, 21 masks per frame and a maximum unmasked comparison error of $8.35\times10^{-14}$. Its finite-window means show IR-only dominance for $K=8,12,16$ at $\lambda=2$, with structural empty bands in some $\lambda=4$ rows. [Locality derivation and results](notes/locality.md) · [Comparison results](results/locality_base_stride2.json)

The available session tool records are retained privately for review. The research log records the attempts, commands, sources and scope of the exports.
