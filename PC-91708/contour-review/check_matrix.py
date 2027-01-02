#!/usr/bin/env python3
"""Independently construct and compare the order-12 window transfer graph."""
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from math import lcm
from pathlib import Path

source = Path(__file__).resolve().parents[1] / 'submission' / 'contour.py'
spec = spec_from_file_location('contour', source)
contour = module_from_spec(spec)
spec.loader.exec_module(contour)
SIZE = 12
A = Fraction(707107, 1000000)
D = Fraction(1, 40)
Z = Fraction(15, 4)
R = Fraction(1, 2) + D / 4


def add(a, b):
    return a[0] + b[0], a[1] + b[1]


def rotate(d, turn):
    x, y = d
    return (y, -x) if turn == -1 else (-y, x) if turn == 1 else d


def paths():
    path = [(0, 0), (1, 0)]
    visited = set(path)
    def visit(word, direction):
        if len(word) == SIZE - 1:
            yield word, tuple(path), direction
            return
        for turn in (-1, 0, 1):
            nxt_dir = rotate(direction, turn)
            nxt = add(path[-1], nxt_dir)
            if nxt in visited:
                continue
            visited.add(nxt)
            path.append(nxt)
            yield from visit(word + (turn,), nxt_dir)
            path.pop()
            visited.remove(nxt)
    yield from visit((), (1, 0))


def central_singleton(points):
    a, b = points[6:8]
    dx, dy = b[0] - a[0], b[1] - a[1]
    tail = b[0] - dy, b[1] + dx
    head = a[0] - dy, a[1] + dx
    successors = dict(zip(points, points[1:]))
    predecessors = dict(zip(points[1:], points))
    return ((tail in successors and successors[tail] != head)
            or (head in predecessors and predecessors[head] != tail))


def main():
    states = list(paths())
    index = {word: i for i, (word, _, _) in enumerate(states)}
    rows = []
    for word, path, direction in states:
        row = []
        for last in (-1, 0, 1):
            nxt = add(path[-1], rotate(direction, last))
            if nxt in path:
                continue
            extended = word + (last,)
            before, after = extended[5:7]
            single = before != 1 and after != 1 and central_singleton(path + (nxt,))
            row.append((index[extended[1:]], after, before == after == 1, single))
        rows.append(row)
    reference = contour.graph(SIZE)
    assert rows == reference
    print(f'graph states={len(rows)} edges={sum(map(len, rows))} exact_row_comparison=PASS', flush=True)
    def cost(turn, double, single):
        return (R if single else A) * Z**turn * ((A if double else D) if turn == 1 else 1)
    w = {item[1:]: cost(*item[1:]) for row in rows for item in row}
    denominator = lcm(*(value.denominator for value in w.values()))
    matrix = [[(j, int(denominator * w[t, double, single]))
               for j, t, double, single in row] for row in rows]
    v = [1] * len(rows)
    for step in range(1, 17):
        out = [sum(weight * v[j] for j, weight in row) for row in matrix]
        failures = sum(x >= denominator * y for x, y in zip(out, v) if y > 0)
        zero = sum(y == 0 for y in v)
        assert all(x == 0 for x, y in zip(out, v) if y == 0)
        if step == 16:
            assert failures == 0
            print(f'iteration={step} zero_v={zero} failures={failures} denominator={denominator} PASS', flush=True)
        v = out

if __name__ == '__main__':
    main()
