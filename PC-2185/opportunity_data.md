# NYC resident-worker pair opportunities, source audit and local analysis

This independent local work was performed on 2026-12-30, approximately 03:23–04:40 UTC. It uses third-party processed extracts that report their source as LODES 8. The official raw LODES files and official 2020 Census cartographic-boundary file were not accessible during this work, so the raw-to-extract processing could not be independently replicated. All downloaded material is in `.cache/`.

## Source, population and opportunity definition

The public Hudson Yards repository provides 27,570 NYC home-tract/year rows for 2009–2020 and a separate 64,515-row statewide home-tract/year worker-total file. Its README and `clean_lodes.py` specify LODES 8 NY `od/main`, JT01 primary jobs, S000, 2020 block codes aggregated by the first 11 digits. A home's `workers` is the number of primary jobs of its residents with a workplace anywhere in New York State in the NY main file. It excludes NY residents with an out-of-state job and is not the total resident population. The origin tracts are in NYC's five counties. The three target work tracts are 36061009901, 36061009902 and 36061009903. They were selected by the source project to study Hudson Yards and its subway extension, and do not cover all NYC work tracts. Its documentation says the reference date is April 1 and notes an unusual 99.02 employment spike in 2018. The source's `flows()` groups the NY main-file rows by residence, creates each destination column and replaces missing destination flows by zero for home tracts with an observed NY worker total. Source access on 2026-12-30 used the pinned Git commit below. [Hudson Yards repository](https://github.com/fshafranov/hudson-yards-subway/tree/72de07228d0cfe0f0794bc49f78789a55ba7ea6a)

For distinct home tracts `i` and `j`, the available aggregate data support the constructed quantity

```text
E_ij,t = workers_i,t * workers_j,t
Y_ij,t = sum over k in the three selected work tracts of flow_i,k,t * flow_j,k,t
```

`Y` counts the combinations implied by the released aggregate primary-job counts under the one-primary-job interpretation. `Y/E` describes pairs of covered resident workers whose registered primary jobs fall in the same one of those three work tracts. It does not identify actual meetings, a shared employer or building, a face-to-face event, communication, all workplaces, or all residents. A workplace establishment address also need not equal the location where work is physically performed. The original files, disclosure protection and geography allocation could not be rechecked directly from Census, and the third-party extraction may contain errors. The repository supplies uncompressed raw-file MD5 values in its manifest, including 2019 `56ee139923b48df4b43fac9fa2e14faa` and 2020 `c80b7a272c668d1981323d87909e3134`; these are the upstream author's claims, not checks of a raw file downloaded here. The GitHub API returned `license: null` for this repository and both geometry mirror repositories, so no redistribution license for their outputs has been established.

The LEHD URL specified by the source has an `od/` directory. The prior local unsuccessful attempt omitted it. A correctly structured 2022 JT00 URL was tested and still failed because DNS timed out. The source pipeline names the linked 2019 JT01 file, which was not individually requested in this session. [2019 official JT01 OD file](https://lehd.ces.census.gov/data/lodes/LODES8/ny/od/ny_od_main_JT01_2019.csv.gz)

## Cached files, provenance and checks

These four files were fetched via GitHub's raw-blob API, verified against the Git blob object IDs and SHA-256, and locally parsed. Timestamps below are the cache-file modification times in UTC.

| Local file | UTC time | Bytes | Git blob ID | SHA-256 |
|---|---|---:|---|---|
| `.cache/opportunity_hudson_flows.csv` | 03:57:57 | 1,048,172 | `a3ad29d3d1c282a1a03498adfb0ab2ebc66ea422` | `3e119e76d580c9bb782a96ce947d235d47089f5ed7a786c47b17e25c64382403` |
| `.cache/opportunity_hudson_workers.csv` | 03:57:57 | 1,398,465 | `ae3e3122f68291c009ba96678ff58d222afd23f5` | `4f3fd43abb5b753a04d6517b3cf6f4cd71a261d019e1e43f20b3ed30dedc5dba` |
| `.cache/opportunity_nyc_tracts_2020_simplified.geojson` | 04:14:55 | 4,163,740 | `14056f58f701bc5dba80612e0654cae4f8d1b401` | `a7c747bedc37fefc67ddeb14a68edf3c6812b71c81d31c28d0d5594c95a7ea33` |
| `.cache/opportunity_nyc_tracts_2023.geojson` | 04:14:54 | 3,144,993 | `7d237507e4b1ee9bf511e2cbff14bb02adb4493f` | `7f31daf83c53c5549ee226dfc9f2434e70ae904b6cc2d16e822813a455dce9d0` |

The NYC 2020 geometry is a processed web GeoJSON. Its source project says its input was the NYC 2020 Census Tracts Socrata dataset `63ge-mke6` and its build script simplifies web geometry at a 12-foot coverage tolerance or a 6-foot individual-geometry tolerance depending on available topology support. Its source manifest reports an original official GeoJSON SHA-256 of `670b11e76d7844371547c42a70f9e565bd5a433e4ec247479a0d1ed3ff3ef69d`, downloaded by that project's author on 2026-12-04. That original was not downloaded here and its hash was not independently checked. The processed geometry is not the Census cartographic-boundary file used by the Hudson source. [Pinned NYC 2020 geometry mirror](https://github.com/Tomasp371/nyc-affordability-atlas/tree/98fb11d5b5f99f70d20a4286d9af61f806fd541b)

The second project says its geometry originated from `tl_2023_36_tract.shp`, a 2023 TIGER/Line product using 2020 tract boundaries. Its checked ingestion, score and GeoJSON export scripts pass geometry through without an explicit simplification call. The downloaded GeoJSON has `surface_temp_c` and `surface_temp_score` attributes absent from the checked export script, so that script alone does not establish the exact production lineage of this particular file. It is a distinct third-party processed mirror, and the claimed source and transformations have not been independently confirmed from a Census original. [Pinned 2023 TIGER geometry mirror](https://github.com/yj3335/heatdebt/tree/29a3c78ae839d5c72ec46876d62c698577eea6bf)

The 2020 mirror has 2,325 distinct nonempty valid tract geometries and the 2023 mirror 2,327. The latter adds water GEOIDs 36047990100 and 36081990100. Every one of the 27,570 observed tract/year rows matches both mirrors. A match of the GEOID does not imply identical geometry. Of 2,279 home tracts with positive NY employment exposure in every year from 2009–2020, the projected centroid displacement between mirrors has median 1.60 feet, 95th percentile 895.05 feet, 99th percentile 1,725.28 feet and maximum 5,124.37 feet. Eighty-six of these 2,279 tract centroids differ by more than 1,000 feet. The geometry products and vintages differ, and their precise causes were not established here. See `results/opportunity_geometry_check.json`.

Independent matching of the 27,570 rows against the separate worker-total file found no missing or inconsistent tract-year denominator, no duplicated keys, no negative destination values and no row where the sum of the three destination flows exceeds its worker exposure. These checks compare two products of the same source pipeline, so they do not validate the original Census data independently. For example, Bronx tracts 36005000400 and 36005001600 have the following values.

| Year | Workers i, j | Flows `(i,j)` for 99.01, 99.02, 99.03 | `Y` | `E` |
|---:|---|---|---:|---:|
| 2019 | 2,051; 2,186 | (3,4); (2,2); (3,2) | 22 | 4,483,486 |
| 2020 | 1,934; 2,001 | (2,0); (1,2); (1,1) | 3 | 3,869,934 |

The complete data checks, by-year support and zero counts are in `results/opportunity_data_check.json`. The 2019–2020 analysis uses the 2,295 tracts with positive exposure and matched geometry in both years, not the smaller 2,279-tract all-12-year intersection.

