#!/usr/bin/env python3
"""Independent audit of the neighboring GOES injection results.

Reads NOAA CSV, AFINO catalogue and saved JSON, without importing or modifying
the implementation under review. Requires NumPy, used in one CPU thread.
"""

import csv
import datetime as dt
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
GOES = BASE.parent / "goes"
DATES = ("20110209", "20110213", "20110214", "20110215", "20110216", "20110218", "20110224", "20110228")
P = (16.0, 32.0, 64.0)
AMPS = (0, .000125, .00025, .0005, .001, .002, .004, .008, .016, .032, .064, .128, .256, .512)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seconds(text):
    return int(text[:2]) * 3600 + int(text[2:4]) * 60 + float(text[4:])


def load_day(date):
    path = GOES / "data" / f"g15_xrs_2s_{date}.csv"
    with path.open(newline="") as handle:
        for line in handle:
            if line.startswith("time_tag,A_QUAL_FLAG"):
                break
        else:
            raise ValueError(f"No XRS table header: {path}")
        reader = csv.DictReader(handle, fieldnames=line.strip().split(","))
        t, y, q = [], [], []
        midnight = dt.datetime.strptime(date, "%Y%m%d")
        for row in reader:
            when = dt.datetime.fromisoformat(row["time_tag"])
            if when.date() != midnight.date():
                raise ValueError(f"Unexpected timestamp date: {when}")
            t.append((when - midnight).total_seconds())
            y.append(float(row["B_FLUX"]))
            q.append(int(row["B_QUAL_FLAG"]))
    t, y, q = np.asarray(t), np.asarray(y), np.asarray(q)
    if not np.all(np.diff(t) > 0):
        raise ValueError(f"Non-increasing time series: {date}")
    return t, y, q


def moving_detrend(x, width):
    if width == 0:
        return x.copy()
    kernel = np.ones(width) / width
    return x - np.convolve(np.pad(x, (width // 2, width // 2), mode="reflect"), kernel, mode="valid")


def target_score(series, dt_s, period, width):
    clean = moving_detrend(series, width)
    spectrum = np.abs(np.fft.rfft((clean - clean.mean()) * np.hanning(len(clean)))) ** 2
    freq = np.fft.rfftfreq(len(clean), dt_s)
    k = int(np.argmin(abs(freq - 1 / period)))
    side = (freq >= .5 / period) & (freq <= 3 / period) & (abs(np.arange(len(freq)) - k) > 2)
    if side.sum() < 5:
        raise ValueError("Insufficient sideband")
    near = np.arange(max(k - 1, 1), min(k + 2, len(freq)))
    return float(np.max(spectrum[near]) / (np.median(spectrum[side]) / math.log(2)))


def main():
    reviewed_paths = [GOES/"inject_goes.py", GOES/"calibrated_injections.py",
                      GOES/"results/calibrated_injections.json", GOES/"results/calibrated_summary.json",
                      GOES/"results/injection_recovery.csv", GOES/"results/afino_catalogue.csv"]
    reviewed_paths.extend(GOES/"data"/f"g15_xrs_2s_{date}.csv" for date in DATES)
    reviewed_hashes = {str(path.relative_to(GOES)): sha(path) for path in reviewed_paths}
    cat = list(csv.DictReader((GOES / "results/afino_catalogue.csv").open()))
    selected = [r for r in cat if r["date"] in DATES and r["instrument"] == "GOES"
                and r["waveband"] == "1-8A" and int(r["duration_s"]) >= 400]
    nominal = list(csv.DictReader((GOES / "results/injection_recovery.csv").open()))
    nominal_16 = {(r["date"], r["start"]): r for r in nominal if float(r["period_s"]) == 16}
    saved = json.loads((GOES / "results/calibrated_injections.json").read_text())
    settings = saved["results"]
    summary = json.loads((GOES / "results/calibrated_summary.json").read_text())
    days = {date: load_day(date) for date in DATES}
    event_results, time_series = [], {}
    for event in selected:
        date, start = event["date"], event["start"]
        start_s, end_s = seconds(start), seconds(event["end"])
        if end_s <= start_s:
            raise ValueError("Cross-midnight event")
        t, flux, quality = days[date]
        good = (quality == 0) & np.isfinite(flux) & (flux > 0)
        event_range = (t >= start_s) & (t <= end_s)
        valid = event_range & good
        early_raw = (t >= start_s - 120) & (t < start_s - 20)
        early = early_raw & good
        tt, yy = t[valid], flux[valid]
        grid = np.arange(start_s, end_s, 2.0)
        interp = np.interp(grid, tt, yy)
        bg = float(np.median(flux[early]))
        interpolated_scale = float(np.max(interp) - bg)
        native_scale = float(np.max(yy) - bg)
        prior = nominal_16[(date, start)]
        assert int(prior["sample_count_raw"]) == int(event_range.sum())
        assert int(prior["good_count"]) == int(valid.sum())
        assert math.isclose(float(prior["native_median_cadence_s"]), float(np.median(np.diff(tt))), abs_tol=1e-9)
        assert math.isclose(float(prior["peak_minus_preflare_operational_W_m2"]), interpolated_scale, rel_tol=1e-12)
        record = {"date": date, "start": start, "duration_s": int(event["duration_s"]),
                  "raw": int(event_range.sum()), "good": int(valid.sum()), "early_good": int(early.sum()),
                  "early_bad_or_nonpositive": int(early_raw.sum() - early.sum()),
                  "max_gap_seconds": float(np.max(np.diff(tt))), "interpolation_grid_samples": len(grid),
                  "front_extrapolation_seconds": max(0.0, float(tt[0] - grid[0])),
                  "back_extrapolation_seconds": max(0.0, float(grid[-1] - tt[-1])),
                  "interpolated_peak_relative_to_native": interpolated_scale / native_scale,
                  "usable_by_400_sample_guard": len(grid) >= 400,
                  "can_contain_400s_at_2s_sampling": len(grid) >= 200}
        # Check what fraction of the 32 deterministic phases produces any
        # negative flux in the full observed window at each injection strength.
        t0 = grid - grid[0]
        for amplitude in (.064, .128, .256, .512):
            negatives = [np.any(interp + amplitude * interpolated_scale * np.sin(2*np.pi*t0/32 + 2*np.pi*k/32) < 0)
                         for k in range(32)]
            record[f"negative_flux_phases_at_{amplitude:g}"] = int(sum(negatives))
        event_results.append(record)
        time_series[(date, start)] = (grid, interp, interpolated_scale)
    unique = [r for r in settings if r["period_seconds"] == 16.0]
    null_hits = sum(r["heldout_null_hits_global"] for r in unique)
    null_trials = sum(r["heldout_null"] for r in unique)
    controls = sum(r["any_control_above_threshold"] is True for r in unique)
    assert len(unique) == summary["n_detector_settings"]
    assert null_hits == summary["model_conditional_heldout_hits"]
    assert null_trials == summary["model_conditional_heldout_trials"]
    assert controls == summary["observed_frequency_control_any_hits"]
    assert all((r["response"][0] == 1.0) == r["baseline_above_threshold"] for r in settings)
    assert all(r["first_grid_m50"] is None for r in settings if r["baseline_above_threshold"])
    drops = sum(any(r["response"][i+1] < r["response"][i] for i in range(len(AMPS)-1)) for r in settings)
    below_after_first_crossing = 0
    negative_at_m50 = []
    for row in settings:
        crossing = next((i for i, value in enumerate(row["response"]) if value >= .5), None)
        if crossing is not None and any(value < .5 for value in row["response"][crossing+1:]):
            below_after_first_crossing += 1
        if row["first_grid_m50"] is None:
            continue
        grid, trace, scale = time_series[(row["date"], row["start"])]
        if row["window"] == "peak_400s":
            peak = int(np.argmax(trace))
            left = max(0, min(len(trace) - 200, peak - 100))
            grid, trace = grid[left:left+200], trace[left:left+200]
        count = sum(np.any(trace + row["first_grid_m50"] * scale *
                           np.sin(2*np.pi*(grid-grid[0])/row["period_seconds"] + 2*np.pi*k/32) < 0)
                    for k in range(32))
        if count:
            negative_at_m50.append({"date": row["date"], "start": row["start"], "window": row["window"],
                                    "detrend_seconds": row["detrend_seconds"],
                                    "period_seconds": row["period_seconds"], "m50": row["first_grid_m50"],
                                    "n_negative_phases": int(count)})

    # Direct time-domain injection, not the implementation's Fourier linearity
    # shortcut: verify every amplitude and phase for one well-observed event,
    # in each filter/crop/period setting. Exact threshold values are from the
    # stored run, so this validates the response, not the null calibration.
    chosen = ("20110213", "172801")
    grid, trace, scale = time_series[chosen]
    direct_checks = []
    for row in settings:
        if (row["date"], row["start"]) != chosen:
            continue
        g, x = grid, trace
        if row["window"] == "peak_400s":
            peak = int(np.argmax(trace))
            left = max(0, min(len(trace) - 200, peak - 100))
            g, x = grid[left:left+200], trace[left:left+200]
        width = int(row["detrend_seconds"]) // 2
        period, threshold = row["period_seconds"], row["threshold_global_3freq"]
        base = target_score(x, 2.0, period, width)
        if not math.isclose(base, row["baseline_score"], rel_tol=1e-8, abs_tol=1e-8):
            raise ValueError(f"Baseline target score differs: {row['window']}/{width}/{period}")
        response = []
        for amp in AMPS:
            hits = 0
            for k in range(32):
                wave = np.sin(2*np.pi*(g-g[0])/period + 2*np.pi*k/32)
                hits += target_score(x + amp*scale*wave, 2.0, period, width) > threshold
            response.append(hits / 32)
        if response != row["response"]:
            raise ValueError(f"Direct injection response differs: {row['window']}/{width}/{period}")
        direct_checks.append({"window": row["window"], "width_seconds": row["detrend_seconds"],
                              "period_seconds": period, "grid_levels": len(AMPS), "phases": 32})
    if len(direct_checks) != 18:
        raise ValueError(f"Expected 18 direct response checks, found {len(direct_checks)}")
    by_setting = {(r["date"], r["start"], r["window"], r["detrend_seconds"], r["period_seconds"]): r
                  for r in settings}
    negative_keys = {(r["date"], r["start"], r["window"], r["detrend_seconds"], r["period_seconds"])
                     for r in negative_at_m50}
    ratios, positive_ratios = [], []
    for date, start in time_series:
        key0, key30 = (date, start, "full", 0, 64.0), (date, start, "full", 30, 64.0)
        if key0 not in by_setting or key30 not in by_setting:
            continue
        a, b = by_setting[key0]["first_grid_m50"], by_setting[key30]["first_grid_m50"]
        if a is None or b is None:
            continue
        ratios.append(b/a)
        if key0 not in negative_keys and key30 not in negative_keys:
            positive_ratios.append(b/a)
    if {str(path.relative_to(GOES)): sha(path) for path in reviewed_paths} != reviewed_hashes:
        raise RuntimeError("Input or implementation changed during review; rerun")
    output = {"reviewed_sha256": reviewed_hashes,
              "events": len(event_results), "label_counts": dict(Counter(e["detection"] for e in selected)),
              "min_early_good": min(e["early_good"] for e in event_results),
              "total_bad_or_nonpositive_in_event_windows": sum(e["raw"] - e["good"] for e in event_results),
              "total_bad_or_nonpositive_in_preflare_windows": sum(e["early_bad_or_nonpositive"] for e in event_results),
              "max_native_gap_seconds": max(e["max_gap_seconds"] for e in event_results),
              "max_front_extrapolation_seconds": max(e["front_extrapolation_seconds"] for e in event_results),
              "max_back_extrapolation_seconds": max(e["back_extrapolation_seconds"] for e in event_results),
              "native_vs_interpolated_scale_ratio_range": [min(e["interpolated_peak_relative_to_native"] for e in event_results),
                                                            max(e["interpolated_peak_relative_to_native"] for e in event_results)],
              "selected_capable_of_400_seconds": sum(e["can_contain_400s_at_2s_sampling"] for e in event_results),
              "admitted_by_400_sample_guard": sum(e["usable_by_400_sample_guard"] for e in event_results),
              "excluded_from_crop": [{"date": e["date"], "start": e["start"], "duration_s": e["duration_s"]}
                                     for e in event_results if not e["usable_by_400_sample_guard"]],
              "events_with_any_negative_flux_at_each_amplitude": {
                   str(a): sum(e[f"negative_flux_phases_at_{a:g}"] > 0 for e in event_results) for a in (.064,.128,.256,.512)},
              "detector_settings": len(unique), "heldout_null_hits": null_hits, "heldout_null_trials": null_trials,
              "real_data_control_exceedances": controls, "baseline_response_zero_checked": len(settings),
              "response_curves_not_monotone": drops,
              "response_curves_fall_below_half_after_first_crossing": below_after_first_crossing,
              "nonphysical_negative_flux_at_first_grid_m50": negative_at_m50,
              "full_64s_30s_over_no_detrend_m50": {
                  "all_matched_n": len(ratios), "all_matched_median": float(np.median(ratios)),
                  "no_negative_in_any_phase_n": len(positive_ratios),
                  "no_negative_in_any_phase_median": float(np.median(positive_ratios))},
              "direct_time_domain_checks": direct_checks}
    text = json.dumps(output, indent=2, sort_keys=True) + "\n"
    (BASE / "independent_goes_checks.json").write_text(text)
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
