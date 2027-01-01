# PC-15986: geometry and conditional tests of settlement scaling

This **partial result** tests a conditional lower bound for settlement scaling theory (SST). [Bettencourt (2013), Supplementary Text, p. 8](https://cdanfort.w3.uvm.edu/csc-reading-group/bettencourt-cities-science-supplement-2013.pdf#page=8) gives the planar upper bound `H ≤ 2`, hence `δ ≤ 1/4` and `β_Y = 1 + δ ≤ 5/4`. The same page discusses `H < 1` for spatially separate clusters. A chain of local interactions can keep the city connected even when the set explored by one person is disconnected.

We add the assumption that each modeled path is a connected set with at least two points and that `H` is its Hausdorff dimension. Projection then gives `H ≥ 1`. With a common `H` and a population-independent output prefactor, this supplies the lower endpoint `β_Y ≥ 7/6`. Our calculations assess this extra restriction using a state-label holdout, different mean models, spatial uncertainty, the finite hierarchy and separate travel proxies.

Using the existing 2013 table of 381 US metropolitan areas, we assigned first-listed state labels to development or holdout without using GDP. In the holdout (91 metros, 11 state-label clusters), log-OLS gives **1.10573**, state-cluster 95% interval **[1.06133, 1.15012]**; Gamma quasi-likelihood for the conditional arithmetic mean gives **1.10010 [1.05003, 1.15016]**. A 500 km block bootstrap also lies below 7/6, but the post-hoc 1,000 km, ten-block two-sided intervals overlap 7/6. The original paper's finite hierarchical network series gives an illustrative population-design slope **1.14803** for `H=1, b=2`, below its asymptotic 7/6. These results show conditional tension, not an unconditional falsification of SST.

We also analyze a fixed rectangle in an 8,333-feature public USGS-served Manhattan TIGER road sample. Shortest paths are constructed on the road graph, not observed journeys. On routes with 3.2–8 km endpoint separation, the 100–800 m finite-grid slopes are **0.98890** in development and **0.98373** at held-out origins. A slope below one is possible for this finite-scale estimator and is **not** the Hausdorff dimension of the polygonal path. A separate five-borough NYC taxi analysis gives a mean **5.075 km** per selected trip and shows substantial distance-window sensitivity. None of these sources is matched to the 2013 MSA output boundary and year, and the encounter cross section and theoretical prefactors remain unidentified.

The source and its constraints, the prior GDP result, the unblinded history, sensitivity analyses, and the distinction between `E[log Y]` and `log E[Y]` are discussed in [the full solution](submission/solution.md), [data notes](submission/data.md), and [prior-work review](submission/prior_work.md). The complete numerical summaries and resampling draws are in [results](results/). The [independent check output](check_output.txt) and [timestamped research log](log.md) are included. The 18-field issue draft is maintained separately and is not required in a materials package. There is **no checking program for this problem**; expert review is required.

## Offline reproduction

The source files are not redistributed. Obtain or verify them using the read-only URLs and digests in [data notes](submission/data.md):

```sh
python3 scripts/fetch_inputs.py        # read-only downloads into ignored local cache
python3 scripts/fetch_inputs.py --check
```

The tested environment is Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, pandas 2.2.3, PyArrow 18.0.0, GeoPandas 0.13.2, Shapely 2.0.6, pyproj 3.6.1, NetworkX and Numba; the exact remaining package versions are in the log. Set `PYTHON` to the desired interpreter. All numerical libraries and Polars are restricted to one thread by the launcher.

```sh
PYTHON=python3 sh scripts/reproduce.sh
PYTHON=python3 sh scripts/verify_all.sh
```

`reproduce.sh` performs the complete road, taxi, GDP and sensitivity calculations; it writes private route-level intermediate statistics only to the ignored local cache and rewrites the derived aggregate files in `results/`. `verify_all.sh` performs separately implemented checks and prints the complete verification report. If the aggregate outputs are missing, it first runs the complete reproduction; if only the private road cache is missing, it reconstructs that cache from the pinned input. Both launchers work without `issue.md`. Each source is pinned by content hash; for the timestamped WFS response, the sorted canonical feature collection is hashed instead. Internet access is needed only to obtain missing public inputs.

Both no-issue scenarios were exercised with the five source inputs already present. In the full fresh-output replay, all 29 regenerated result files that also existed in the earlier run were byte-for-byte identical. The complete verification report is in [check_output.txt](check_output.txt), and the packaging test record is in [package_reproduction_check.json](results/package_reproduction_check.json).

The structure and result consistency check can also be run directly after the results are available. Checking the separately maintained issue draft is optional and requires a local `issue.md`:

```sh
python3 scripts/delivery_check.py
python3 scripts/delivery_check.py --check-issue  # optional; only if issue.md is present
```

The initially explored GeoLife archive was withdrawn after its embedded guide disclosed an acceptance-by-use license. Download and computation occurred before that discovery, without a click-through or signature. The source and its derived results are excluded from this deliverable; the complete original record is retained locally. See [the log](log.md).
