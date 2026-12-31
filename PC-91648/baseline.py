"""Direct exponential corner-growth chain enumeration for the reference cases."""
from collections import defaultdict
from fractions import Fraction
import json


def enumerate_orders(n):
    all_cells = {(x, y) for x in range(n + 1) for y in range(n + 1)}
    times = {}
    weights = defaultdict(Fraction)
    count = 0

    def visit(mass):
        nonlocal count
        if len(times) == len(all_cells):
            x, y = n, n
            steps = []
            while x + y:
                if times.get((x - 1, y), -1) > times.get((x, y - 1), -1):
                    steps.append("E")
                    x -= 1
                else:
                    steps.append("N")
                    y -= 1
            weights["".join(reversed(steps))] += mass
            count += 1
            return
        available = [(x, y) for x, y in all_cells - times.keys()
                     if (x == 0 or (x - 1, y) in times)
                     and (y == 0 or (x, y - 1) in times)]
        for cell in available:
            times[cell] = len(times)
            visit(mass / len(available))
            del times[cell]

    visit(Fraction(1))
    assert sum(weights.values()) == 1
    return count, dict(sorted(weights.items()))


if __name__ == "__main__":
    for n in (1, 2, 3):
        count, weights = enumerate_orders(n)
        assert count == [0, 2, 42, 24024][n]
        print(json.dumps({"n": n, "orders": count,
                          "probabilities": {p: str(q) for p, q in weights.items()}}))
    print("MN Theorem 2 saddle, h/2 - h^3/192 with h=4 sqrt(2)")
    from math import sqrt
    h = 4 * sqrt(2)
    assert abs(h/2 - h**3/192 - 4*sqrt(2)/3) < 1e-14
    print(h, h/2 - h**3/192)
