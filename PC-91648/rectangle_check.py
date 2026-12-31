"""Independent rational rectangle calculations and checks on the embedded roots."""
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

from independent_check import bellman, boundary, path_probability, path_word

SCALE = 2**31


def bounds(filename):
    lines = Path(filename).read_text().splitlines()
    limit = int(lines[1].split()[0])
    assert int(lines[1].split()[3]) == SCALE
    table = {}
    for line in lines[3:]:
        fields = line.split()
        if len(fields) != 7 or not fields[0].isdigit():
            continue
        width, height, east, north, other_east, other_north = map(int, fields[:6])
        assert (width, height) not in table
        assert 1 <= height <= width <= limit and fields[6] == "PASS"
        assert max(east, north) > max(other_east, other_north)
        table[width, height] = (east, north, other_east, other_north)
    assert len(table) == limit*(limit+1)//2
    return table


def rational(width, height):
    (_, east, other_east), _ = bellman(height, width)
    (_, north, other_north), _ = bellman(width, height)
    assert east == north and east > max(other_east, other_north)
    boundary.cache_clear()
    if width+height <= 9:
        total = Fraction()
        for positions in combinations(range(width+height), height):
            word = path_word(width, height, positions)
            p = path_probability(width, height, word)
            if word in ("E"*width+"N"*height, "N"*height+"E"*width):
                assert p == east
            else:
                assert p <= (other_east if word.startswith("E") else other_north)
            total += p
        assert total == 1
    return east, other_east, other_north


def main(filename):
    table = bounds(filename)
    gap, small = min((max(row[:2])-max(row[2:]), pair) for pair, row in table.items())
    print("rectangles up to exchange", len(table), "minimum gap numerator", gap, "at", small)
    exact = 0
    for (w,h),(e,n,a,b) in table.items():
        if w+h > 14 and h > 2:
            continue
        corner, east_other, north_other = rational(w,h)
        assert max(e,n) <= SCALE*corner
        assert SCALE*east_other <= a and SCALE*north_other <= b
        print(w,h,"corner",corner,"east_other",east_other,"north_other",north_other,"PASS",flush=True)
        exact += 1
    print("Rational rectangle and orientation checks", exact, "PASS")


if __name__ == "__main__":
    main(sys.argv[1])
