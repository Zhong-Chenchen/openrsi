"""Independent numeric tract joins, grouped JT00 recount and annual gravity checks."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from pyproj import Transformer
from scipy.spatial.distance import cdist
from shapely.geometry import shape
from shapely.ops import transform

from dual_fit import conditional_pair, count_projection
from london_opportunities import projection
from selection_common_support import write_output
from validate_tlc_inputs import digest_file

A = Path("work/a_lodes")
CACHE = Path(".cache/ny_job_recount")
GEO = Path(".cache/opportunity_nyc_tracts_2020_simplified.geojson")
COUNTIES = (36005, 36047, 36061, 36081, 36085)
COLUMNS = ["S000", "SA01", "SA02", "SA03", "SE01", "SE02", "SE03", "SI01", "SI02", "SI03"]


def geometry():
    geo = json.loads(GEO.read_text())
    assert geo["crs"]["properties"]["name"].endswith("CRS84")
    tr = Transformer.from_crs("OGC:CRS84", "EPSG:2263", always_xy=True)
    polygons = {}
    for f in geo["features"]:
        key = int(f["properties"]["geoid"])
        polygon = transform(tr.transform, shape(f["geometry"]))
        assert key not in polygons and key // 10**6 in COUNTIES
        assert polygon.is_valid and polygon.area > 0
        polygons[key] = polygon
    ids = np.array(sorted(polygons), dtype=np.int64)
    assert len(ids) == 2325
    xy = np.array([polygons[k].centroid.coords[0] for k in ids])
    area = np.array([polygons[k].area for k in ids])

    def split(group):
        span = np.ptp(xy[group], axis=0)
        dim = 0 if span[0] >= span[1] else 1
        order = sorted(group, key=lambda i: xy[i, dim])
        half = (len(order) + 1) // 2
        return order[:half], order[half:]

    parts = [list(range(len(ids)))]
    for _ in range(6):
        parts = [sub for g in parts for sub in split(g)]
    widest = sorted(range(64), key=lambda g: -max(np.ptp(xy[parts[g]], axis=0)))[:32]
    refined = [p for k, g in enumerate(parts) for p in (split(g) if k in widest else [g])]
    by_size = {}
    for groups in (parts, refined):
        labels = np.empty(len(ids), dtype=int)
        centers = []
        for num, g in enumerate(groups):
            labels[g] = num
            centers.append(np.average(xy[g], axis=0, weights=area[g]))
        by_size[len(groups)] = (labels, np.asarray(centers))
    return ids, xy, by_size


def sum_integer(indices, counts, size):
    # Weighted bincount sums integers exactly at this scale.
    assert counts.sum() < 2**53
    return np.bincount(indices, weights=counts, minlength=size).astype(np.int64)


def match(keys, ids):
    position = np.minimum(np.searchsorted(ids, keys), len(ids) - 1)
    return position, ids[position] == keys


def read_jobs(path, ids, labels):
    source = pq.ParquetFile(path)
    columns = ["h_geo", "w_geo", *COLUMNS]
    home = {n: np.zeros(n, np.int64) for n in labels}
    matrix = {n: np.zeros(n*n, np.int64) for n in labels}
    by_segment = np.zeros((len(COLUMNS), 64*64), dtype=np.int64)
    by_work = np.zeros(64*len(ids), dtype=np.int64)
    by_state = np.zeros((64, 100), dtype=np.int64)
    checked = unmapped_home = unmapped_od = 0
    for batch in source.iter_batches(batch_size=131072, columns=columns, use_threads=False):
        assert not any(col.null_count for col in batch.columns)
        origin, dest = [pc.cast(batch.column(k), pa.int64()).to_numpy() for k in (0, 1)]
        counts = np.stack([c.to_numpy() for c in batch.columns[2:]])
        jobs = counts[0]
        assert (jobs > 0).all() and (counts >= 0).all()
        for k in (1, 4, 7):
            assert np.array_equal(counts[k:k+3].sum(0), jobs)
        checked += len(jobs)
        assert (origin // 10**9 == 36).all()
        i, good_i = match(origin, ids)
        j, good_j = match(dest, ids)
        both = good_i & good_j
        city_i = np.isin(origin // 10**6, COUNTIES)
        city_j = np.isin(dest // 10**6, COUNTIES)
        unmapped_home += int(jobs[city_i & ~good_i].sum())
        unmapped_od += int(jobs[city_i & city_j & ~both].sum())
        for n, codes in labels.items():
            home[n] += sum_integer(codes[i[good_i]], jobs[good_i], n)
            pos = n * codes[i[both]] + codes[j[both]]
            matrix[n] += sum_integer(pos, jobs[both], n*n)
        pos = labels[64][i[good_i]] * 100 + dest[good_i] // 10**9
        by_state += sum_integer(pos, jobs[good_i], 6400).reshape(64, 100)
        a = labels[64][i[both]]
        b = j[both]
        pos = a*64 + labels[64][b]
        for k, segment in enumerate(counts[:, both]):
            by_segment[k] += sum_integer(pos, segment, 64**2)
        by_work += sum_integer(a*len(ids) + b, jobs[both], by_work.size)
    assert source.metadata.num_rows == checked
    assert np.array_equal(by_segment[0], matrix[64])
    by_work = by_work.reshape(64, -1)
    assert np.array_equal(by_work.sum(axis=1), matrix[64].reshape(64, 64).sum(axis=1))
    assert np.array_equal(by_state.sum(axis=1), home[64])
    for n in labels:
        matrix[n] = matrix[n].reshape(n, n)
    tally = dict(rows=checked, missing_home=unmapped_home, missing_internal=unmapped_od,
                 city_jobs=int(matrix[64].sum()), resident_jobs=int(home[64].sum()),
                 work_states=np.flatnonzero(by_state.sum(axis=0)).tolist())
    return matrix, home, by_segment.reshape(-1, 64, 64), by_work, by_state, tally


def model_errors(current, first, exposed, centers, record):
    dist = cdist(centers, centers)
    bands = {"2_50_km": (dist*1.2/3937, 2., 50.), "1_10_mile": (dist/5280, 1., 10.)}
    errors = []
    for label, (d, low, high) in bands.items():
        mask = (d >= low) & (d <= high)
        x = np.log(np.where(mask, d, 1.))
        ref = record["bands"][label]
        assert int(current[mask].sum()) == ref["jobs_in_band"]
        assert int(mask.sum()) == ref["eligible_directed_cells"]
        assert np.count_nonzero(current[mask]) == ref["positive_directed_cells"]
        fit = count_projection(current, x, mask)[0]
        i, j = np.where(np.triu(mask, 1))
        combinations = (current[i]*current[j]).sum(1)
        assert int(combinations.sum()) == ref["opportunity"]["observed_combinations"]
        gamma = projection(x[i, j], exposed[i]*exposed[j], combinations)
        check = dict(od=abs(fit["coef"][0]-ref["gamma"]),
                     opportunity=abs(gamma-ref["opportunity"]["gamma"]))
        if first is not None:
            pair = conditional_pair(np.stack([first, current]), x, mask)[0]
            check["pair"] = abs(pair["coef"][0]-ref["directed_pair_change_vs_2002"])
        assert max(check.values()) < 1e-8, (record["year"], len(centers), label, check)
        errors.append(dict(groups=len(current), band=label, errors=check))
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    pa.set_cpu_count(1)
    pa.set_io_thread_count(1)
    annual_path = A / "annual_lodesmap_ny.json"
    annual = json.loads(annual_path.read_text())
    assert digest_file(GEO) == annual["geometry_sha256"]
    archive = A / "annual_lodesmap_ny_matrices.npz"
    assert digest_file(archive) == annual["grouped_matrices_sha256"]
    saved = dict(np.load(archive))
    ids, xy, groups = geometry()
    labels = {n: g[0] for n, g in groups.items()}
    for n, (assignment, centers) in groups.items():
        assert np.array_equal(assignment, saved[f"tract_group_{n}"])
        assert np.max(abs(centers-saved[f"centers_{n}"])) < 1e-7
    years = [2002, 2014, 2015] if args.pilot else list(range(2002, 2023))
    assert saved["years"].tolist() == list(range(2002, 2023))
    manifest = json.loads((A / "lodesmap_ny_downloads.json").read_text())
    hashes = {r["year"]: r for r in manifest}
    CACHE.mkdir(exist_ok=True)
    meta = dict(years=years, code=digest_file(Path(__file__)), shape_sha256=digest_file(GEO),
                annual_sha256=digest_file(annual_path), archive_sha256=digest_file(archive),
                strata=COLUMNS, files={str(y): hashes[y]["sha256"] for y in years})
    report = dict(metadata=meta, complete=False, records=[])
    if args.out.exists():
        report = json.loads(args.out.read_text())
        assert report["metadata"] == meta
    first = None
    for year in years:
        row = hashes[year]
        idx = year - 2002
        path = A / f"lodes-{year}-tract-h_geo-ny.parquet"
        assert digest_file(path) == row["sha256"]
        file = CACHE / f"{year}.npz"
        prior = next((r for r in report["records"] if r["year"] == year), None)
        if prior:
            assert prior["group_sha256"] == digest_file(file)
            if year == 2002:
                with np.load(file) as data:
                    first = {64: data["flow"][0], 96: data["flow96"]}
            continue
        matrix, home, flow, work, states, audit = read_jobs(path, ids, labels)
        assert audit["rows"] == row["rows"]
        fits = []
        for n, (_, centers) in groups.items():
            ref = annual["groups"][str(n)]["annual"][idx]
            assert ref["year"] == year
            missing = ref["unmapped_geometry_exclusions"]
            assert audit["missing_home"] == missing["resident_jobs_without_geometry"]
            assert audit["missing_internal"] == missing["city_internal_jobs_without_either_geometry"]
            assert np.array_equal(matrix[n], saved[f"flows_{n}"][idx])
            assert np.array_equal(home[n], saved[f"resident_jobs_{n}"][idx])
            base = None if first is None else first[n]
            fits.extend(model_errors(matrix[n], base, home[n], centers, ref))
        if first is None:
            first = matrix
        tmp = file.with_suffix(".partial.npz")
        np.savez_compressed(tmp, flow=flow, flow96=matrix[96], workplaces=work,
                            states=states, groups=labels[64], centers=groups[64][1], xy=xy)
        if file.exists():
            assert digest_file(tmp) == digest_file(file)
        tmp.replace(file)
        report["records"].append(dict(year=year, group_sha256=digest_file(file),
                                      checks=fits, **audit))
        write_output(args.out, report)
        print(datetime.now(timezone.utc).isoformat(), year, audit["rows"], audit["city_jobs"],
              audit["missing_home"], audit["missing_internal"], flush=True)
    results = [m["errors"] for r in report["records"] for m in r["checks"]]
    report["maxima"] = {k:max(r.get(k, 0) for r in results) for k in ("od", "pair", "opportunity")}
    report["totals"] = dict(source_rows=sum(r["rows"] for r in report["records"]),
                            verified_group_cells=len(years)*(64**2+96**2),
                            verified_exposures=len(years)*(64+96),
                            model_fits=sum(map(len, results)))
    report["complete"] = True
    write_output(args.out, report)
    print(report["totals"], report["maxima"], flush=True)


if __name__ == "__main__":
    main()
