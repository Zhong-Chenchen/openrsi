# NYC LODESMap pilot for 2019 and 2022

The observed outcome is the number of covered **jobs** assigned to a residence tract and a workplace tract. The third-party LODESMap processing scripts select the Census LODES8 `JT00` main and auxiliary files, so a person with multiple covered jobs may contribute multiple jobs. The residence-state file includes NY residents with jobs in other represented states, subject to missing state/year coverage. It does not supply direct observations of physical commuting, meetings, communication, or all residents. The public 2019 and 2022 objects were modified in 2025, before the current 2026 LODES 8.5 vintage. Their original Census input bytes and exact upstream release version have not been verified here. [Pinned processing repository](https://github.com/mitchellhenke/lodes/tree/68c5db21c67c1e04d76ca64e2021ecb8b9bbed7d) · [Census 8.5 documentation](https://lehd.ces.census.gov/data/lodes/LODES8/LODESTechDoc8.5.pdf)

## Source and checks

The code in the pinned repository's `data/src/download_lodes.R` requests `JT00` main and aux files. `collect_aux.R` concatenates state aux files, and `aggregate_lodes.R` groups the combined counts by 2020 work and home tract. The state `h_geo` Parquet keeps records with a resident tract in the state. State/year omissions propagate into the resulting resident counts. The pipeline's input configuration and DVC lock explicitly include 2002–2022. The website also served a 2023 NY object on inspection, but the pinned configuration does not document how it was produced. NY and IL 2024 object requests returned HTTP 404 on 2026-12-30. [Source code](https://github.com/mitchellhenke/lodes/tree/68c5db21c67c1e04d76ca64e2021ecb8b9bbed7d/data/src)

The six downloaded files, including their source URLs, byte counts, hashes, ETags and row counts, are in `validate_lodesmap_2019.json` and `validate_lodesmap_2022.json`. The 2019 source ETags match the computed whole-file MD5 values. The 2022 ETags are multipart values, so they are not treated as whole-file MD5 checksums. The computed SHA-256 identifies the local files but does not independently establish the Census-source version. Each file's HTTP content length and Parquet footer were checked.

| Year | NYC resident JT00 jobs across represented work states | NYC resident JT00 jobs in NY State | Jobs with both endpoints in NYC | Positive directed NYC tract pairs |
| --- | ---: | ---: | ---: | ---: |
| 2019 | 3,902,621 | 3,695,461 | 3,317,975 | 1,055,491 |
| 2022 | 3,668,036 | 3,452,944 | 3,088,833 | 1,027,581 |

For each year, independently loaded NY residence-sorted and workplace-sorted third-party files produce exactly the same 2,325 × 2,325 NYC tract matrix, including its zero cells. All city-internal job counts matched the chosen NYC tract IDs. The NY home, NY work and IL home files also have the expected state prefix, nonnegative and nonzero `S000`, and exact age, earnings and industry component sums. These checks do not independently reproduce the state-file construction from Census. A local one-core pass over three files took 8.1 s and 347,992 KiB peak RSS for 2019, and 6.4 s and 347,228 KiB for 2022.

## Fixed geography and estimands

The NYC region is its five complete counties. The source block data are already grouped by 2020 tract in these Parquet products, so this pilot cannot inspect individual input blocks or validate the original block-to-tract aggregation. It joins the 2,325 2020 tract identifiers in the previously audited simplified NYC geometry. The geometry's SHA-256 is `a7c747bedc37fefc67ddeb14a68edf3c6812b71c81d31c28d0d5594c95a7ea33`, and its third-party lineage and geometry limitations are recorded in `../../opportunity_data.md`.

Each tract polygon is projected to EPSG:2263 and assigned to a fixed geographic group by recursively bisecting the longest centroid-coordinate span at its tract-count median. Six rounds give 64 groups. The 96-group sensitivity further splits the 32 of these groups with largest spatial extent. A group's location is the area-weighted mean of its constituent tract polygon centroids. Assignments and locations are constructed once and used in both years. Distances are Euclidean between these locations. All different-group directed pairs within the stated range are retained. The 64-group and 96-group divisions change the spatial resolution, group locations and eligible pairs.

For each year, the doubly constrained OD Poisson model fits an origin effect, a destination effect and `−gamma log(distance)`, using the conditional implementation previously audited against London #14159. The two-period directed-pair model conditions on each directed pair's combined total and fits origin and destination changes with the distance change coefficient. This is the same estimand class as the London audit, applied to different geography, coverage and years. All eligible grouped OD cells were positive in both years. [London baseline](../../london_baseline.md)

A separate constructed opportunity outcome uses `F_ik` for jobs of residents in home group `i` assigned to workplace group `k` inside NYC. For distinct home groups `i,j`, the numerator is `sum_k F_ik F_jk`. Its denominator is the product of their resident `JT00` job totals across represented workplace states. The model fits an intercept and distance slope with that product as a Poisson exposure. This counts combinations of jobs assigned to the same coarse NYC workplace group. It does not identify a shared employer, person-to-person meeting, communication, or a resident-pair contact probability. The number of such combinations and workplace-group definition change with the chosen aggregation.

## Point estimates and paired spatial deletions

In each row, the first quantity is the 2022 estimate minus the 2019 estimate. Parentheses contain the eight-block paired spatial-deletion standard error. Each block is fixed from the group centroids, with alternating easting, northing and easting median splits. Its deletion removes every pair touching that block in both years. Opportunity deletions also remove that block from the possible shared NYC workplace groups. These are sensitivity measures for the chosen spatial deletions. They do not establish unconditional confidence-interval coverage and do not include disclosure, model input, job coverage, employment reporting, or geography transformation error.

| Fixed spatial groups | Distance range | Doubly constrained OD change | Directed-pair OD change | Shared-work-group opportunity change |
| ---: | --- | ---: | ---: | ---: |
| 64 | 2–50 km | −0.022514 (0.016651) | −0.027571 (0.015524) | +0.005906 (0.035329) |
| 64 | 1–10 miles | −0.009197 (0.009282) | −0.017176 (0.008734) | +0.013637 (0.022470) |
| 96 | 2–50 km | −0.026679 (0.013264) | −0.028305 (0.012928) | +0.006984 (0.034839) |
| 96 | 1–10 miles | −0.013816 (0.008189) | −0.020112 (0.008682) | +0.014398 (0.022949) |

For the 64-group 2–50 km fit, annual OD gamma is 1.080771 in 2019 and 1.058256 in 2022. The corresponding separate opportunity gamma is 0.365174 and 0.371080. The models condition on different outcomes and exposures. Neither establishes a causal effect of internet or video communication. The Census methods report that residence synthesis varies geographic precision with distance and underwent changes in input data, which can affect temporal distance patterns. [Census methodology](https://www2.census.gov/library/working-papers/2025/adrm/ces/CES-WP-25-52.pdf)

## Reproduction

Run from the PC-2185 working directory. Inputs remain in `work/a_lodes/` except for the previously audited geometry, read from `.cache/`. The validators and pilot script set CPU affinity to one core. Portable input acquisition, environment settings and commands are in [reproduction.md](reproduction.md). `validate_lodesmap_2019.py` checks 2019, `validate_lodesmap_year.py --year 2022` checks 2022, and `coarse_lodes_2019_2022.py --jackknife` performs the models.

The model run took 46.1 seconds and 377,268 KiB peak RSS. The JSON includes the tract-group assignment, centroids, directed-pair solver diagnostics and every paired deletion estimate. The parent project retains the London estimator code unchanged and the previously audited geometry read-only. No external query or computation generated the empirical pilot results.
