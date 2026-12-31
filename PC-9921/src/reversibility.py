"""Lag-order restriction in equilibrated white-noise cubic surrogates."""
import hashlib
import json
import math
from pathlib import Path
import h5py
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BRANCHES = {
    "0600": "53763b10633225f06a34e42aaee50008ba9a1a66",
    "1500": "573ecd53a3f9fbd1b0b99cd9d338995ba4d46566",
    "1550": "6c82594659d5096e1570206905e5befd5266c917",
}
DRAWS = 9999
SEED = 9921007


def read_branch(branch):
    path = ROOT / "data" / f"branch_{branch}.nc"
    raw = path.read_bytes()
    header = f"blob {len(raw)}".encode() + bytes([0])
    assert hashlib.sha1(header+raw).hexdigest() == BRANCHES[branch]
    with h5py.File(path) as f:
        times = f["time"][:]
        values = np.asarray(f["Transport"][:], dtype=float)
    assert np.isfinite(values).all()
    assert np.array_equal(times, np.arange(int(branch)-1,int(branch)+501))
    return values[-500:]


def contrast(y):
    past = y[:-5]
    diff2 = y[2:-3]-past
    diff5 = y[5:]-past
    samples = (diff2**2-diff5**2)/2
    # Separately evaluate the expanded expression using scalar arithmetic.
    alt = math.fsum((y[i+2]-y[i+5]) * ((y[i+2]+y[i+5])/2-y[i])
                    for i in range(len(y)-5)) / (len(y)-5)
    assert abs(samples.mean()-alt) < 1e-12
    return samples


def replicates(rng, values, block):
    # Resample contiguous contrast observations. Never manufacture cross-block
    # or cross-branch time differences.
    n = len(values)
    nblocks = (n+block-1)//block
    starts = rng.integers(0,n,size=(DRAWS,nblocks))
    extended = np.r_[0,np.cumsum(np.tile(values,2))]
    lengths = np.full(nblocks,block)
    lengths[-1] = n-(nblocks-1)*block
    return (extended[starts+lengths]-extended[starts]).sum(axis=1)/n


def main():
    data = {b:read_branch(b) for b in BRANCHES}
    rng = np.random.default_rng(SEED)
    results = {}
    for years in (300,200,400,500):
        values = {b:contrast(y[-years:]) for b,y in data.items()}
        point = {b:float(z.mean()) for b,z in values.items()}
        point["mean"] = float(np.mean(list(point.values())))
        intervals = {}
        for block in (10,20,50,100):
            boot = {b:replicates(rng,z,block) for b,z in values.items()}
            boot["mean"] = np.mean(list(boot.values()),axis=0)
            intervals[block] = {b:np.quantile(z,[0.025,0.975]).tolist() for b,z in boot.items()}
        results[years] = dict(estimate_Sv2=point, block_percentile_95=intervals)
        print("tail years",years,"estimates",point)
        for b,ci in intervals.items():
            print("block",b,"equal-branch interval",ci["mean"])
    report = dict(seed=SEED, draws=DRAWS, branches=BRANCHES, tails=results)
    (ROOT/"results/reversibility.json").write_text(json.dumps(report,indent=2)+"\n")
    print("PASS Git blobs, annual indices and independently calculated contrasts")


if __name__ == "__main__":
    main()
