#!/usr/bin/env python3
"""Independent numerical replay of the public SN 1987A detector baseline.

This script implements Eqs. (A2), (A5), (A6), (A9), (A10), (A12), (B1),
and (A13) of public reference 2308.01403 (without author code). It evaluates
the fiducial Maxwell--Boltzmann fluence (50 B in anti-nu_e, T=4 MeV,
d=50 kpc), detector counts, background means, timing offsets, and simple
late-event Poisson probabilities.
"""
from __future__ import annotations

import json
import math
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.integrate import quad

ROOT = Path(__file__).resolve().parent
REF = "2308.01403"
Q = 1.293
ME = 0.51099895
T = 4.0
DIST_KPC = 50.0
FLUENCE = 3.49e10 / T
TARGETS = {"IMB": 4.55e32, "Kam-II": 1.43e32, "BUST": 1.87e31, "LSD": 8.43e30}
EVENTS = {
    "IMB": [0.000, 0.412, 0.650, 1.141, 1.562, 2.684, 5.010, 5.582],
    "Kam-II": [0.000, 0.107, 0.303, 0.324, 0.507, 0.686, 1.541, 1.728, 1.915,
               9.219, 10.433, 12.439, 17.641, 20.257, 21.355, 23.814],
    "BUST": [-5.247, 0.000, 0.435, 1.710, 7.687, 9.099],
}
BACKGROUND_HZ = {"IMB": 0.0, "Kam-II": 0.187, "BUST": 0.0345, "LSD": 0.012}


def sigma_ibd(E_nu: float) -> float:
    """IBD cross section, Eq. (B1), in cm^2 with energies in MeV."""
    ee = E_nu - Q
    if ee <= ME:
        return 0.0
    beta = -0.07056 + 0.02018 * math.log(E_nu) - 0.001953 * math.log(E_nu) ** 3
    return 1.0e-43 * ee * math.sqrt(ee * ee - ME * ME) * E_nu**beta


def mb_spectrum(E_nu: float) -> float:
    if E_nu < 0.0:
        return 0.0
    return E_nu * E_nu * math.exp(-E_nu / T) / (2.0 * T**3)


def eta_imb(Ee: float) -> float:
    x = Ee / 10.0
    if x <= 1.9:
        return 0.0
    if x < 7.6:
        return max(0.0, min(0.915, 0.3975 * x - 0.02625 * x * x - 0.59))
    return 0.915


def eta_kam(Ee: float) -> float:
    # Eq. (A6): 0.932 / sqrt(1 + [34/(12-7x+x^2)]^2), x=Ee/MeV.
    x = Ee
    if x <= 4.0:
        return 0.0
    den = 12.0 - 7.0 * x + x * x
    if den == 0.0:
        return 0.0
    return 0.932 / math.sqrt(1.0 + (34.0 / den) ** 2)


def eta_bust(Ee: float) -> float:
    return 0.8 * (1.0 - math.exp(-(Ee / 10.17) ** 9)) if Ee > 0 else 0.0


def eta_lsd(Ee: float) -> float:
    if Ee <= 3.7:
        return 0.0
    poly = 1.9684 - 1.124 * Ee + 0.16 * Ee * Ee
    return (1.0 + poly ** (-2.3)) ** (-1.0 / 2.3)


ETAS = {"IMB": eta_imb, "Kam-II": eta_kam, "BUST": eta_bust, "LSD": eta_lsd}


def signal_spectrum(Ee: float, detector: str) -> float:
    E_nu = Ee + Q
    return TARGETS[detector] * FLUENCE * sigma_ibd(E_nu) * mb_spectrum(E_nu) * ETAS[detector](Ee)


def expected_count(detector: str, deadtime: float = 1.0) -> float:
    val, _ = quad(lambda ee: signal_spectrum(ee, detector), ME, 200.0,
                  epsabs=1e-10, epsrel=2e-10, limit=300)
    return deadtime * val


def expected_mean_positron_energy(detector: str) -> float:
    """Mean true positron energy for the detected spectrum (before smearing)."""
    den = expected_count(detector)
    num, _ = quad(lambda ee: ee * signal_spectrum(ee, detector), ME, 200.0,
                  epsabs=1e-9, epsrel=2e-10, limit=300)
    return num / den


def imb_continuation(count: float, mean: float) -> dict:
    """Compare the A2 hard cut to C6 at zero nuisance shifts."""
    root = 10 * (0.3975 - math.sqrt(0.3975**2 - 4*0.02625*0.59)) / (2*0.02625)

    def missing(ee):
        x = ee / 10
        efficiency = 0.3975*x - 0.02625*x*x - 0.59
        return TARGETS["IMB"] * FLUENCE * sigma_ibd(ee+Q) * mb_spectrum(ee+Q) * efficiency

    extra = quad(missing, root, 19., epsabs=1e-13)[0]
    energy = quad(lambda e: e*missing(e), root, 19., epsabs=1e-13)[0]
    return {
        "zero_MeV": root,
        "added_count": extra,
        "added_first_moment_MeV": energy,
        "expected_count_no_deadtime": count + extra,
        "expected_mean_positron_energy_MeV": (count*mean + energy) / (count + extra),
        "expected_count_with_imb_0p86": 0.86*(count + extra),
    }


def poisson_exact_two(lam: float) -> float:
    return math.exp(-lam) * lam * lam / 2.0


def poisson_ge_two(lam: float) -> float:
    return 1.0 - math.exp(-lam) * (1.0 + lam)


def poisson_ge_k(lam: float, k: int) -> float:
    return 1.0 - math.exp(-lam) * sum(lam**j / math.factorial(j) for j in range(k))


def run() -> dict:
    counts = {d: expected_count(d) for d in ETAS}
    mean_positron_energy = {d: expected_mean_positron_energy(d) for d in ETAS}
    counts_with_imb_deadtime = dict(counts)
    counts_with_imb_deadtime["IMB"] = expected_count("IMB", deadtime=0.86)
    bkg = {d: {"13s": rate * 13.0, "6s": rate * 6.0, "7s": rate * 7.0}
           for d, rate in BACKGROUND_HZ.items()}
    first_utc = {
        "IMB": 7 * 3600 + 35 * 60 + 41.374,
        "Kam-II": 7 * 3600 + 35 * 60 + 35.000,
        "BUST": 7 * 3600 + 36 * 60 + 11.818,
    }
    nominal_clock_delta = {d: first_utc[d] - first_utc["IMB"] for d in first_utc}
    kam_gaps = np.diff(EVENTS["Kam-II"]).tolist()
    late = {
        "Kam-II_9s_to_13s_count": sum(9.0 <= t <= 13.0 for t in EVENTS["Kam-II"]),
        "BUST_7.0s_to_13.0s_count": sum(7.0 <= t <= 13.0 for t in EVENTS["BUST"]),
    }
    late_prob = {
        "BUST_exactly2_in_13s": poisson_exact_two(BACKGROUND_HZ["BUST"] * 13.0),
        "BUST_exactly2_from_7_to_13s": poisson_exact_two(BACKGROUND_HZ["BUST"] * 6.0),
        "BUST_atleast2_in_13s": poisson_ge_two(BACKGROUND_HZ["BUST"] * 13.0),
        "BUST_atleast2_from_7_to_13s": poisson_ge_two(BACKGROUND_HZ["BUST"] * 6.0),
    }
    kam_gap = EVENTS["Kam-II"][9] - EVENTS["Kam-II"][8]
    kam_late_window = EVENTS["Kam-II"][11] - EVENTS["Kam-II"][9]
    late_prob.update({
        "Kam-II_zero_background_in_7.304s_gap": math.exp(-BACKGROUND_HZ["Kam-II"] * kam_gap),
        "Kam-II_atleast3_background_in_3.220s_late_window": poisson_ge_k(
            BACKGROUND_HZ["Kam-II"] * kam_late_window, 3),
        "Kam-II_exactly3_background_in_3.220s_late_window": math.exp(-BACKGROUND_HZ["Kam-II"] * kam_late_window)
        * (BACKGROUND_HZ["Kam-II"] * kam_late_window) ** 3 / math.factorial(3),
    })
    # Scale the fiducial fluence to eight IMB events, then ask for no LSD
    # event in the same 13-s window. This is a transparent Poisson diagnostic,
    # not a joint likelihood fit (the source time profile is unavailable here).
    imb8_scale = 8.0 / counts["IMB"]
    return {
        "metadata": {
            "utc": datetime.now(timezone.utc).isoformat(),
            "python": sys.version,
            "platform": platform.platform(),
            "reference": REF,
            "fluence_cm2": FLUENCE,
            "T_MeV": T,
            "distance_kpc": DIST_KPC,
            "quadrature": "scipy.integrate.quad, Ee=[m_e,200] MeV, epsrel=2e-10",
        },
        "expected_counts_no_deadtime": counts,
        "expected_counts_with_imb_0p86": counts_with_imb_deadtime,
        "expected_mean_positron_energy_MeV": mean_positron_energy,
        "IMB_C6_zero_shifts": imb_continuation(counts["IMB"], mean_positron_energy["IMB"]),
        "table_V_expected_mean_positron_energy_target": {"IMB": 30.1, "Kam-II": 20.0, "BUST": 20.5, "LSD": 19.2},
        "table_V_expected_counts_target": {"IMB": 6.4, "Kam-II": 14.0, "BUST": 1.52, "LSD": 0.96},
        "background_means": bkg,
        "first_event_utc_seconds": first_utc,
        "nominal_first_event_delta_vs_IMB_seconds": nominal_clock_delta,
        "clock_uncertainties_seconds": {"IMB": 0.050, "Kam-II": 60.0, "BUST_plus": 2.0, "BUST_minus": 54.0, "LSD": 0.002},
        "event_times_seconds": EVENTS,
        "kam_ii_gaps_seconds": kam_gaps,
        "late_event_counts": late,
        "late_background_poisson": late_prob,
        "lsd_zero_probability_fiducial_13s": math.exp(-counts["LSD"]),
        "lsd_zero_probability_if_fluence_scaled_to_8_imb_events": math.exp(-counts["LSD"] * imb8_scale),
        "imb_atmospheric_muon_expected_in_5.6s": 2.7 * 5.6,
        "imb_atmospheric_muon_observed": 15,
        "imb_burst_trigger_deadtime_fraction": 23.0 * 0.035 / 5.6,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
