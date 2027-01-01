"""Independent phase envelope via the Fourier coefficients of the squared norm."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import numpy as np


def amplitudes(vectors, velocities, kf):
    index = {tuple(p): i for i,p in enumerate(vectors)}
    assert len(index) == 18
    data = np.zeros((len(velocities), 2, 6, 3, 3), dtype=complex)
    for target, k in enumerate(np.eye(3,dtype=int)):
        for axis, direction in enumerate(np.eye(3,dtype=int)):
            if target == axis:
                continue
            for sign_index, sign in enumerate((1,-1)):
                p = sign*kf*direction
                up = velocities[:, index[tuple(p)]]
                vq = velocities[:, index[tuple(k-p)]]
                assert np.max(abs(up @ p)) < 1e-12
                assert np.max(abs(vq @ (k-p))) < 1e-12
                for h, helicity in enumerate((1,-1)):
                    a = (up + 1j*helicity*np.cross(sign*direction, up))/2
                    g = -1j*(a[:,target,None]*vq + vq[:,target,None]*a)
                    g[:,target] = 0
                    data[:,sign_index,2*axis+h,target,:] = g
    return data.reshape(len(velocities),12,9)


def upper_bound(terms):
    # Collect equal frequencies in ||b + Sum_j a_j z_j + c_j/z_j||^2
    # before taking absolute values. The constant term is real and positive.
    identity = np.eye(6,dtype=int)
    frequency = np.vstack((np.zeros(6,dtype=int),identity,-identity))
    coefficients = {}
    for i, fi in enumerate(frequency):
        for j, fj in enumerate(frequency):
            key = tuple(fi-fj)
            value = np.einsum("ij,ij->i",terms[:,i],terms[:,j].conj())
            coefficients[key] = coefficients.get(key,0)+value
    at_zero = np.sum(list(coefficients.values()),axis=0)
    baseline = np.sum(abs(terms.sum(axis=1))**2,axis=1)
    assert np.max(abs(at_zero-baseline)) < 1e-12
    bound = np.sum(np.abs(list(coefficients.values())),axis=0)
    assert np.all(bound >= baseline-1e-12)
    rng = np.random.default_rng(396001)
    phases = np.exp(1j*rng.uniform(0,2*np.pi,(256,6)))
    rotations = np.column_stack((np.ones(len(phases)),phases,phases.conj()))
    realized = np.einsum("ri,tij->trj",rotations,terms,optimize=True)
    witnesses = np.maximum(np.max(np.sum(abs(realized)**2,axis=2),axis=1),baseline)
    assert np.all(witnesses <= bound+1e-12)
    return bound,witnesses


def measure(source, row):
    name = row["file"]
    start,end = row["window"]
    with np.load(source/"observed"/name,allow_pickle=False) as modes, np.load(source/"dns/runs"/name,allow_pickle=False) as data:
        assert np.array_equal(modes["time"],data["time"])
        take = (data["time"]>=start)&(data["time"]<end)
        observing = modes["coefficients"][take]
        measured = data["duk"][take].reshape(-1,9)
        velocity = data["uk"][take].reshape(-1,9)
        actual = data["groups"][take,:,4].reshape(-1,9)
        parts = amplitudes(modes["vectors"],observing,row["parameters"]["kf"])
    residual = np.max(abs(parts.sum(axis=1)-actual))
    assert residual < 1e-12
    base = measured-actual
    terms = np.concatenate((base[:,None,:],parts),axis=1)
    upper,witness = upper_bound(terms)
    energy = np.sum(abs(velocity)**2)
    equilibrium = row["full"]["total_tau_eq_fixed"]
    ratio = np.sqrt(energy/np.sum(abs(measured)**2))/equilibrium
    assert abs(ratio-row["full"]["total_tau_ratio_fixed"]) < 1e-11
    return dict(name=name, samples=len(parts),max_reconstruction_error=float(residual),
                actual_ratio=ratio, without_fh_ratio=np.sqrt(energy/np.sum(abs(base)**2))/equilibrium,
                phase_ratio_lower_bound=np.sqrt(energy/upper.sum())/equilibrium,
                phase_ratio_witness=np.sqrt(energy/witness.sum())/equilibrium)


if __name__ == "__main__":
    archive = Path(__file__).resolve().parent/"round9/replay-3960-20270101T091327Z"
    source = archive/"PC-3960"
    files = []
    for folder in ("analysis-final-v1","analysis-continuation-final"):
        files.extend(json.loads((source/"equilibrium"/folder/"results.json").read_text()))
    results = []
    for row in files:
        if "pilot" in sys.argv and not (source/"observed"/row["file"]).exists():
            continue
        entry = measure(source,row)
        results.append(entry)
        print(entry["name"],*[round(entry[k],4) for k in
             ("actual_ratio","without_fh_ratio","phase_ratio_lower_bound","phase_ratio_witness")])
    if "pilot" not in sys.argv:
        assert len(results) == 13
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output = {"utc":stamp,"algorithm":"six-phase Laurent coefficient triangle bound",
              "witness_seed":396001,"witness_vectors_per_frame":256,"results":results}
    (archive/f"harmonics-{stamp}.json").write_text(json.dumps(output,indent=2)+"\n")
