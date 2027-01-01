"""Enumerate the three representative choices from Asencio et al., §2."""
import hashlib
import itertools
import json
import math

import astropy_coordinate_audit as coords
from longitude_null import poisson_binomial_tail, prob_hit


# In each group the first entry is the representative in 2508.05733v2, p. 3.
GROUPS = (
    ("AAU-AliqaUma", "AAU-ATLAS"),
    ("Cetus", "Cetus-New", "Cetus-Palca"),
    ("Jhelum-a", "Jhelum-b"),
)
DISK_MASK = {"ACS", "EBS", "Monoceros", "Yangtze"}
TARGET = coords.vec_lb(180, -60)
THRESHOLD = 0.8


def hit(axis):
    return abs(coords.dot(TARGET, axis)) >= THRESHOLD


def longitude_probability(axis):
    horizontal = math.hypot(*axis[:2]) * math.hypot(*TARGET[:2])
    return prob_hit(horizontal, abs(axis[2]) * TARGET[2], THRESHOLD)


def mean_axis(axes):
    """Align each sign to the first member before normalizing the sum."""
    signs = [1 if coords.dot(axes[0], axis) >= 0 else -1 for axis in axes]
    return coords.unit([sum(s * x for s, x in zip(signs, col)) for col in zip(*axes)])


def score(axes):
    count = sum(map(hit, axes))
    n = len(axes)
    # Each isotropic unoriented axis has hit probability exactly 1/5.
    numerator = sum(math.comb(n, j) * 4 ** (n - j) for j in range(count, n + 1))
    return {
        "n": n,
        "hits": count,
        "isotropic_tail": numerator / 5 ** n,
        "latitude_tail": poisson_binomial_tail(map(longitude_probability, axes), count),
    }


def evaluate(rows, geometry):
    axes = {row["name"]: coords.current_axis(row, geometry) for row in rows}
    members = list(itertools.chain.from_iterable(GROUPS))
    fixed = [axis for name, axis in axes.items() if name not in members]
    if len(fixed) != 131 or len(set(members)) != 7:
        raise ValueError("Expected 131 common axes and seven distinct group members")
    choices = []
    for names in itertools.product(*GROUPS):
        sample = fixed + [axes[name] for name in names]
        choices.append({"representatives": names, **score(sample)})
    ranges = {}
    for field in ("hits", "isotropic_tail", "latitude_tail"):
        values = [choice[field] for choice in choices]
        ranges[field] = [min(values), max(values)]
    means = [mean_axis([axes[name] for name in group]) for group in GROUPS]
    return {
        "unmerged": score(list(axes.values())),
        "fixed_131_hits": sum(map(hit, fixed)),
        "group_members": {
            name: {
                "abs_projection": abs(coords.dot(TARGET, axes[name])),
                "latitude_hit_probability": longitude_probability(axes[name]),
            }
            for name in members
        },
        "minimum_threshold_margin": min(
            abs(abs(coords.dot(TARGET, axis)) - THRESHOLD) for axis in axes.values()
        ),
        "choices": choices,
        "ranges": ranges,
        "three_group_means": score(fixed + means),
    }


def main():
    rows = coords.parse_current()
    names = {row["name"] for row in rows}
    if len(rows) != 141 or len(names) != 141 or any(row["on"] != "1" for row in rows):
        raise ValueError("Expected the 141 enabled unique names")
    selected = [row for row in rows if row["name"] not in DISK_MASK]
    if names & DISK_MASK != {"ACS", "Monoceros", "Yangtze"}:
        raise ValueError("Unexpected disk-mask membership")
    report = {
        "catalog_sha256": hashlib.sha256((coords.DATA / "current_catalog.csv").read_bytes()).hexdigest(),
        "target_degrees": [180, -60],
        "abs_dot_threshold": THRESHOLD,
        "excluded_names": sorted(names & DISK_MASK),
        "groups": GROUPS,
        "asencio_representatives": [group[0] for group in GROUPS],
        "simplified": evaluate(selected, coords.gc_simplified),
        "rotated": evaluate(selected, coords.gc_astropy_geometry),
    }
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
