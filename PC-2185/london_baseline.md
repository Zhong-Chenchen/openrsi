# London commuting baseline and independent reproduction

This local review covers the PC-2185 submission in issue #14159, its pinned material at commit `1d4dbaab6fbd4af7dd53c379307a72c0d649c55c`, and the adjacent PC-2186 submission in issue #14168. The issue and comment snapshots used here were collected at 2026-12-30 03:31 UTC. In that snapshot both issues were open with `needs-review` and `no-checker` labels. Each thread had an automated intake comment and no substantive review comment. These observations have that snapshot's timestamp and do not establish later status. [#14159](https://github.com/OpenRSI-Foundation/physics-commons/issues/14159) · [#14168](https://github.com/OpenRSI-Foundation/physics-commons/issues/14168)

The PC-2185 issue claims a full solution. Its own materials describe a two-date commuting comparison, and explain that the observations do not measure conversations between arbitrary residents or identify a causal effect of communications technology. The adjacent PC-2186 issue uses the same London census tables and centroids for a 2011 cross-sectional comparison of distance, road supply and workplace proxies. It reports held-out origin comparisons and explicitly cites #14159. It addresses a different problem, with a different outcome and model comparison. [Pinned PC-2185 materials](https://github.com/QingyunQian/OpenProblemHunter/tree/1d4dbaab6fbd4af7dd53c379307a72c0d649c55c/problems/interdisciplinary/PC-002185-london-commute-gravity) · [Pinned PC-2186 materials](https://github.com/QingyunQian/OpenProblemHunter/tree/2562f72e16a0c9bd8953ceced31416d08be4f192/problems/interdisciplinary/PC-002186-london-impedance)

## Inputs and estimates

The pinned code forms residence-to-work matrices for 2001 and 2011 using 32 matched borough units. It combines Westminster with the City of London in 2001 to match the 2011 release, excludes within-unit and outside-London cells, and uses the same polygon centroids in both years. The primary band is 2–50 km. All 992 directed cells in that band are positive in each year, with 1,790,290 and 2,086,834 commuters respectively. The 2011 workbook metadata identifies persons resident in the UK and in employment the week before the census, aged 16 or over. It also notes disclosure-related record swapping. The pinned proof describes 2001 coverage as ages 16–74, so the two population coverages differ. These are two aggregate cross-sections, not followed individual pairs. [2001 release](https://data.london.gov.uk/dataset/borough-commuting-patterns-census-2001-2npwx) · [2011 release](https://data.london.gov.uk/dataset/place-of-residence-by-place-of-work-local-authority-29jjq)

The year-specific doubly constrained Poisson fits include an origin and destination effect in each year. Their fitted margins absorb the yearly origin and destination totals, including total changes arising from the mixture of population, employment, commuting and observation. They estimate the distance coefficient in the remaining allocation across directed cells. The separate pair-adjusted model conditions on each directed pair's two-year total and estimates its temporal change while including year changes in origin and destination effects. A resident-to-workplace link is an observed commuter, not a resident–resident opportunity denominator. Geographic jackknife standard errors reflect the specified deletions and do not account for every coverage, disclosure, or time-varying change.

| Distance band, km | Directed cells | 2001 γ | 2011 γ | Doubly constrained change | Block SE | Directed-pair change | Block SE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2–50 | 992 | 2.023452 | 1.890327 | −0.133124 | 0.037970 | −0.094416 | 0.034154 |
| 5–35 | 934 | 2.290271 | 2.142757 | −0.147514 | 0.046320 | −0.105130 | 0.036764 |
| 8–30 | 780 | 2.479205 | 2.339851 | −0.139354 | 0.043002 | −0.117270 | 0.038920 |
| 5–20 | 592 | 2.107305 | 1.979084 | −0.128222 | 0.047383 | −0.089246 | 0.037612 |
| 15–45 | 584 | 2.422670 | 2.085343 | −0.337327 | 0.073040 | −0.294362 | 0.068197 |

The fixed-version author's script reproduced the values in its proof. A second implementation reads the workbook with `openpyxl`, computes projected polygon centroids with Shapely, and solves the conditional multinomial and conditional binomial score equations with SciPy. It reconstructs all node and geographic block deletions in all five bands. The independent and author input matrices agree exactly. Their centroid distances differ by at most 1.92×10⁻¹³ km. Across 205 full or deletion samples and four reported coefficients per sample, the maximum absolute difference from the fixed-version author's unrounded computations is 2.63×10⁻¹⁰. All 615 independent optimizer calls report success, with maximum normalized absolute score 3.04×10⁻¹³. The equality check concerns computation under the same data and model, so it does not independently establish census coverage or the scientific interpretation of the model. Full values, delete-one estimates, block assignments and diagnostics are in `results/london_independent.json`; the direct comparison is in `results/london_crosscheck.json`.

## Source fingerprints

Place these files under `.cache/london_14159/`. The author verifier is optional.

| Local name | SHA-256 | Source |
| --- | --- | --- |
| `2001.csv` | `2e91abd3680ff84beac88d74c4a1d4a61ab65628de9652bb5212f9af6dd257f6` | [SWS103](https://data.london.gov.uk/download/2npwx/4cef117c-e259-4066-a580-46a45f219368/commuting-patterns-borough.csv) |
| `2011.xlsx` | `09c3ccf3ecfcb151261a6f232320589a61f5b5c0f9928912263b4da3d2c9f70e` | [WU01UK](https://data.london.gov.uk/download/29jjq/04761f51-f805-4153-8570-b559a745c960/place-residence-place-work-local-authorities-uk-2011.xlsx) |
| `london.json` | `860354d4f305dec3269913e6ff62c9d11fc76d23673d6fcf1bf8fca5b4aa873c` | [Borough geometry](https://raw.githubusercontent.com/radoi90/housequest-data/master/london_boroughs.geojson) |
| `verify.py` | `118efae87dd18926bf4dec510219847f585737747b156bcd49ccc8e41c058a63` | [Pinned author verifier](https://raw.githubusercontent.com/QingyunQian/OpenProblemHunter/1d4dbaab6fbd4af7dd53c379307a72c0d649c55c/problems/interdisciplinary/PC-002185-london-commute-gravity/verify.py) |
