"""Independent re-estimation and selected geometry checks for London 2011–2021."""

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import zipfile

import numpy as np
from scipy.optimize import brentq

from dual_fit import conditional_pair, count_projection


DEFAULT_ROOT = Path("work/d_comparison/london2021")


def digest(path):
    value = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def selected_geometry(rows, old_zip, new_zip):
    import shapefile
    import shapely
    from shapely.geometry import shape

    common = [row for row in rows if row["membership"] == "both"]
    ordered = sorted(common, key=lambda row: float(row["iou"]))
    picked = {ordered[k]["msoa_code"] for k in (0, 1, 48, 481, 914, 962)}
    for threshold in (0.90, 0.95):
        for row in sorted(common, key=lambda item: abs(float(item["iou"]) - threshold))[:2]:
            picked.add(row["msoa_code"])
    picked.add("E02000001")
    picked.update(("E02000151", "E02000248", "E02000514", "E02000947"))
    shapes = {}
    for year, source, code_field in (("2011", old_zip, "MSOA11CD"), ("2021", new_zip, "msoa21cd")):
        shapes[year] = {}
        with zipfile.ZipFile(source) as archive:
            if year == "2011":
                prefixes = ["statistical-gis-boundaries-london/ESRI/MSOA_2011_London_gen_MHW"]
            else:
                prefixes = [name[:-4] for name in archive.namelist() if name.endswith(".shp")]
            for prefix in prefixes:
                reader = shapefile.Reader(shp=io.BytesIO(archive.read(prefix + ".shp")),
                                          shx=io.BytesIO(archive.read(prefix + ".shx")),
                                          dbf=io.BytesIO(archive.read(prefix + ".dbf")))
                for record in reader.iterShapeRecords():
                    code = record.record.as_dict()[code_field]
                    if code not in picked:
                        continue
                    polygon = shape(record.shape.__geo_interface__)
                    if not polygon.is_valid:
                        polygon = shapely.make_valid(polygon)
                    assert code not in shapes[year]
                    shapes[year][code] = polygon
        assert set(shapes[year]) == picked
    saved = {row["msoa_code"]: row for row in common}
    comparisons = []
    for code in sorted(picked):
        a, b = shapes["2011"][code], shapes["2021"][code]
        intersection = a.intersection(b).area
        union = a.area + b.area - intersection
        value = intersection / union
        error = value - float(saved[code]["iou"])
        assert abs(error) < 1e-10
        comparisons.append({"msoa": code, "iou": value, "difference": error})
    return comparisons


def mean_distance_gamma(x, exposure, outcome):
    observed_mean = float(x @ outcome / outcome.sum())

    def score(gamma):
        weights = exposure * np.exp(-gamma * x)
        return float(x @ weights / weights.sum()) - observed_mean

    return float(brentq(score, -5, 5, xtol=1e-13))


def opportunity(flows, populations, x, band, keep):
    first, second = np.where(np.triu(band, 1) & keep[:, None] & keep[None, :])
    gammas = np.empty((2, 2))
    for year in range(2):
        workers = flows[year].sum(axis=1)
        together = (flows[year, first] * flows[year, second]).sum(axis=1)
        resident_exposure = populations[year, first] * populations[year, second]
        worker_exposure = workers[first] * workers[second]
        gammas[year] = (mean_distance_gamma(x[first, second], resident_exposure, together),
                        mean_distance_gamma(x[first, second], worker_exposure, together))
    return gammas[1] - gammas[0]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--geometry", action="store_true",
                        help="also read the two locally saved source geometry archives")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = args.root
    analysis_path = root / "review/inputs/analysis.json"
    flow_path = root / "common_msoa/results/flows.json"
    fit_path = root / "common_msoa/results/fits.json"
    geography_path = root / "common_msoa/results/msoa_comparison.csv"
    analysis = json.loads(analysis_path.read_text())
    flows = json.loads(flow_path.read_text())
    reference = json.loads(fit_path.read_text())
    with geography_path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    both = [row for row in rows if row["membership"] == "both"]
    assert len(rows) == 1022 and len(both) == 963
    assert all(row["lad_code_stable"] == row["lad_name_stable"] == "True" for row in both)
    assert [sum(float(row["iou"]) >= threshold for row in both) for threshold in (.9, .95)] == [920, 900]

    distance = np.asarray(analysis["distances_fixed_km"], dtype=float)
    band = (distance >= 2) & (distance <= 50)
    x = np.log(np.where(band, distance, 1))
    assert int(band.sum()) == 992
    populations = np.stack([analysis["population_all_ages"][year] for year in ("2011", "2021")]).astype(np.int64)
    homes = analysis["residence_names"]
    workplaces = analysis["workplace_names"]
    home_index = {part: index for index, name in enumerate(homes) for part in name.split(",")}
    transform = np.zeros((33, 32), dtype=np.int64)
    for index, name in enumerate(workplaces):
        transform[index, home_index[name]] = 1
    blocks = analysis["residence_blocks_indices_zero_based"]
    keep_sets = [np.ones(32, dtype=bool)]
    for block in blocks:
        keep = np.ones(32, dtype=bool)
        keep[block] = False
        keep_sets.append(keep)
    assert len(keep_sets) == 9 and sorted(sum(blocks, [])) == list(range(32))

    result = {"complete": False, "support_counts": [len(both), 920, 900], "scenarios": {}}
    for scenario in ("full", "common_stable", "iou_ge_0_90", "iou_ge_0_95"):
        records = []
        for year in ("2011", "2021"):
            item = flows["years"][year]
            entry = item["full"] if scenario == "full" else item["scenarios"][scenario]
            records.append(entry["selected_32_by_33"])
        split = np.asarray(records, dtype=np.int64)
        merged = split @ transform
        assert split.shape == (2, 32, 33) and merged.shape == (2, 32, 32)
        assert np.all(np.diagonal(merged, axis1=1, axis2=2) == 0)
        fit_refs = reference["scenarios"][scenario]
        changes = []
        maximum_error = 0.0
        for k, keep in enumerate(keep_sets):
            mask = band & keep[:, None] & keep[None, :]
            separate = [count_projection(merged[t], x, mask)[0]["coef"][0] for t in range(2)]
            pair = conditional_pair(merged, x, mask)[0]["coef"][0]
            commute = [separate[1] - separate[0], pair]
            split_change = opportunity(split, populations, x, band, keep)
            merged_change = opportunity(merged, populations, x, band, keep)
            targets = []
            for key in ("commuting_16_plus", "opportunity_split_33_workplaces_16_plus",
                        "opportunity_merged_32_workplaces_16_plus"):
                part = fit_refs[key]
                targets.append(part["full"] if k == 0 else part["residence_block_deletions"][k - 1])
            expected = [targets[0]["delta_gamma_ppml"], targets[0]["delta_gamma_pair"],
                        targets[1]["delta_resident"], targets[1]["delta_worker"],
                        targets[2]["delta_resident"], targets[2]["delta_worker"]]
            actual = np.r_[commute, split_change, merged_change]
            error = float(np.max(np.abs(actual - expected)))
            maximum_error = max(maximum_error, error)
            assert error < 2e-8
            changes.append(actual)
        changes = np.asarray(changes)
        se = np.sqrt(7 / 8 * ((changes[1:] - changes[1:].mean(axis=0)) ** 2).sum(axis=0))
        expected_se = [fit_refs["commuting_16_plus"]["jackknife_se"][name]
                       for name in ("delta_gamma_ppml", "delta_gamma_pair")]
        for name in ("opportunity_split_33_workplaces_16_plus", "opportunity_merged_32_workplaces_16_plus"):
            expected_se.extend(fit_refs[name]["jackknife_se"][key] for key in ("delta_resident", "delta_worker"))
        se_error = float(np.max(np.abs(se - expected_se)))
        assert se_error < 2e-8
        result["scenarios"][scenario] = {"point": changes[0].tolist(), "jackknife_se": se.tolist(),
                                         "max_point_or_deletion_error": maximum_error,
                                         "max_se_error": se_error,
                                         "flow_totals": split.sum(axis=(1, 2)).tolist()}
    sources = [analysis_path, flow_path, fit_path, geography_path,
               Path(__file__).resolve().relative_to(Path.cwd().resolve()),
               Path("src/dual_fit.py")]
    if args.geometry:
        old_zip = root / ".private/inputs/london-boundaries2011.zip"
        new_zip = root / ".private/inputs/london-msoa2021.zip"
        result["selected_geometry"] = selected_geometry(rows, old_zip, new_zip)
        sources.extend((old_zip, new_zip))
    else:
        result["selected_geometry"] = "Not checked in this invocation"
    result["input_sha256"] = {str(path): digest(path) for path in sources}
    result["complete"] = True
    with args.out.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print("PASS four supports, all block deletions and opportunity fits")
    if args.geometry:
        print("PASS selected original polygon intersections")


if __name__ == "__main__":
    main()
