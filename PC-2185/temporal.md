# Fixed-support NYC yellow-taxi flows over fourteen months

All estimates here describe recorded vehicle movements. Each trip supplies one count, independent of the number of passengers. Taxi-zone centroids locate the pickup and dropoff areas. The observed trips supply neither a resident register nor a denominator of opportunities for conversation. The separate January taximeter-distance fit in the descriptive baseline conditions on having made a trip.

## Design and audit

The data are the January and April yellow-trip files in each year 2019 through 2025. See [input URLs and hashes](results/tlc_input_manifest.json), [grid manifest](results/tlc_panel.json) and [TLC documentation](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). Restrict pickup timestamps to the named month and both endpoints to the same 260 TLC zones, IDs 2–263 excluding 132 (JFK) and 138 (LGA). EWR is outside this set. Distances are fixed Euclidean distances between polygon area centroids in EPSG:2263, converted to miles as in [the original implementation](src/od_gravity.py). Include both endpoints of the 1–10 mile interval. Intrazonal pairs have centroid distance zero and fall outside the range.

The primary filter requires passenger_count in [1,4], RatecodeID 1, payment_type in {1,2}. The second sample adds the joint category payment_type 0 with both passenger count and rate code missing. The inclusive sample takes every record on the specified geography and dates. The current dictionary calls payment code 0 Flex Fare. The historical meaning of missing fields is a separate data-quality issue. The records come from technology providers, so changes in volume can reflect demand, vehicle availability, reporting coverage and field coding. [TLC dictionary](https://home4.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf)

Use the largest common origin and destination sets with strictly positive in-band margins in every full-month sample, iterating after deleting rows or columns. This outcome-dependent restriction yields 213 origins × 237 destinations intersected with the distance band, or 32,707 directed cells across all 42 estimates. Of these, 5,581 have zero primary trips throughout, 5,195 are positive throughout. A cell with one or more zeros stays in the fit. For each month and sample, the Poisson pseudo-likelihood mean is

`mu_ij = exp(a_i + b_j − gamma log(d_ij))`.

At a trial gamma, iterative proportional fitting matches the row and column sums. Solve for the gamma matching the observed sum of log distance over trips. These three sets of statistics are sufficient for the projection. Location effects absorb positive multiplicatively separable opportunity offsets, since adding log(u_i v_j) is equivalent to shifting a_i and b_j. An offset changes the comparison when it changes the support, imposes restrictions on those effects or supplies nonseparable variation. Positive-margin selection and sample filtering limit generalization.

| Year | January gamma | Trips | Zero cells | April gamma | Trips | Zero cells |
|---|---:|---:|---:|---:|---:|---:|
| 2019 | 1.661114 | 3,538,880 | 12,295 | 1.567308 | 3,573,110 | 12,523 |
| 2020 | 1.590633 | 3,078,200 | 14,420 | 1.514919 | 118,965 | 24,134 |
| 2021 | 1.512151 | 674,469 | 20,054 | 1.407315 | 1,118,942 | 17,276 |
| 2022 | 1.421634 | 1,245,750 | 20,463 | 1.257418 | 1,883,764 | 19,442 |
| 2023 | 1.383564 | 1,544,606 | 20,233 | 1.349341 | 1,645,604 | 20,031 |
| 2024 | 1.458860 | 1,410,439 | 20,969 | 1.426600 | 1,558,490 | 20,536 |
| 2025 | 1.499422 | 1,444,185 | 21,314 | 1.411239 | 1,627,284 | 20,480 |

The common restriction omits 64–812 in-range primary trips per month. Minimum fitted gamma occurs in January 2023 and April 2022 respectively. The large change in April 2020 volume and changes in the share of retained trips caution against interpreting the time slope as a stable structural law. [Recorded supply and selection indicators](results/nyc_selection_diagnostics.json)

## Calendar and spatial sensitivity

Resample contiguous circular seven-day blocks within a month, concatenate and truncate at the original number of days. SeedSequence uses [2185, year, month, 7], with 500 draws, independent between months and shared across the three filters within each month. Exact refits retain the full fixed mask. A resampled zero margin has limiting fitted count zero on all affected cells. Up to 15 rows and 10 columns have this property in a draw. Every observed day contributes positive primary flow. The two deterministic alternatives reweight each weekday to 1/7 of total **day weight**, or retain only days 1–28. They do not force equal numbers of trips per day.

| Primary comparison | Change | 2.5% to 97.5% of date draws | Equal weekday weight | First 28 days |
|---|---:|---:|---:|---:|
| Jan 2019→2025 | −0.161692 | [−0.195875, −0.129070] | −0.162399 | −0.160411 |
| Apr 2019→2025 | −0.156069 | [−0.187920, −0.120646] | −0.156358 | −0.155726 |
| Jan 2019→2023 | −0.277550 | [−0.301573, −0.254099] | −0.278371 | −0.277133 |
| Apr 2019→2023 | −0.217967 | [−0.241876, −0.193690] | −0.216322 | −0.223824 |
| Jan 2023→2025 | +0.115858 | [+0.079984, +0.148280] | +0.115972 | +0.116722 |
| Apr 2023→2025 | +0.061898 | [+0.022580, +0.102141] | +0.059964 | +0.068098 |
| Jan 2024→2025 | +0.040562 | [−0.008093, +0.091636] | +0.043423 | +0.042914 |
| Apr 2024→2025 | −0.015361 | [−0.045869, +0.017638] | −0.015679 | −0.014965 |

For April 2024→2025 the expanded sample changes by +0.159275 and the inclusive sample by +0.129866. Inclusive minus primary is +0.145227 with paired date percentiles [+0.110323, +0.176082]. The older [April-only analysis](results/selection_common_support.json) uses 34,455 cells, giving −0.015324, +0.159699 and +0.130069. Each estimate depends on its declared support.

The dates represent about four weeks in each month. Block wraparound is artificial, and dependence across months, geographic selection, data-provider changes, pandemic conditions and uncertainty over the observation regime are outside these conditional quantiles. For an illustration, April 2019→2025 inclusive has time percentiles [−0.074153, −0.011241] around −0.045347, yet deleting one of eight geographic blocks at both ends gives changes from −0.16795 to +0.04497. These sensitivity calculations address different perturbations. [Geographic results](results/margin_transport.json)

## Verification

[The streamed panel](src/tlc_panel.py) reconciles all 34 previous month/sample totals and matches the nine earlier April daily arrays elementwise after distance restriction. [The bootstrap](src/temporal_bootstrap.py) stores all 21,000 coefficient draws and [170 summaries](results/temporal_7d.json), including every adjacent-year contrast and the OLS slopes. [The audit](src/check_temporal.py) reconstructs the common support from the primary sample alone, regenerates the first and last draws for each sample and solves the point and sampled estimates with a separate conditional multinomial solver. Maximum discrepancies were below 4.5×10⁻¹¹ for the 126 refits and 1.3×10⁻¹⁶ for summary arithmetic. The older nine April coefficients were refitted separately within 2×10⁻¹². [Check output](results/temporal_7d_check.json) · [First failed historical check](results/temporal_7d_check.run.log) · [Successful retry](results/temporal_7d_check_retry.run.log)

The restricted-month design and date perturbations were specified after seeing some earlier point estimates. Selection sensitivities are exploratory. No comparison identifies a digital communication effect.
