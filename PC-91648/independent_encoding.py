"""Cross-check the certificate's bit encoding against explicit row diagrams."""
from itertools import combinations
from math import comb
from random import Random


def diagram(mask, m):
    positions = [j for j in range(2*m) if mask & (1 << j)]
    assert len(positions) == m
    return tuple(reversed([j-r for r,j in enumerate(positions)]))


def rank(mask, m):
    return sum(comb(j,r+1) for r,j in enumerate(j for j in range(2*m) if mask & (1<<j)))


def check(mask, m):
    row = diagram(mask,m)
    assert all(0 <= row[i] <= m and (i == 0 or row[i] <= row[i-1]) for i in range(m))
    active = [y for y,x in enumerate(row) if x < (row[y-1] if y else m)]
    bit_active = [j for j in range(2*m-1) if mask & (1<<j) and not mask & (1<<(j+1))]
    by_row = {}
    for j in bit_active:
        r = (mask & ((1<<j)-1)).bit_count()
        y = m-1-r
        assert row[y] == j-r
        by_row[y] = j
    assert set(by_row) == set(active)
    for y,j in by_row.items():
        child = mask + (1<<j)
        expected = row[:y]+(row[y]+1,)+row[y+1:]
        assert diagram(child,m) == expected
        r = m-1-y
        assert rank(child,m) == rank(mask,m)+comb(j,r)
        after_rows = [z for z,x in enumerate(expected) if x < (expected[z-1] if z else m)]
        after_bits = [k for k in range(2*m-1) if child & (1<<k) and not child & (1<<(k+1))]
        assert ((j+1) in after_bits) == (y in after_rows)
        north_is_child = (y+1 in after_rows and expected[y+1] == row[y])
        assert ((j-1) in after_bits) == north_is_child
        for other,tag in by_row.items():
            if other != y:
                assert tag in after_bits and other in after_rows


def main():
    rng = Random(91648)
    for m in range(2,16):
        if m <= 7:
            masks = (sum(1<<j for j in c) for c in combinations(range(2*m),m))
            count, coverage = comb(2*m,m), "exhaustive"
        else:
            count, coverage = 5000, "seeded samples"
            masks = (sum(1<<j for j in rng.sample(range(2*m),m)) for _ in range(count))
        for mask in masks:
            check(mask,m)
        formula = m*comb(2*m-1,m-1)
        print(f"n={m-1}: {count} {coverage}; marked-state count {formula}; all transitions PASS",flush=True)


if __name__ == "__main__":
    main()
