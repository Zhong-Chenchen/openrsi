#!/usr/bin/env python3
"""Direct replay of the seed-zero example without the main verifier's parser."""

import hashlib
from pathlib import Path


RAW = Path(__file__).resolve().parents[2] / "sources" / "raw"
EXPECTED = {
    "02": ((873, 852, 499087), (912, 901, 499813)),
    "03": ((764, 728, 499853), (797, 771, 499509)),
    "04": ((762, 726, 499973), (794, 768, 499628)),
}


def read_slots(code):
    slots = {}
    text = (RAW / f"Li1Si1_{code}_summary.txt").read_text(encoding="utf-8")
    for line in text.splitlines():
        identifier, message, energy, _, _, _, _, _, step = line.split(", ", 8)
        slot = int(identifier.rsplit("_", 1)[1])
        if slot > 2000:
            continue
        if message == "" and energy.endswith(" eV"):
            kind = "clean"
            steps = int(step)
        elif ("Electronic convergence reached: True" in message
              and "Ionic convergence reached: False" in message):
            kind, steps = "ionic", 2000
        else:
            kind, steps = "other", None
        if slot in slots:
            raise ValueError(f"Duplicate slot {slot}")
        slots[slot] = (kind, steps)
    return slots


def direct_replay(code, optimistic):
    slots = read_slots(code)
    order = sorted(range(1, 2001), key=lambda slot: hashlib.sha256(
        f"PC1909|0|{code}|{slot}".encode("utf-8")).digest())
    spent = successes = completed = 0
    for slot in order:
        kind, step = slots.get(slot, ("other", None))
        if kind == "clean":
            cost, credit = step, 1
        elif optimistic and kind == "other":
            cost, credit = 0, 1
        else:
            cost, credit = 2000, 0
        if spent + cost > 500000:
            break
        spent += cost
        successes += credit
        completed += 1
    return completed, successes, spent


def main():
    print("Independent seed-zero direct replay, B=500000")
    for code, expected in EXPECTED.items():
        lower = direct_replay(code, False)
        upper = direct_replay(code, True)
        if (lower, upper) != expected:
            raise AssertionError((code, lower, upper, expected))
        print(f"{code} lower={lower} upper={upper} MATCH")
    print("INDEPENDENT REPLAY PASS")


if __name__ == "__main__":
    main()
