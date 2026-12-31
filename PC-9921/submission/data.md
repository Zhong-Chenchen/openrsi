# Data, provenance and forcing histories

All transport series are **processed CESM model output**, not in-situ observations, and contain annual values of AMOC transport in Sv at 26° N and 1000 m depth as defined in [van Westen et al. (2025), §3.1 and Fig. 2](https://esd.copernicus.org/articles/16/2063/2025/esd-16-2063-2025.html). Files use NetCDF4/HDF5 variables `time` and `Transport`; times are integer model years. The articles and original drawing scripts were consulted to interpret the coordinates. Sv means $10^6$ m³/s.

| Local name | Records | Experiment and role |
|---|---|---|
| `AMOC_hysteresis_4400.nc` | 1–4400 | Standard $0.0003$ Sv/year freshwater ramp up and down; fit, retrospective endpoints, held-out time blocks and original alarm thresholds. |
| `AMOC_transport_depth_0-1000m.nc` | 1–2200 | Published forward standard ramp, independent file; maximum difference from the first half of the full ramp $5.52\times10^{-8}$ Sv. |
| `branch_0600.nc` | 599–1100 | Direct branch at fixed 0.18 Sv, last 50-year mean 15.675 Sv, noncollapsing. |
| `branch_1500.nc` | 1499–2000 | Direct branch at fixed 0.45 Sv, last 50-year mean 12.396 Sv, noncollapsing. |
| `branch_1550.nc` | 1549–2050 | Direct branch at fixed 0.465 Sv, last 50-year mean 12.589 Sv, noncollapsing. |
| `branch_1600.nc` | 1599–2100 | Direct branch at fixed 0.48 Sv, last 50-year mean 0.486 Sv; collapses. |
| `branch_1650.nc` | 1649–1880 | Direct branch at fixed 0.495 Sv, ended early; last 50-year mean 2.005 Sv. |
| `branch_1700.nc` | 1699–1896 | Direct branch at fixed 0.51 Sv, ended early; last 50-year mean 1.228 Sv. |
| `qe_half.nc` | 1999–3050 | Continuation of equilibrated 0.45-Sv branch with hosing $F=0.45+0.00015(t-1999)$ Sv. Published break 0.534 Sv maps to year 2559. This is not a warming scenario. |
| `0600_RCP45.nc`, `0600_RCP85.nc` | 1850–2499 | Initialized at the end of the 0.18-Sv branch, then historical and RCP climate forcing; within-pair history 1850–2005 is identical. RCP4.5 recovers, RCP8.5 enters the low state. |
| `1500_RCP45.nc`, `1500_RCP85.nc` | 1850–2499 | Initialized at the end of the 0.45-Sv branch, then historical and RCP climate forcing; within-pair history 1850–2005 is identical. Both enter the low state. |
| `FOV_index_section_34S.nc` | 1–2200 | Published auxiliary output preserved in the input set; not used by the current computations. |

The 0600/1500/1550 branches start from successive states of the **same** standard hosing run. The 1600/1650/1700 files in this table are the direct `branch_QE` runs; they must not be confused with the separate staged branches initiated from the previous equilibrated branch. The latter established a different bound for the static high-state region in the paper. The first two records in each 502-record stable branch precede the 500-year tail used by the alarm calculation. The last 300, 200 and 100 annual samples are progressively later subsets of that tail, not new simulations. The paper reports approximate equilibration after 300 years; this is not a proof of stationarity.

The historical/RCP trajectories inherit a background freshwater forcing of 0.18 or 0.45 Sv. Historical radiative forcing runs through 2005, RCP forcing runs through 2100, and the 2100 radiative forcing is subsequently held fixed for 400 years. The climate scenarios are additional forcing histories, not conversions from RCP temperature to freshwater flux. The paired histories and source paper establish common ancestry. Monitoring starts in 2006 but the score's 50-year lookback may include historical years; persistence itself starts with 2006 monitoring scores. The low-state event is defined from the future outcome for evaluation only. The code applies no future observations to a score.

Run `python -B src/fetch_data.py` from a fresh checkout. [The manifest](../src/data-manifest.json) records 14 data files and three published drawing scripts, each with its original repository path, byte count, Git blob hash and independent SHA-256. Sources: the [AMOC-Saddle-Node repository](https://github.com/RenevanWesten/AMOC-Saddle-Node) accompanying the [2025 paper](https://doi.org/10.5194/esd-16-2063-2025), and the [SA-AMOC-Collapse repository](https://github.com/RenevanWesten/SA-AMOC-Collapse). Neither third-party scripts nor the raw files are required to be committed here. The downloader verifies existing files without overwriting them. A fresh 17-object download was independently checked in the completed run.
