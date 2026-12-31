"""Check reported statistics using only the saved aggregate results, offline."""
import hashlib
import json
import math
from pathlib import Path

import numpy as np

SAMPLES = ("filtered", "filtered_plus_flex", "all_zone_trips")
FILES = {}


def read(name):
    p = Path(name)
    if p.suffix != ".json":
        p = Path("results") / (name + ".json")
    raw = p.read_bytes()
    FILES[str(p)] = hashlib.sha256(raw).hexdigest()
    obj = json.loads(raw)
    if "complete" in obj:
        assert obj["complete"]
    return obj


def same(x, y, atol=1e-10):
    np.testing.assert_allclose(x, y, rtol=0, atol=atol)


def quantiles(draws):
    return np.quantile(draws, [0.025, 0.5, 0.975], axis=0)


def taxi():
    month = read("temporal_7d")
    quarter = read("q2_7d")
    pairs = read("q2_pair_7d")
    check = read("q2_draws_check")
    audit = read("q2_source_audit")
    assert len(audit["records"]) == 9
    assert sum(r["raw"] for r in audit["records"]) == 33771806
    assert sum(r["aligned_daily_cells"] for r in audit["records"]) == 55364400
    assert len(check["fits"]) == 501 and max(check["maxima"].values()) < 5e-11
    assert sum(len(v["fits"]) for v in read("q2_composition")["designs"].values()) == 57
    assert read("dual_transport")["fit_count"] == 261
    for result, size, cells in ((month, 42, 32707), (quarter, 9, 32138)):
        assert result["metadata"]["support"]["cells"] == cells
        assert len(result["records"]) == size
        rows = {(r["year"], r["month"], r["sample"]): r for r in result["records"]}
        assert len(rows) == size
        for r in rows.values():
            assert len(r["samples"]) == 500 and sum(r["by_day"]) == r["trips"]
        for m in ((1, 4) if size == 42 else (None,)):
            for sample in SAMPLES:
                baseline = result["summary"]
                if m is None:
                    comparisons = {key: v[sample] for key, v in baseline.items()}
                else:
                    comparisons = baseline[str(m)][sample]["changes"]
                for key, reference in comparisons.items():
                    early, late = map(int, key.split("_"))
                    a, b = rows[early, m, sample], rows[late, m, sample]
                    same(b["gamma"] - a["gamma"], reference["point"])
                    same(quantiles(np.subtract(b["samples"], a["samples"])), reference["percentiles"])
    assert len(pairs["draws"]) == 500 and len(pairs["spatial"]) == 8
    assert [i for i, r in enumerate(pairs["draws"]) if r["lost"]] == [7, 96, 397, 473]
    values = np.array([[d["fits"][s]["delta"] for s in SAMPLES] for d in pairs["draws"]])
    assert (values[:, 0] > 0).all() and (values[:, 1:] < 0).all()
    for k, s in enumerate(SAMPLES):
        same(quantiles(values[:, k]), pairs["summary"][s]["date_quantiles"])
    difference = pairs["summary"]["all_zone_trips_minus_filtered"]
    same(quantiles(values[:, 2] - values[:, 0]), difference["date_quantiles"])
    same(difference["point"], pairs["summary"][SAMPLES[2]]["point"] -
         pairs["summary"][SAMPLES[0]]["point"])
    return dict(monthly_coef_draws=42*500, quarter_ppml_draws=9*500, quarter_pair_draws=3*500,
                inclusive_minus_primary=difference["point"], quantiles=difference["date_quantiles"])


def london():
    old = read("london_independent")["bands"][0]
    compare = read("london_crosscheck")
    assert compare["count_matrices_equal"] and len(compare["bands"]) == 5
    assert max(r["max_absolute_coefficient_difference"] for r in compare["bands"]) < 3e-10
    new = read("london_matched")
    assert new["reps"] == 1000 and new["inputs"]["cross_32_lost_75_plus"] == 7438
    for key in ("matched_32", "matched_33", "unmatched_33"):
        block = new[key]
        assert np.shape(block["draws"]) == (1000, 4)
        same(quantiles(block["draws"]), block["percentiles"])
        same(np.std(block["deletions"], axis=0)*math.sqrt(7), block["jackknife_se"])
    merge = new["matched_mergers"]
    core = merge["core"]
    assert set(merge["mergers"][core-1]) == {"Westminster", "City of London"}
    gamma = np.array(merge["point_gamma"])[1]
    delta = gamma[1] - gamma[0]
    assert len(delta) == 529 and np.flatnonzero(delta * delta[0] < 0).tolist() == [core]
    prod = merge["checks"]["product"]
    flips = np.array(prod["combined"])[:, 1] * np.array(prod["split"])[:, 1] < 0
    assert flips.sum() == 875
    counts = prod["summary"]["worker"]["all"]["flipped_count"]
    assert int(np.sum(flips & (np.asarray(counts) == 1))) == 154
    return dict(pcr_14159=old["full"]["values"], age_matched=new["matched_32"]["point"][:2],
                split_worker=delta[0], merged_worker=delta[core], product_flips=int(flips.sum()))


def jobs():
    annual = read("work/a_lodes/annual_lodesmap_ny.json")
    checked = read("ny_jobs_check")
    assert checked["totals"]["source_rows"] == 52317512
    assert checked["totals"]["model_fits"] == 248 and max(checked["maxima"].values()) < 3e-12
    manifest = read("work/a_lodes/lodesmap_inputs.json")
    sources = {r["year"]: r for r in manifest if r["state"] == "ny" and r["origin"] == "h_geo"}
    assert sorted(sources) == list(range(2002, 2023))
    for item in annual["file_manifest"]:
        assert item["sha256"] == sources[item["year"]]["sha256"]
    grouped = annual["groups"]["64"]["annual"]
    first, last = [grouped[i]["bands"]["2_50_km"] for i in (0, -1)]
    obs = [last["gamma"]-first["gamma"], last["directed_pair_change_vs_2002"],
           last["opportunity"]["gamma"]-first["opportunity"]["gamma"]]
    rows = read("work/a_lodes/bootstrap_2002_2022_km_500.json")["replicates"]
    assert len(rows) == 500
    old = np.array([[r[k] for k in ("od_change", "pair_change", "opportunity_change")] for r in rows])
    spatial = read("job_spatial")
    same(quantiles(old), spatial["reference_bootstrap"]["percentiles"])
    assert max(spatial["reference_bootstrap"]["max_error"]) < 3e-11
    changes = spatial["comparisons"]
    assert len(changes) == 3
    same(obs, changes["2002_2022_km"]["full"]["point"][:3])
    for interval in changes.values():
        for label in ("full", "drop_3"):
            fit = interval[label]
            assert np.shape(fit["draws"]) == (1000, 4)
            same(quantiles(fit["draws"]), fit["summary"]["quantiles"])
        paired = np.subtract(interval["drop_3"]["draws"], interval["full"]["draws"])
        same(quantiles(paired), interval["drop_3_minus_full"]["quantiles"])
    return dict(years=len(sources), changes=obs, spatial_resamples=len(rows),
                weighted_comparisons=6*1000)


def acs():
    data = read("acs_signs")
    broad = data["series"]["any"]
    annual = read("temporal_7d")["summary"]
    years = np.array(data["years"])
    assert years.tolist() == [2019, 2021, 2022, 2023, 2024]
    x = np.column_stack((broad["percent"], *[
        [annual[str(m)]["filtered"]["years"][str(y)]["point"] for y in years] for m in (1, 4)
    ]))
    design = np.column_stack((np.ones(5), years-years.mean()))
    residual = x - design @ np.linalg.lstsq(design, x, rcond=None)[0]
    out = {}
    for key, series in (("level_r", x), ("detrended_r", residual)):
        r = np.corrcoef(series.T)[0, 1:]
        same(r, [broad["comparisons"][f"{m:02d}_filtered"][key] for m in (1, 4)])
        out[key] = r.tolist()
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable Python assertions for this audit.")
    output = dict(taxi=taxi(), london=london(), jobs=jobs(), acs=acs(), validated_files=FILES)
    print(json.dumps(output, indent=2, allow_nan=False))
