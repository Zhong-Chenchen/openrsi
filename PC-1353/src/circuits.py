"""Triangular-lattice Burgers circuits on the regular one-ring of a defect cluster."""
from collections import Counter
from math import atan2, sqrt

import numpy as np

from history import directed

# Coordinates in the (1, exp(i*pi/3)) basis, indexed counterclockwise.
STEP = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))
HEX = complex(.5, sqrt(.75))
UNIT = tuple(a+b*HEX for a, b in STEP)


def minimal(dx, box):
    return dx - box*round(dx/box)


def circuit(xy, box, core, neighbors):
    """Compute closure in ideal steps transported along an oriented outer cycle.

    All neighbours outside the core must have degree six. Return None if the
    union of incident triangles does not have a simple, contractible boundary.
    """
    core = set(core)
    outgoing = {}
    fan = Counter()
    for site in core:
        x, y = map(float, xy[site])
        ring = []
        for j in neighbors[site]:
            dx = minimal(float(xy[j, 0]) - x, box)
            dy = minimal(float(xy[j, 1]) - y, box)
            ring.append((atan2(dy, dx), j))
            if j not in core:
                fan[j] += 1
        ring.sort()
        for k, (_, dest) in enumerate(ring):
            src = ring[k-1][1]
            if src in core or dest in core:
                continue
            if src in outgoing:
                return None
            outgoing[src] = dest
    if not outgoing or fan.keys() != outgoing.keys():
        return None
    start = min(outgoing)
    current = start
    closure_x = closure_y = turn = 0
    align = crossing = 0j
    for _ in range(len(outgoing)):
        dest = outgoing.pop(current, None)
        if dest is None:
            return None
        dx = minimal(float(xy[dest, 0]) - float(xy[current, 0]), box)
        dy = minimal(float(xy[dest, 1]) - float(xy[current, 1]), box)
        bond = complex(dx, dy)
        crossing += bond
        k = turn % 6
        a, b = STEP[k]
        closure_x += a
        closure_y += b
        align += (bond / abs(bond))*UNIT[k].conjugate()
        # The occupied sector at dest contains fan[dest]+1 triangles.
        turn += 2 - fan[dest]
        current = dest
    if current != start or abs(crossing) > 1e-7 or turn != 6 or abs(align) < 1e-10:
        return None
    integer_norm2 = closure_x**2 + closure_y**2 + closure_x*closure_y
    return integer_norm2, (closure_x+closure_y*HEX)*align/abs(align), abs(align)/len(fan)


def blocks_at(xy, edges, degree, labels, components):
    """Return 5–7 and 2+2 clusters, with each ring checked for regular neighbours."""
    selected = np.flatnonzero((labels == 2) | (labels == 4))
    if not len(selected):
        return []
    n = len(xy)
    box = sqrt(n)
    u, v = directed(edges, n)
    take = (labels[u] == 2) | (labels[u] == 4)
    neighbors = {i: [] for i in selected.tolist()}
    for i, j in zip(u[take].tolist(), v[take].tolist()):
        neighbors[i].append(j)
    grouped = {}
    for i in neighbors:
        grouped.setdefault(int(components[i]), []).append(i)
    rows = []
    for core in grouped.values():
        if not all(degree[j] == 6 or j in core for i in core for j in neighbors[i]):
            raise ValueError('Incomplete defect cluster')
        result = circuit(xy, box, core, neighbors)
        rows.append((tuple(core), result))
    return rows
