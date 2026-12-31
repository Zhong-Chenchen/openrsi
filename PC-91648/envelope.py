"""Exploratory Bellman relaxation with an adaptive choice of both directions."""
from functools import lru_cache
from growth import add, children
import sys


def relaxed(n):
    @lru_cache(None)
    def rec(shape, row):
        if row == n and shape[row] == n:
            return 1., 1., 1., 0., 0.
        choices = children(shape)
        totals = [0.] * 5
        for y in choices:
            nxt = add(shape, y)
            if y != row:
                vector = rec(nxt, row)
            else:
                available = children(nxt)
                east = rec(nxt, y) if y in available else [0.] * 5
                north = rec(nxt, y+1) if y+1 in available and y+1 not in choices else [0.] * 5
                x = shape[y]
                # Adaptive, E-then-N, N-then-E, alternative first E, alternative first N.
                e_order = east[1] if x < n else north[1]
                n_order = north[2] if y < n else east[2]
                if x == 0 and y == 0:
                    ae, an = east[3], north[4]
                else:
                    ae = max(east[3], north[0]) if x < n else 0.
                    an = max(north[4], east[0]) if y < n else 0.
                vector = max(east[0],north[0]),e_order,n_order,ae,an
            for k, val in enumerate(vector):
                totals[k] += val
        return tuple(val / len(choices) for val in totals)

    a, b, c, d, e = rec((0,) * (n+1), 0)
    print(n, rec.cache_info().currsize, a, b, c, d, e, d/b, flush=True)
    rec.cache_clear()


for arg in sys.argv[1:]:
    relaxed(int(arg))
