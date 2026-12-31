"""Classify sampled, locally isolated edge flips using oriented Burgers circuits."""
from collections import Counter
from dataclasses import dataclass
from math import cos, pi, sqrt

import numpy as np

from circuits import blocks_at
from history import directed
from mc import periodic


BOND = sqrt(2/sqrt(3))
ANGLE = cos(pi/6)


@dataclass
class Event:
    frame: int  # transition (frame-1, frame]
    name: str
    ids: tuple
    daughters: tuple = ()
    span: int = 0
    max_gap: float = 0.0
    censored: bool = False


class Defects:
    """Only simple circuits with the expected integer closure enter the event graph."""
    def __init__(self, blocks, counts):
        self.neutral = {}
        self.unit = {}
        for core, circuit in blocks:
            norm2 = circuit[0] if circuit else -1
            if len(core) == 4:
                counts['four'] += 1
                if norm2 == 0:
                    counts['neutral'] += 1
                    for i in core:
                        self.neutral[i] = core
            else:
                counts['two'] += 1
                if norm2 == 1:
                    counts['unit'] += 1
                    self.unit[core] = circuit[1]
            if circuit is None:
                counts['bad_ring'] += 1


def changes(edges, n):
    """Yield counts of changed incident bonds and disjoint local diagonal swaps."""
    adj = np.zeros((n, n), dtype=bool)
    adj[directed(edges[0], n)] = True
    for old, new in zip(edges, edges[1:]):
        gained = new[~adj.ravel()[new]]
        adj[directed(old, n)] = False
        adj[directed(new, n)] = True
        lost = old[~adj.ravel()[old]]
        if len(gained) != len(lost):
            raise ValueError('Unequal numbers of gained and lost edges')
        new_i, new_j = np.divmod(gained, n)
        old_i, old_j = np.divmod(lost, n)
        touched = np.bincount(np.concatenate((new_i, new_j, old_i, old_j)), minlength=n)
        removed = set(lost.tolist())
        simple = []
        for i, j in zip(new_i.tolist(), new_j.tolist()):
            if touched[i] != 1 or touched[j] != 1:
                continue
            opposite = np.flatnonzero(adj[i] & adj[j])
            if len(opposite) != 2:
                continue
            a, b = opposite.tolist()
            if (a*n+b in removed and touched[a] == touched[b] == 1
                    and np.flatnonzero(adj[a] & adj[b]).tolist() == [i, j]):
                simple.append((a, b, i, j))
        yield len(gained), touched, simple


def related(first, second, opposite=False):
    dot = (first*second.conjugate()).real
    return (-dot if opposite else dot) >= ANGLE


def separate(ids, before, after, touched):
    """Check that the moving core and its stationary partner form opposite units."""
    departing = tuple(i for i in ids if i in before.neutral)
    if len(departing) != 2:
        return None
    parent = before.neutral[departing[0]]
    if departing[1] not in parent:
        return None
    fixed = tuple(i for i in parent if i not in departing)
    moved = tuple(i for i in ids if i not in departing)
    if any(touched[i] for i in fixed):
        return None
    if fixed not in after.unit or moved not in after.unit:
        return None
    if not related(after.unit[fixed], after.unit[moved], opposite=True):
        return None
    return fixed, moved


def classify(t, ids, touched, l0, l1, old, new):
    """The four participating sites are sorted. Unchanged partner sites are added."""
    empty0 = tuple(i for i in ids if l0[i] == 0)
    empty1 = tuple(i for i in ids if l1[i] == 0)
    if len(empty0) == 4 and new.neutral.get(ids[0]) == ids:
        return Event(t, 'birth', ids)
    if len(empty1) == 4 and old.neutral.get(ids[0]) == ids:
        return Event(t, 'death', ids)
    if len(empty0) != 2 or len(empty1) != 2 or set(empty0) & set(empty1):
        return None
    # A glide can replace both core identities in one diagonal swap.
    if (empty1 in old.unit and empty0 in new.unit and
            related(old.unit[empty1], new.unit[empty0])):
        return Event(t, 'glide', ids, (empty1, empty0))
    pair = separate(ids, old, new, touched)
    if pair:
        return Event(t, 'split', tuple(sorted(ids+pair[0])), pair)
    pair = separate(ids, new, old, touched)
    if pair:
        return Event(t, 'join', tuple(sorted(ids+pair[0])), pair)
    return None


def center(xy, pair, box):
    i, j = pair
    return xy[i] + .5*periodic(xy[j]-xy[i], box)


def follow(event, pos, frames, links, limit):
    """Track a separated pair forwards, or trace a recombining pair backwards."""
    box = sqrt(pos.shape[1])
    step = 1 if event.name == 'split' else -1
    t = event.frame if step == 1 else event.frame-1
    a, b = event.daughters
    for span in range(limit+1):
        delta = center(pos[t], a, box) - center(pos[t], b, box)
        gap = np.linalg.norm(periodic(delta, box))/BOND
        event.max_gap = max(event.max_gap, gap)
        event.span = span
        next_t = t + step
        if span == limit or next_t < 0 or next_t >= len(pos):
            event.censored = True
            break
        # Both unchanged IDs and a validated single-step glide are allowed.
        moves = links[max(t, next_t)][0 if step == 1 else 1]
        u = moves.get(a, a)
        v = moves.get(b, b)
        new = frames[next_t].unit
        if (u not in new or v not in new or u == v or
                not related(new[u], new[v], opposite=True) or
                not related(frames[t].unit[a], new[u]) or
                not related(frames[t].unit[b], new[v])):
            break
        t, a, b = next_t, u, v


def extract(pos, history, limit=36):
    edges, degrees, labels, components = history
    counts = Counter({key: 0 for key in ('two', 'unit', 'four', 'neutral', 'bad_ring',
                                        'gained', 'simple', 'birth', 'death', 'glide',
                                        'split', 'join', 'split_raw', 'join_raw')})
    frames = []
    for t, state in enumerate(pos):
        blocks = blocks_at(state, edges[t], degrees[t], labels[t], components[t])
        frames.append(Defects(blocks, counts))
    events = []
    links = [({}, {}) for _ in range(len(pos))]
    exchanged = np.zeros_like(degrees, dtype=bool)
    for t, (gained, touched, flips) in enumerate(changes(edges, pos.shape[1]), 1):
        counts['gained'] += gained
        counts['simple'] += len(flips)
        exchanged[t] = touched != 0
        l0, l1 = labels[t-1], labels[t]
        for flip in flips:
            ids = tuple(sorted(flip))
            before = sorted(l0[i] for i in ids)
            after = sorted(l1[i] for i in ids)
            counts['split_raw'] += int(before == [0, 0, 4, 4] and after == [0, 0, 2, 2])
            counts['join_raw'] += int(before == [0, 0, 2, 2] and after == [0, 0, 4, 4])
            event = classify(t, ids, touched, l0, l1, frames[t-1], frames[t])
            if event is None:
                continue
            events.append(event)
            counts[event.name] += 1
            if event.name == 'glide':
                a, b = event.daughters
                links[t][0][a] = b
                links[t][1][b] = a
    for event in events:
        if event.name in ('split', 'join'):
            follow(event, pos, frames, links, limit)
    return counts, events, exchanged
