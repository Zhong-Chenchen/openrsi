"""Build the small, aggregate-only tables for the offline refit."""
from pathlib import Path

import numpy as np

from job_geography import bands, load_years
from london_2021_bootstrap import inputs
from london_matched import reconstruct
from q2_longitudinal import setup_quarter
from temporal_bootstrap import PERIODS, setup
from verify_london_independent import read_inputs


def main():
    _, _, km, published = read_inputs(Path(".cache/london_14159"))
    _, _, _, matched, _, _ = reconstruct()
    recent, band, log_distance, labels = inputs()[:4]
    assert np.allclose(log_distance[band], np.log(km[band]), rtol=0, atol=1e-11)
    years = [2002, 2022]
    jobs, _ = load_years(years)
    jobs_log, jobs_mask = bands(jobs[2002]["centers"])["km"]
    job_flows = np.stack([jobs[year]["flow"][0] for year in years])
    ids, x, quarter_mask, _, monthly = setup_quarter()
    _, _, _, january_mask, _, original = setup()
    january_years = [2019, 2021, 2022, 2023, 2024]
    january = np.stack([original[PERIODS.index((year, 1)), 0] for year in january_years])
    quarter = np.stack([sum(monthly[year, m] for m in (4, 5, 6)) for year in (2023, 2025)])
    # The within-zone entries and out-of-band cells play no role in the fits.
    np.savez_compressed(
        "results/flow_tables.npz",
        london_log_km=log_distance, london_mask=band, london_blocks=labels,
        baseline=np.where(band, published, 0), age_matched=np.where(band, matched[0], 0),
        common_2011_2021=np.where(band, recent, 0),
        jobs_log_km=jobs_log, jobs_mask=jobs_mask, jobs=np.where(jobs_mask, job_flows, 0),
        taxi_zones=ids, taxi_log_miles=x, q2_mask=quarter_mask,
        q2=np.where(quarter_mask, quarter, 0).astype(np.int32),
        january_years=january_years, january_mask=january_mask,
        january=np.where(january_mask, january, 0).astype(np.int32),
    )


if __name__ == "__main__":
    main()
