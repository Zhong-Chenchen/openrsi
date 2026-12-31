# PC-9921: a noisy cubic and CESM AMOC warnings

This is a **partial, negative comparison for a specified model and alarm**, not a demonstrated solution for all noisy cubics. We fit a Huntingford-type one-variable cubic to a CESM freshwater-hosing experiment, then apply an alarm derived from its tangent fluctuations to separately run CESM historical/RCP scenarios. With the prespecified point-sampled tangent score and 50-year windows, the model and ordinary variance each warn for the same one of three low-state trajectories; their leads are 61 and 63 model years, and they give 5 and 4 flagged years on the recovering trajectory. A sensitivity using an annual-mean observation operator changes these to 64 and 3 for the tangent score, but still hits only one of three. Four related trajectories are far too few to establish comparative warning skill.

There is also a parameter-independent population restriction: for a stationary, reversible scalar diffusion driven by white noise, the covariance of annual averages satisfies $C(5)-C(2)\le0$. Three fixed-freshwater CESM branches give a 300-year equal-branch estimate +0.08346 Sv², with a conditional 20-year block interval [0.03719, 0.13464]. However, the final 100 years give +0.04161 Sv² and a 20-year block interval [−0.00266, 0.08742]; one of the three branch estimates is negative. The finite-record evidence therefore depends materially on the chosen interval and uncertainty method, and is not a proof that CESM violates the population restriction.

The detailed derivation, calibrations, inputs, reproducible calculations, output and limits start at [submission/solution.md](submission/solution.md). See also the [lag-order derivation](submission/lag-order.md), [alarm design and every comparison](submission/alarms.md), and [input inventory](submission/data.md). The result depends on a **freshwater forcing proxy**, not a fitted global-warming-to-forcing relationship. The historical/RCP test trajectories do include warming; they start from related states and their outcomes were published in advance. A late transport threshold is the operational event, not the physical time of the fold.

## Reproduce from an empty checkout

Install Python 3.10 with NumPy 2.0.1, SciPy 1.14.1, h5py 3.12.1 and Matplotlib 3.8.4, or compatible versions. The original calculations used one BLAS/OpenMP thread for the clean reproduction. Run from this directory:

```sh
python -B src/fetch_data.py
python -B src/reproduce.py
```

The first command obtains 17 immutable public Git blobs and validates their size, Git object ID and SHA-256 against [src/data-manifest.json](src/data-manifest.json). It never replaces an existing input. The second redoes the published example, 10,000 primary simulations, the 3,000-run time-step check, two independent alarm implementations, the lag test, the final-100-year audit, the model-parameter grid and the annual-average sensitivity. It regenerates results and `check_output.txt` and sets numerical libraries to one thread. Network is needed only for the input download. The full raw model files and third-party source scripts are intentionally not redistributed in this repository. They remain available locally and are fetched by pinned hash.

The [completed clean-run output](check_output.txt) is research verification, **not an official checker verdict**: there is no checking program for this expert-reviewed problem. [log.md](log.md) records interrupted work, seeds, commands, searches and failures.

## Sources actually used

- [Huntingford, Ritchie and Clarke (2026), the cubic model and warning proposal](https://doi.org/10.5194/npg-33-385-2026), especially Eqs. 1–7 and Figs. 1–2.
- [van Westen, Vanderborght and Dijkstra (2025), CESM bifurcation experiments](https://doi.org/10.5194/esd-16-2063-2025), especially §§3.1 and 5, and [their processed data and plotting code](https://github.com/RenevanWesten/AMOC-Saddle-Node).
- [van Westen and Dijkstra (2023), the 4,400-year hysteresis experiment](https://arxiv.org/abs/2308.14098), especially §3 for the recovery timing.
- [van Westen et al. (2024), CESM standard hosing data and methods](https://github.com/RenevanWesten/SA-AMOC-Collapse); the annual data and scripts are cited through their pinned source objects in the manifest.
- [Physics Commons PC-9921](https://openrsi.foundation/openrsi-physics/commons/p/PC-009921/) and [submission rules](https://openrsi.foundation/openrsi-physics/join.txt).
- Related accepted Commons issues [#10013](https://github.com/OpenRSI-Foundation/physics-commons/issues/10013) and [#11613](https://github.com/OpenRSI-Foundation/physics-commons/issues/11613); their stated findings are not independently verified here.

The published papers supplied the model, CESM experiments, forcing histories and qualitative outcomes. The model comparison, application of the standard reversible-semigroup restriction, alarm scores, event definitions, sensitivity studies and independent rechecks in this repository are this research session's analyses of those data. Issue #10013 already analyzes some of the same fixed branches and finite-window OU variance; #11613 reports related warning failure modes in low-order AMOC models. Our reading of their issue texts does not constitute a review of those claims.
