"""Count shape/mark layer sizes by a bitwise generating-function DP.

Unlike layered.cpp, this never allocates per-shape or per-mark storage.
"""
from collections import defaultdict
from math import comb
import sys


def profile(m):
    # (ones, sum_of_positions, previous_bit) -> (number, 10-transitions).
    state = {(0,0,0):(1,0)}
    for j in range(2*m):
        nxt = defaultdict(lambda:[0,0])
        for (k,s,previous),(count,marks) in state.items():
            for bit in (0,1):
                if k+bit > m:
                    continue
                dst=nxt[(k+bit,s+j*bit,bit)]
                dst[0] += count
                dst[1] += marks + count*(previous==1 and bit==0)
        state = nxt
    layers=defaultdict(lambda:[0,0])
    for (k,s,_),(count,marks) in state.items():
        if k==m:
            dst=layers[s-m*(m-1)//2]
            dst[0] += count
            dst[1] += marks
    assert sum(v[0] for v in layers.values()) == comb(2*m,m)
    assert sum(v[1] for v in layers.values()) == m*comb(2*m-1,m-1)
    largest_shapes=max(v[0] for v in layers.values())
    largest_tags=max(v[1] for v in layers.values())
    # Values allocates two independent peak-sized arrays, not adjacent sizes.
    value_bytes=2*(4*largest_tags+8*largest_shapes)
    return largest_shapes,largest_tags,value_bytes


if __name__ == "__main__":
    for n in map(int,sys.argv[1:]):
        shapes,tags,storage=profile(n+1)
        print(f"n={n} peak_shapes={shapes} peak_tags={tags} allocated_value_bytes={storage} allocated_value_GiB={storage/2**30:.6f}")
