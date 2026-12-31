#!/usr/bin/env python3
"""Check city aggregates with independent Decimal accumulators."""

import argparse
import collections
import csv
import decimal
import zipfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pns", required=True)
    parser.add_argument("--aggregates", required=True)
    args = parser.parse_args()

    groups = collections.defaultdict(lambda: [0, decimal.Decimal(0), decimal.Decimal(0),
                                              decimal.Decimal(0), decimal.Decimal(0)])
    with zipfile.ZipFile(args.pns) as archive:
        with archive.open("PNS_2013.txt") as records:
            for record in records:
                if (record[38:39], record[29:31], record[39:40], record[520:521]) != (b"1", b"01", b"1", b"1"):
                    continue
                family_raw, friend_raw = record[543:545].strip(), record[545:547].strip()
                if not family_raw.isdigit() or not friend_raw.isdigit():
                    continue
                family, friends = int(family_raw), int(friend_raw)
                if family > 98 or friends > 98:
                    continue
                try:
                    weight = decimal.Decimal(record[1404:1418].decode().strip())
                except decimal.InvalidOperation:
                    continue
                if not weight.is_finite() or weight <= 0:
                    continue
                row = groups[record[:2].decode()]
                row[0] += 1
                row[1] += weight
                row[2] += weight * family
                row[3] += weight * friends
                row[4] += weight * int(family == 0 and friends == 0)

    with open(args.aggregates, newline="", encoding="utf-8") as handle:
        estimates = list(csv.DictReader(handle))
    assert len(estimates) == len(groups) == 27
    max_difference = 0.0
    for estimate in estimates:
        count, weight, family, friends, zero = groups[estimate["state"]]
        assert count == int(estimate["sample_n"])
        for name, actual in (("weighted_family_mean", family / weight),
                             ("weighted_friend_mean", friends / weight),
                             ("weighted_zero_share", zero / weight)):
            difference = abs(float(actual) - float(estimate[name]))
            max_difference = max(max_difference, difference)
            assert difference < 1e-10, (estimate["state"], name, difference)
    print(f"Verified {len(estimates)} domains. Maximum absolute difference {max_difference:.3g}.")


if __name__ == "__main__":
    main()
