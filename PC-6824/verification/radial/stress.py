"""Exact breakdown frontier for joint loss of calibrators and validation systems."""
from collections import defaultdict
from itertools import accumulate
import json

from controls_lock import HERE, SEEDS, N, geometry, locked, natural
from evaluate import inputs, write


def integer_arrays(*columns):
    ratios = [[float(x).as_integer_ratio() for x in array] for array in columns]
    scale = max(den for column in ratios for _,den in column)
    values = [[num*(scale//den) for num,den in column] for column in ratios]
    return scale, values


def threshold(gains):
    # An adversary deletes the largest positive group totals first.
    order = sorted(gains, key=lambda group:(-gains[group],group))
    total = sum(gains.values())
    if total <= 0:
        return 0, [], total, None, total
    remaining = total
    for count, group in enumerate(order[:-1], start=1):
        previous = remaining
        remaining -= gains[group]
        if remaining <= 0:
            return count, order[:count], total, previous, remaining
    # A sentinel equal to group count denotes impossibility on nonempty subsets.
    return len(order), [], total, remaining, None


def study(seed, size, ids, systems, labels, keep):
    scale, (a,b,y) = integer_arrays(natural(seed,8036)[:N],natural(seed,size)[:N],labels[:N])
    order = sorted(range(256), key=lambda i:(b[i]-a[i],i))
    raw = [b[i]-y[i] for i in keep]
    names = [systems[i] for i in keep]
    base = {'small':[abs(a[i]-y[i]) for i in keep], 'large':list(map(abs,raw))}
    totals = {}
    for label, losses in base.items():
        sums = defaultdict(int)
        for group, loss in zip(names,losses):
            sums[group] += loss
        totals[label] = sums
    records, examples = [], []
    for side, permutation in [('low',order),('high',order[::-1])]:
        sums = list(accumulate(b[i]-a[i] for i in permutation))
        for k in range(256):
            retained = 256-k
            amount = sums[retained-1]
            errors = defaultdict(int)
            for group, value in zip(names, raw):
                errors[group] += abs(retained*value-amount)
            unit = retained*scale
            for label, losses in totals.items():
                gains = {g:retained*v-errors[g] for g,v in losses.items()}
                h, deleted, total, previous, remaining = threshold(gains)
                row = dict(seed=seed,n_train=size,comparator=label,k=k,side=side,
                           shift=amount/unit,minimum_deletions=h,
                           gain_before_deletion=total/(unit*len(raw)),unit=unit,
                           total=total,previous='' if previous is None else previous,
                           remaining='' if remaining is None else remaining)
                records.append(row)
                if k in (0,16):
                    examples.append(dict(**row,deleted_calibration_ids=[int(ids[i]) for i in permutation[retained:]],
                                        deleted_validation_systems=deleted))
    summary = []
    for label in base:
        frontier = [min(row['minimum_deletions'] for row in records
                        if row['comparator']==label and row['k']==k) for k in range(256)]
        assert frontier == sorted(frontier, reverse=True)
        first = next((k for k,h in enumerate(frontier) if h==0),256)
        result = dict(seed=seed,n_train=size,comparator=label,h0=frontier[0],
                      h16=frontier[16],h32=frontier[32],k0=first)
        summary.append(result)
        print(result,flush=True)
    return records,examples,summary


if __name__ == '__main__':
    locked('duration')
    ids, _ = geometry()
    _, masks, systems, y = inputs([])
    keep = [int(i) for i in masks['disjoint'].nonzero()[0]]
    outputs, witnesses, summary = [], [], []
    for seed in SEEDS:
        for size in (24110,80366):
            rows, examples, counts = study(seed,size,ids,systems,y,keep)
            outputs.extend(rows)
            witnesses.extend(examples)
            summary.extend(counts)
    write(HERE/'stress.csv', outputs)
    write(HERE/'stress-summary.csv', summary)
    (HERE/'stress-witnesses.json').write_text(json.dumps(witnesses,indent=2)+'\n')
    print('PASS',len(outputs),'endpoint checks',len(witnesses),'witnesses')
