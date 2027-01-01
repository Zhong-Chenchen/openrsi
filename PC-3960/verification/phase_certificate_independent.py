#!/usr/bin/env python3
"""Independent FH-phase certificate checks on the recorded mode observations.

This does not import forcing.triad or the coordinator's phase scripts.  It
rebuilds the FH six-axis terms from the 18 saved Fourier coefficients, checks
the real-field phase action, directly convolves every retained terminal field,
and recomputes the Laurent triangle bound and floating Gram witnesses.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / "verification" / "observed_modes"
RUNS = ROOT / "dns" / "runs"
OUT = ROOT / "verification" / "phase_certificate_independent.json"
TARGETS = np.eye(3, dtype=int)


def fh_terms(coeff, vectors, kf):
    """Return 12 Laurent columns: +axis h=+/- then -axis h=+/-."""
    index = {tuple(v): i for i, v in enumerate(vectors.tolist())}
    t = coeff.shape[0]
    out = np.zeros((t, 12, 9), dtype=np.complex128)
    axes = np.eye(3, dtype=int)
    for target, k in enumerate(TARGETS):
        for axis, e in enumerate(axes):
            if target == axis:
                continue
            for si, sgn in enumerate((1, -1)):
                p = sgn * kf * e
                q = k - p
                up = coeff[:, index[tuple(p)]]
                vq = coeff[:, index[tuple(q)]]
                # h is a fixed-axis circular label.  The physical helicity
                # projector at p uses h*sgn, which is what preserves reality
                # when +p and -p receive conjugate phases.
                for hi, h in enumerate((1, -1)):
                    a = (up + 1j * h * np.cross(sgn * e, up)) / 2
                    g = -1j * (a[:, target, None] * vq + vq[:, target, None] * a)
                    g[:, target] = 0
                    out[:, si * 6 + 2 * axis + hi, 3 * target:3 * target + 3] = g
    return out


def phase_transform(row, vectors, kf, phases):
    """Rotate fixed-axis circular components and enforce u_-p=u_p^*."""
    index = {tuple(v): i for i, v in enumerate(vectors.tolist())}
    out = row.copy()
    axes = np.eye(3, dtype=int)
    for axis, e in enumerate(axes):
        p = kf * e
        up = row[index[tuple(p)]]
        comp = []
        for h in (1, -1):
            comp.append((up + 1j * h * np.cross(e, up)) / 2)
        newp = np.exp(1j * phases[2 * axis:2 * axis + 2])[0] * comp[0]
        newp += np.exp(1j * phases[2 * axis:2 * axis + 2])[1] * comp[1]
        out[index[tuple(p)]] = newp
        out[index[tuple(-p)]] = newp.conj()
    return out


def direct_group_terminal(state, n, kf, target):
    """Independent integer Fourier convolution for one target and six classes."""
    qaxis = np.rint(np.fft.fftfreq(n) * n).astype(int)
    grid = np.stack(np.meshgrid(qaxis, qaxis, qaxis, indexing="ij"), axis=-1)
    keep = np.all(np.abs(grid) < n / 3, axis=-1) & np.any(grid != 0, axis=-1)
    pvec = grid[keep]
    pval = state[:, keep].T
    index = {tuple(v): i for i, v in enumerate(pvec.tolist())}
    k = np.asarray(target, dtype=int)
    groups = np.zeros((6, 3), dtype=np.complex128)
    k2 = int(np.dot(k, k))

    def cls(v):
        norm2 = int(np.dot(v, v))
        forced = norm2 == kf*kf and np.count_nonzero(v) == 1
        if norm2 <= (kf-1)*(kf-1) and norm2 > 0:
            return 0
        if forced:
            return 1
        return 2

    def project(v):
        return v - k * (np.dot(k, v) / k2)

    lookup = {}
    for i, p in enumerate(pvec):
        lookup[tuple(p)] = pval[i]
    for p in pvec:
        q = k - p
        uq = lookup.get(tuple(q))
        if uq is None:
            continue
        up = lookup[tuple(p)]
        a, b = cls(p), cls(q)
        label = {(0,0):0, (0,1):1, (1,1):2,
                 (0,2):3, (1,2):4, (2,2):5}[(min(a,b), max(a,b))]
        groups[label] += np.einsum("i,i->", up, q) * uq
    return -1j * np.asarray([project(v) for v in groups])


def triangle_bound(terms):
    """Exact finite-sample Laurent coefficient triangle envelope."""
    # terms: sample x (constant + z_1..z_6 + zbar_1..zbar_6) x 9
    freqs = np.vstack([np.zeros(6, dtype=int), np.eye(6, dtype=int), -np.eye(6, dtype=int)])
    coeff = {}
    for i, fi in enumerate(freqs):
        for j, fj in enumerate(freqs):
            key = tuple((fi - fj).tolist())
            val = np.einsum("ti,ti->t", terms[:, i], terms[:, j].conj())
            coeff[key] = coeff.get(key, 0) + val
    return np.sum(np.abs(np.asarray(list(coeff.values()))), axis=0), coeff


def gram_witness(terms, u_energy, tau_eq):
    pos, neg = terms[:, 1:7], terms[:, 7:13]
    cols = np.concatenate([terms[:, :1], pos + neg, 1j * (pos - neg)], axis=1)
    unit = u_energy / (tau_eq * tau_eq)
    gram = np.einsum("tij,tkj->ik", cols.conj(), cols).real / unit
    gram = (gram + gram.T) / 2

    def vec(theta):
        return np.r_[1., np.cos(theta), np.sin(theta)]

    def fun(theta, sign=1):
        v = vec(theta)
        return sign * float(v @ gram @ v)

    rng = np.random.default_rng(396002)
    starts = np.vstack([np.zeros(6), rng.uniform(-np.pi, np.pi, size=(32, 6))])
    low = min((minimize(fun, x, args=(1,), method="BFGS", options={"gtol":1e-10}) for x in starts),
              key=lambda r: r.fun)
    high = min((minimize(fun, x, args=(-1,), method="BFGS", options={"gtol":1e-10}) for x in starts),
               key=lambda r: r.fun)
    return {
        "min_ratio": float(np.sqrt(max(low.fun, 0))),
        "max_ratio": float(np.sqrt(max(-high.fun, 0))),
        "min_squared": float(low.fun),
        "max_squared": float(-high.fun),
        "min_gradient": float(np.max(np.abs(low.jac))),
        "max_gradient": float(np.max(np.abs(high.jac))),
    }


def one_run(name, start, end, expected=None):
    obs = np.load(OBS / name, allow_pickle=False)
    dat = np.load(RUNS / name, allow_pickle=False)
    assert np.array_equal(obs["time"], dat["time"]), name
    vecs = obs["vectors"]
    coeff = obs["coefficients"]
    assert vecs.shape == (18, 3)
    assert np.array_equal(vecs[:3], -vecs[3:6])
    assert np.max(np.abs(np.einsum("vi,tvi->tv", vecs, coeff))) < 2e-15
    conjugate_error = 0.0
    vec_index = {tuple(v): i for i, v in enumerate(vecs.tolist())}
    for p in vecs:
        if tuple(-p) not in vec_index:
            continue
        conjugate_error = max(conjugate_error, float(np.max(np.abs(
            coeff[:, vec_index[tuple(-p)]] - coeff[:, vec_index[tuple(p)]].conj()))))
    assert conjugate_error < 2e-15
    use = (dat["time"] >= start) & (dat["time"] < end)
    c = coeff[use]
    fh = fh_terms(c, vecs, int(json.loads(str(dat["parameters"]))["kf"]))
    stored = dat["groups"][use, :, 4, :].reshape(-1, 9)
    fhflat = fh.sum(axis=1)
    recon = float(np.max(np.abs(fhflat - stored)))
    assert recon < 2e-12, (name, recon)
    measured = dat["duk"][use].reshape(-1, 9)
    velocity = dat["uk"][use].reshape(-1, 9)
    base = measured - stored
    terms = np.concatenate([base[:, None, :], fh], axis=1)
    upper, coefficients = triangle_bound(terms)
    tau_eq = float(json.loads(str(dat["parameters"])) and 0)
    # Fixed equilibrium value is read from the committed analysis table JSON.
    for folder in ("analysis-final-v1", "analysis-continuation-final"):
        p = ROOT / "equilibrium" / folder / "results.json"
        for row in json.loads(p.read_text()):
            if row["file"] == name and list(row["window"]) == [start, end]:
                tau_eq = row["full"]["total_tau_eq_fixed"]
    if not tau_eq:
        raise RuntimeError("missing tau_eq " + name)
    energy = float(np.sum(np.abs(velocity) ** 2))
    actual_ratio = np.sqrt(energy / np.sum(np.abs(measured) ** 2)) / tau_eq
    no_fh_ratio = np.sqrt(energy / np.sum(np.abs(base) ** 2)) / tau_eq
    bound_ratio = np.sqrt(energy / np.sum(upper)) / tau_eq
    witness = gram_witness(terms, energy, tau_eq)
    phase_model_error = 0.0
    phase_invariant_error = 0.0
    phase_rng = np.random.default_rng(396003)
    kf = int(json.loads(str(dat["parameters"]))["kf"])
    for frame in np.linspace(0, c.shape[0] - 1, 3, dtype=int):
        phases = phase_rng.uniform(-np.pi, np.pi, size=6)
        transformed = phase_transform(c[frame], vecs, kf, phases)
        direct = fh_terms(transformed[None, ...], vecs, kf)[0].sum(axis=0)
        z = np.exp(1j * phases)
        modeled = base[frame] + np.einsum("ij,i->j", fh[frame], np.r_[z, z.conj()])
        phase_model_error = max(phase_model_error, float(np.max(np.abs(direct - (modeled - base[frame])))))
        # The transformation changes only the six forced coefficients and
        # keeps their conjugates exact; all source vectors stay transverse.
        for axis, e in enumerate(np.eye(3, dtype=int)):
            p = tuple(kf * e)
            assert np.max(np.abs(transformed[vec_index[tuple(-np.asarray(p))]]
                                 - transformed[vec_index[p]].conj())) < 2e-15
            assert abs(np.dot(transformed[vec_index[p]], p)) < 2e-15
            for pp in (np.asarray(p), -np.asarray(p)):
                old = c[frame, vec_index[tuple(pp)]]
                new = transformed[vec_index[tuple(pp)]]
                phase_invariant_error = max(
                    phase_invariant_error,
                    float(abs(np.vdot(old, old) - np.vdot(new, new))),
                    float(abs(np.vdot(old, 1j * np.cross(pp, old)).real
                              - np.vdot(new, 1j * np.cross(pp, new)).real)))
    assert phase_invariant_error < 3e-14
    assert phase_model_error < 2e-12
    expected_result = expected or {}
    if expected_result:
        assert abs(bound_ratio - expected_result["phase_ratio_lower_bound"]) < 2e-10
        assert abs(no_fh_ratio - expected_result["without_fh_ratio"]) < 2e-10
    return {
        "name": name, "frames": int(c.shape[0]),
        "max_reconstruction_error": recon,
        "max_transversality_error": float(np.max(np.abs(np.einsum("vi,tvi->tv", vecs, c)))),
        "max_conjugacy_error": conjugate_error,
        "max_phase_model_error": phase_model_error,
        "max_phase_energy_helicity_error": phase_invariant_error,
        "actual_ratio": float(actual_ratio), "without_fh_ratio": float(no_fh_ratio),
        "phase_ratio_lower_bound": float(bound_ratio),
        "gram_witness": witness,
        "laurent_frequency_count": len(coefficients),
    }


def main():
    # The outer harmonic JSON is used only as an independently generated
    # numerical reference; all FH reconstruction and bounds below are local.
    evidence = ROOT / "verification" / "coordinator" / "harmonics-20270101T093826Z.json"
    expected = {}
    for row in json.loads(evidence.read_text())["results"]:
        expected[row["name"]] = row
    rows = []
    for folder in ("analysis-final-v1", "analysis-continuation-final"):
        rows.extend(json.loads((ROOT / "equilibrium" / folder / "results.json").read_text()))
    result = []
    for row in rows:
        result.append(one_run(row["file"], *row["window"], expected.get(row["file"])))

    # Direct integer convolution of every terminal full field, independent of
    # saved group arrays.  This checks all six labels at one physical state per
    # trajectory and catches coordinate/sign mistakes in the FH formula.
    direct = []
    for row in rows:
        name = row["file"]
        dat = np.load(RUNS / name, allow_pickle=False)
        params = json.loads(str(dat["parameters"]))
        state = dat["final_state"]
        n = int(params["n"]); kf = int(params["kf"])
        target_err = []
        for t in TARGETS:
            # direct_group_terminal returns all six groups for this target.
            got = direct_group_terminal(state, n, kf, t)
            saved = dat["groups"][-1, int(np.argmax(np.all(TARGETS == t, axis=1))), :, :]
            target_err.append(float(np.max(np.abs(got - saved))))
        direct.append({"name": name, "terminal_direct_group_max_error": max(target_err)})
        assert max(target_err) < 3e-12
    output = {"scope": "independent FH reconstruction, real-field phase transform, Laurent triangle and direct terminal convolution",
              "results": result, "terminal_direct_convolution": direct}
    OUT.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))
    print("INDEPENDENT PHASE CERTIFICATE CHECKS PASS")


if __name__ == "__main__":
    main()
