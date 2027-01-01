"""Check the stored certificate and a fresh run independently from raw endpoints."""
import csv
from decimal import Decimal, localcontext
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
CATALOG = HERE.parent / "data/current_catalog.csv"
GROUPS = [
    ["AAU-AliqaUma", "AAU-ATLAS"],
    ["Cetus", "Cetus-New", "Cetus-Palca"],
    ["Jhelum-a", "Jhelum-b"],
]
MATRIX = [
    (-0.0548755604162154, -0.8734370902348850, -0.4838350155487132),
    (0.4941094278755837, -0.4448296299600112, 0.7469822444972189),
    (-0.8676661490190047, -0.1980763734312015, 0.4559837761750669),
]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def compare(actual, expected, label):
    check(math.isclose(actual, expected, abs_tol=2e-12, rel_tol=0), label)


def normalized(vector):
    length = math.hypot(*vector)
    return tuple(x / length for x in vector)


def pole(row, rotated):
    if row["name"] == "Sagittarius":
        lon, lat = map(math.radians, (273.8, -14.5))
        return math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)

    # Cross the displaced start point with the endpoint difference in the
    # untilted frame. Rotate the resulting normal, not the individual points.
    endpoints = []
    for prefix in ("end_o.", "end_f."):
        ra = math.radians(float(row[prefix + "ra"]))
        dec = math.radians(float(row[prefix + "dec"]))
        distance = float(row[prefix + "distance"])
        r = distance * math.cos(dec)
        x, y, z = r * math.cos(ra), r * math.sin(ra), distance * math.sin(dec)
        endpoints.append(tuple(a*x + b*y + c*z for a, b, c in MATRIX))
    x, y, z = endpoints[0]
    dx, dy, dz = (b - a for a, b in zip(*endpoints))
    x -= 8.122
    if not rotated:
        z += 0.0208
    nx, ny, nz = y*dz - z*dy, z*dx - x*dz, x*dy - y*dx
    if rotated:
        sine = 0.0208 / 8.122
        cosine = math.sqrt(1 - sine**2)
        nx, nz = cosine*nx + sine*nz, cosine*nz - sine*nx
    return normalized((nx, ny, nz))


def projection(axis):
    return abs(axis[0] + math.sqrt(3) * axis[2]) / 2


def chance(axis):
    # Choose the northern representative. Only the northern cap is reachable
    # since its opposite is at latitude -60 degrees and the radius is < 60.
    height = abs(axis[2])
    offset = 1.6 - math.sqrt(3) * height
    radius = math.sqrt(max(0, 1 - height**2))
    if offset >= radius:
        return 0.0
    if offset <= -radius:
        return 1.0
    return math.atan2(math.sqrt(radius**2 - offset**2), offset) / math.pi


def absorbing_tail(probabilities, k):
    # Keep only states 0,...,k, making k absorbing. Accumulate in decimal.
    with localcontext() as ctx:
        ctx.prec = 48
        mass = [Decimal(1)] + [Decimal(0)] * k
        for value in probabilities:
            p = Decimal(value)
            mass[k] += mass[k - 1] * p
            for j in range(k - 1, 0, -1):
                mass[j] += (mass[j - 1] - mass[j]) * p
            mass[0] *= 1 - p
    return float(mass[k])


def verify_score(record, axes):
    k = sum(projection(axis) >= 0.8 for axis in axes)
    check((record["n"], record["hits"]) == (len(axes), k), "sample size or count")
    compare(record["isotropic_tail"], absorbing_tail(["0.2"] * len(axes), k), "isotropic tail")
    tail = absorbing_tail(map(chance, axes), k)
    compare(record["latitude_tail"], tail, "conditional tail")
    return tail


def verify_geometry(section, rows, rotated):
    axes = {row["name"]: pole(row, rotated) for row in rows}
    members = set(itertools.chain.from_iterable(GROUPS))
    fixed = [axis for name, axis in axes.items() if name not in members]
    check(len(fixed) == 131, "common list")
    check(sum(projection(a) >= 0.8 for a in fixed) == section["fixed_131_hits"] == 29, "common hits")
    verify_score(section["unmerged"], list(axes.values()))
    margin = min(abs(projection(axis) - 0.8) for axis in axes.values())
    compare(section["minimum_threshold_margin"], margin, "margin")
    check(margin > 0.001, "cap boundary")
    check(set(section["group_members"]) == members, "member names")
    for name in members:
        row = section["group_members"][name]
        check(projection(axes[name]) < 0.36, "group projection")
        compare(row["abs_projection"], projection(axes[name]), "projection")
        compare(row["latitude_hit_probability"], chance(axes[name]), "latitude probability")

    choices = {tuple(row["representatives"]): row for row in section["choices"]}
    check(len(choices) == len(section["choices"]) == 12, "duplicate or missing choices")
    tails = []
    for names in itertools.product(*GROUPS):
        retained = [axis for name, axis in axes.items() if name not in members or name in names]
        tails.append(verify_score(choices[names], retained))
    for field in ("hits", "isotropic_tail", "latitude_tail"):
        values = [choice[field] for choice in choices.values()]
        check(section["ranges"][field] == [min(values), max(values)], field + " range")
    # The conditional tail increases with each hit probability. Extreme
    # group probabilities therefore give an independent check of both ends.
    for extreme in (min, max):
        probabilities = [chance(a) for a in fixed]
        probabilities.extend(extreme(chance(axes[name]) for name in group) for group in GROUPS)
        compare(extreme(tails), absorbing_tail(probabilities, 29), "extremal selector")

    means = []
    for group in GROUPS:
        reference = axes[group[0]]
        signed = []
        for name in group:
            axis = axes[name]
            sign = 1 if math.dist(reference, axis) <= math.sqrt(2) else -1
            signed.append([sign * x for x in axis])
        means.append(normalized([math.fsum(column) for column in zip(*signed)]))
    verify_score(section["three_group_means"], fixed + means)


def main():
    with CATALOG.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    excluded = ["ACS", "Monoceros", "Yangtze"]
    kept = [row for row in rows if row["name"] not in excluded]
    check(len(rows) == 141 and len(kept) == 138, "disk cut")
    check(all(row["on"] == "1" for row in rows), "disabled record")
    saved = json.loads((HERE / "representative_sensitivity.json").read_text())
    fresh = json.loads(subprocess.check_output(
        [sys.executable, "-B", str(HERE / "representative_sensitivity.py")], text=True
    ))
    for report in (saved, fresh):
        check(report["catalog_sha256"] == hashlib.sha256(CATALOG.read_bytes()).hexdigest(), "input hash")
        check(report["excluded_names"] == excluded and report["groups"] == GROUPS, "group definitions")
        check(report["asencio_representatives"] == [g[0] for g in GROUPS], "literature choice")
        check(report["target_degrees"] == [180, -60] and report["abs_dot_threshold"] == 0.8, "target")
        for field in ("simplified", "rotated"):
            verify_geometry(report[field], kept, field == "rotated")
    print("PASS stored and fresh reports, 12 choices per geometry, unmerged and three-mean controls")
    for field in ("simplified", "rotated"):
        print(field, json.dumps(fresh[field]["ranges"]))


if __name__ == "__main__":
    main()
