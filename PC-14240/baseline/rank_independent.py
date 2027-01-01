#!/usr/bin/env python3
"""Independent finite-sample upper bounds for weighted Kendall tau-a.

Rebuilds data from a pinned article PDF using the local parser. Enumerates one
binary weight per event and independently optimizes unobserved ranks. A separate
dynamic program checks completions allowing ties and arbitrary missing orders.
No submission text or reference results are required.
"""

import argparse
from fractions import Fraction
from itertools import combinations
import json
import math
from pathlib import Path
import random
import sys

import numpy as np
import analyze

HERE = Path(__file__).resolve().parent


def sgn(x):
    return int(x > 0) - int(x < 0)


def groups_of_observed(values):
    ordered_values = sorted(set(values.values()))
    return [[i for i in sorted(values) if values[i] == v] for v in ordered_values]


def weight_corner_search(classes, values, gamma, ratio=True):
    """Return global maximum and witness; weights scale uniformly in [1,G]."""
    ids = sorted(classes)
    known = sorted(values)
    missing = sorted(set(ids) - set(known), key=lambda i: (classes[i], i))
    groups = groups_of_observed(values)
    if isinstance(gamma, Fraction):
        low, high = gamma.denominator, gamma.numerator
        dtype = np.int64
    else:
        low, high = 1.0, float(gamma)
        dtype = np.float64
    if low == high:
        masks = np.array([0], dtype=np.uint32)
    else:
        masks = np.arange(1 << len(ids), dtype=np.uint32)
    weights = {event: (low + (high-low)*((masks >> bit) & 1)).astype(dtype)
               for bit, event in enumerate(ids)}
    numerator = np.zeros(len(masks), dtype=dtype)
    for i, j in combinations(known, 2):
        coefficient = sgn(classes[i] - classes[j]) * sgn(values[i] - values[j])
        if coefficient:
            numerator += coefficient * weights[i] * weights[j]
    for event in missing:
        # Place this missing value below all observed values, then move it
        # across complete observed tie blocks. Each move changes the score
        # by twice the class-signed total weight of that block.
        before = np.zeros(len(masks), dtype=dtype)
        for other in known:
            before -= sgn(classes[event] - classes[other]) * weights[other]
        best = before.copy()
        for group in groups:
            for other in group:
                before += 2 * sgn(classes[event] - classes[other]) * weights[other]
            np.maximum(best, before, out=best)
        numerator += weights[event] * best
    # Missing items can simultaneously take their own optimal gap in class
    # order (proved via increasing differences); all differing-class missing
    # pairs can therefore be made concordant.
    for i, j in combinations(missing, 2):
        if classes[i] != classes[j]:
            numerator += weights[i] * weights[j]
    total = np.zeros(len(masks), dtype=dtype)
    squares = np.zeros(len(masks), dtype=dtype)
    for event in ids:
        total += weights[event]
        squares += weights[event] * weights[event]
    denominator = (total * total - squares) / 2 if dtype == np.float64 else (total*total - squares)//2
    if ratio:
        winner = int(np.argmax(numerator / denominator))
        if dtype == np.int64:
            assert np.all(numerator * denominator[winner] <= numerator[winner] * denominator)
    else:
        winner = int(np.argmax(numerator))
    chosen = {event: int(weights[event][winner]) if dtype == np.int64 else float(weights[event][winner])
              for event in ids}
    num = int(numerator[winner]) if dtype == np.int64 else float(numerator[winner])
    den = int(denominator[winner]) if dtype == np.int64 else float(denominator[winner])
    return num, den, chosen


def completed_witness(classes, values, weights):
    groups = groups_of_observed(values)
    missing = sorted(set(classes) - set(values), key=lambda i: (classes[i], i))
    choices = []
    for i in missing:
        score = -sum(sgn(classes[i]-classes[j])*weights[j] for j in values)
        scores = [score]
        for group in groups:
            score += 2*sum(sgn(classes[i]-classes[j])*weights[j] for j in group)
            scores.append(score)
        # All missing items independently take their leftmost maximizing gap.
        choices.append(scores.index(max(scores)))
    if choices != sorted(choices):
        raise ValueError("Missing-gap optima not monotone in class")
    stride = len(missing) + 1
    ranks = {i: (g+1)*stride for g, group in enumerate(groups) for i in group}
    gap_order = {}
    for event, gap in zip(missing, choices):
        gap_order[gap] = gap_order.get(gap, 0) + 1
        ranks[event] = gap*stride + gap_order[gap]
    return ranks, [{"event": i, "after_observed": sum(len(g) for g in groups[:gap])}
                   for i, gap in zip(missing, choices)]


def exact_score(classes, ranks, weights):
    num = den = 0
    for i, j in combinations(sorted(classes), 2):
        mass = weights[i]*weights[j]
        num += mass*sgn(classes[i]-classes[j])*sgn(ranks[i]-ranks[j])
        den += mass
    return num, den


def weak_order_max(classes, values, weights):
    """Exact DP enumerating *all* missing weak orders, including all ties."""
    groups = groups_of_observed(values)
    miss = sorted(set(classes)-set(values))
    n, m = len(groups), len(miss)
    all_ids = sorted(classes)
    # Contribution of previously positioned i to a newly appended j.
    edge = {(i,j): weights[i]*weights[j]*sgn(classes[j]-classes[i])
            for i in all_ids for j in all_ids}
    obs_contrib = [{j:sum(edge[i,j] for group in groups[:g] for i in group) for j in all_ids}
                   for g in range(n+1)]
    missing_contrib = [{j:sum(edge[miss[k],j] for k in range(m) if mask & (1 << k)) for j in all_ids}
                       for mask in range(1 << m)]
    dp = [[None]*(1 << m) for _ in range(n+1)]
    dp[0][0] = 0
    for g in range(n+1):
        for mask in range(1 << m):
            if dp[g][mask] is None:
                continue
            remaining = ((1 << m)-1) ^ mask
            sub = remaining
            while True:
                incoming = [miss[k] for k in range(m) if sub & (1 << k)]
                inc_miss = sum(obs_contrib[g][j]+missing_contrib[mask][j] for j in incoming)
                if incoming:
                    newmask = mask | sub
                    candidate = dp[g][mask]+inc_miss
                    if dp[g][newmask] is None or candidate > dp[g][newmask]:
                        dp[g][newmask] = candidate
                if g < n:
                    inc_obs = sum(obs_contrib[g][j]+missing_contrib[mask][j] for j in groups[g])
                    candidate = dp[g][mask]+inc_miss+inc_obs
                    newmask = mask | sub
                    if dp[g+1][newmask] is None or candidate > dp[g+1][newmask]:
                        dp[g+1][newmask] = candidate
                if sub == 0:
                    break
                sub = (sub-1) & remaining
    return dp[n][(1 << m)-1]


def max_missing_given_weights(classes, values, weights):
    ranks, _ = completed_witness(classes, values, weights)
    return exact_score(classes, ranks, weights)[0]


def joint_low_band_witness(classes, first, second, gamma):
    """Enumerate one common event-weight vector for both band objectives."""
    ids = sorted(classes)
    masks = np.arange(1 << len(ids), dtype=np.uint32)
    weights = {i: (1+(gamma-1)*((masks >> bit) & 1)).astype(np.int64) for bit,i in enumerate(ids)}
    total = sum(weights.values())
    den = (total*total-sum(w*w for w in weights.values()))//2
    def scores(values):
        known = sorted(values)
        missing = sorted(set(ids)-set(known))
        out = np.zeros(len(masks),dtype=np.int64)
        for i,j in combinations(known,2):
            out += sgn(classes[i]-classes[j])*sgn(values[i]-values[j])*weights[i]*weights[j]
        for i in missing:
            current = np.zeros(len(masks),dtype=np.int64)
            for j in known:
                current -= sgn(classes[i]-classes[j])*weights[j]
            best = current.copy()
            for group in groups_of_observed(values):
                for j in group:
                    current += 2*sgn(classes[i]-classes[j])*weights[j]
                np.maximum(best,current,out=best)
            out += weights[i]*best
        for i,j in combinations(missing,2):
            if classes[i] != classes[j]:
                out += weights[i]*weights[j]
        return out
    first_score, second_score = scores(first), scores(second)
    feasible = (first_score > 0) & (second_score > 0)
    if not np.any(feasible):
        return {"endpoint_vector_with_both_positive":False,
                "corners_examined":len(masks)}
    indices = np.flatnonzero(feasible)
    # A witness only, not a claimed joint optimum.
    k = int(indices[np.argmax(np.minimum(first_score[indices], second_score[indices])/den[indices])])
    weight = {i:int(weights[i][k]) for i in ids}
    r1, m1 = completed_witness(classes,first,weight)
    r2, m2 = completed_witness(classes,second,weight)
    n1,d1 = exact_score(classes,r1,weight)
    n2,d2 = exact_score(classes,r2,weight)
    assert d1 == d2 == den[k] and n1 == first_score[k] and n2 == second_score[k]
    assert weak_order_max(classes,first,weight) == n1 and weak_order_max(classes,second,weight) == n2
    return {"endpoint_vector_with_both_positive":True,
            "corners_examined":len(masks), "upweighted":sorted(i for i in ids if weight[i] > 1),
            "8-11_tau":str(Fraction(n1,d1)), "11-14_tau":str(Fraction(n2,d2)),
            "8-11_missing_insertions":m1,"11-14_missing_insertions":m2}


def polynomial(classes, ranks, low_high):
    # Each weight is 1 + flag*t; return coefficients for A*t^2+B*t+C.
    a = b = c = 0
    for i, j in combinations(sorted(classes), 2):
        z = sgn(classes[i]-classes[j])*sgn(ranks[i]-ranks[j])
        c += z
        b += z*(low_high[i]+low_high[j])
        a += z*low_high[i]*low_high[j]
    return a, b, c


def positive_surd(u, v, discriminant):
    """Vectorized exact sign test for integer u + v*sqrt(discriminant) > 0."""
    u = np.asarray(u, dtype=np.int64)
    v = np.asarray(v, dtype=np.int64)
    uu, vv = u*u, v*v*discriminant
    return ((v == 0) & (u > 0)) | ((v > 0) & ((u >= 0) | (vv > uu))) | ((v < 0) & (u > 0) & (uu > vv))


def certify_algebraic_root(classes, values, polynomial_coefficients):
    """Certify every corner and every missing rank at the proposed root.

    Represents pair numerators exactly as c+b*t+a*t^2, with t=Gamma-1.
    Gap optimizations compare rational linear functions at the quadratic
    surd using integer arithmetic only. No floating-point tolerance is used.
    """
    A,B,C = polynomial_coefficients
    D = B*B - 4*A*C
    if A <= 0 or math.isqrt(D)**2 == D:
        raise ValueError("Root certificate expects a positive leading coefficient and irrational root")
    ids = sorted(classes)
    known = sorted(values)
    missing = sorted(set(classes)-set(values), key=lambda i: (classes[i], i))
    groups = groups_of_observed(values)
    masks = np.arange(1 << len(ids), dtype=np.uint32)
    flags = {i: ((masks >> bit) & 1).astype(np.int64) for bit,i in enumerate(ids)}
    a = np.zeros(len(masks), dtype=np.int64)
    b = np.zeros(len(masks), dtype=np.int64)
    c = np.zeros(len(masks), dtype=np.int64)
    for i,j in combinations(known,2):
        z = sgn(classes[i]-classes[j])*sgn(values[i]-values[j])
        if z:
            c += z
            b += z*(flags[i]+flags[j])
            a += z*flags[i]*flags[j]
    for event in missing:
        current_c = -sum(sgn(classes[event]-classes[j]) for j in known)
        current_b = np.zeros(len(masks), dtype=np.int64)
        for j in known:
            current_b -= sgn(classes[event]-classes[j])*flags[j]
        best_c = np.full(len(masks), current_c, dtype=np.int64)
        best_b = current_b.copy()
        for group in groups:
            current_c += 2*sum(sgn(classes[event]-classes[j]) for j in group)
            for j in group:
                current_b += 2*sgn(classes[event]-classes[j])*flags[j]
            dc, db = current_c-best_c, current_b-best_b
            better = positive_surd(2*A*dc-B*db, db, D)
            best_c[better] = current_c
            best_b[better] = current_b[better]
        c += best_c
        b += best_b + flags[event]*best_c
        a += flags[event]*best_b
    for i,j in combinations(missing,2):
        if classes[i] != classes[j]:
            c += 1
            b += flags[i]+flags[j]
            a += flags[i]*flags[j]
    # Reduce each quadratic modulo A*t^2+B*t+C. Multiplying by 2*A^2
    # preserves sign and gives U+V*sqrt(D), with integer U and V.
    V = A*b-a*B
    U = 2*A*(A*c-a*C)-B*V
    if np.any(positive_surd(U,V,D)):
        raise ValueError("A corner exceeds zero at the proposed root")
    zero = (U == 0) & (V == 0)
    if not np.any(zero):
        raise ValueError("No exact zero witness at the proposed root")
    return {"all_corners_exactly_nonpositive": True, "corners_examined": len(masks),
            "zero_numerator_corners": int(zero.sum()), "discriminant": D,
            "method": "integer arithmetic in the quadratic field, exact gap comparisons"}


def threshold_bracket(classes, values):
    """Numerically discover, then rigorously bracket, first sign change."""
    lo, hi = 2.0, 3.0
    for _ in range(18):
        mid = (lo+hi)/2
        numerator, _, _ = weight_corner_search(classes, values, mid, ratio=False)
        if numerator >= 0:
            hi = mid
        else:
            lo = mid
    _, _, witness = weight_corner_search(classes, values, hi, ratio=False)
    ranks, _ = completed_witness(classes, values, witness)
    flags = {i: int(witness[i] > 1.0) for i in classes}
    a, b, c = polynomial(classes, ranks, flags)
    disc = b*b - 4*a*c
    if a == 0 or disc <= 0:
        raise ValueError("Unexpected root polynomial")
    t = (-b + math.sqrt(disc))/(2*a)
    gamma = 1 + t
    if not lo-1e-5 <= gamma <= hi+1e-5:
        raise ValueError("Witness root is outside numerical discovery interval")
    # Rational bounds on the true first zero. Integer arrays and all rank
    # possibilities are used for the sign at each endpoint.
    scale = 1_000_000
    lower = Fraction(math.floor(gamma*scale), scale)
    upper = lower + Fraction(1,scale)
    nlo, _, _ = weight_corner_search(classes, values, lower, ratio=False)
    nhi, _, _ = weight_corner_search(classes, values, upper, ratio=False)
    if not nlo < 0 <= nhi:
        raise ValueError(f"Failed exact sign bracket {lower} .. {upper}: {nlo}, {nhi}")
    certificate = certify_algebraic_root(classes, values, (a,b,c))
    return {"bracket": [str(lower), str(upper)], "lower_max_numerator": nlo,
            "upper_max_numerator": nhi, "witness_root_approx": gamma,
            "witness_polynomial_in_gamma_minus_one": [a,b,c],
            "witness_upweighted": sorted(i for i in flags if flags[i]),
            "exact_algebraic_certificate": certificate}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", type=Path, default=HERE/".local/downloaded-2610.39866v1.pdf")
    ap.add_argument("--output", type=Path, default=HERE/"rank_independent_results.json")
    ap.add_argument("--skip-threshold", action="store_true")
    args = ap.parse_args()
    pdf = args.pdf.read_bytes()
    import hashlib
    if hashlib.sha256(pdf).hexdigest() != analyze.PDF_SHA256:
        raise ValueError("Wrong PDF checksum")
    events, records = analyze.read_table(pdf)
    classes = {i: int(round(e["goes_m_subclass"]*10)) for i,e in events.items()}
    available = {band: {r["event_id"]:r for r in records if r["component"] == "P1" and r["band_kev"] == band}
                 for band in analyze.BANDS}
    positive = {r["event_id"] for r in records if r["component"] == "P1"}
    common = set.intersection(*(set(v) for v in available.values()))
    assert len(classes) == 18 and len(positive) == 17 and len(common) == 13
    output = {"source_sha256": analyze.PDF_SHA256, "n_total": len(classes), "n_any_p1": len(positive),
              "n_common_all_four": len(common), "common_ids": sorted(common), "results": {}, "thresholds": {}}
    dp_checks = 0
    rng = random.Random(14240)
    for field in ("modulation_depth_percent", "period_min"):
        for band, rows in available.items():
            for sample, ids in (("reported", set(rows)), ("same_flares", common),
                                ("any_P1", positive), ("all_listed", set(classes))):
                x = {i:classes[i] for i in sorted(ids)}
                y = {i: rows[i][field] for i in sorted(ids & set(rows))}
                key = "/".join((field,band,sample))
                result = {"n":len(x), "missing":sorted(set(x)-set(y)), "upper":{}}
                for gamma in (Fraction(1), Fraction(3,2), Fraction(2), Fraction(3)):
                    num, den, weight = weight_corner_search(x,y,gamma)
                    ranks, placements = completed_witness(x,y,weight)
                    assert exact_score(x,ranks,weight) == (num,den)
                    # Independent DP includes arbitrary missing order and ties;
                    # check global corner witness and two other corners.
                    for z in (weight, {i: gamma.denominator for i in x},
                              {i: rng.choice((gamma.denominator,gamma.numerator)) for i in x}):
                        assert weak_order_max(x,y,z) == max_missing_given_weights(x,y,z)
                        dp_checks += 1
                    result["upper"][str(gamma)] = {"exact":str(Fraction(num,den)),
                        "decimal":float(Fraction(num,den)), "upweighted":sorted(i for i in x if weight[i] > gamma.denominator),
                        "missing_insertions":placements}
                output["results"][key] = result
                print(key, result["n"], result["missing"],
                      *[result["upper"][str(g)]["exact"] for g in (Fraction(1),Fraction(3,2),Fraction(2),Fraction(3))],
                      flush=True)
                if not args.skip_threshold and field == "modulation_depth_percent" and band in ("8-11", "11-14") and sample in ("any_P1", "all_listed"):
                    output["thresholds"][f"{band}/{len(x)}"] = threshold_bracket(x,y)
                    print("threshold", band, len(x), output["thresholds"][f"{band}/{len(x)}"], flush=True)
    output["weak_order_dp_checks"] = dp_checks
    output["common_weight_joint_witnesses"] = {}
    for sample, ids in (("same_flares", common), ("any_P1", positive), ("all_listed", set(classes))):
        x = {i:classes[i] for i in sorted(ids)}
        y1 = {i:available["8-11"][i]["modulation_depth_percent"] for i in ids if i in available["8-11"]}
        y2 = {i:available["11-14"][i]["modulation_depth_percent"] for i in ids if i in available["11-14"]}
        for gamma in (2,3):
            output["common_weight_joint_witnesses"][f"{sample}/{gamma}"] = joint_low_band_witness(x,y1,y2,gamma)
            print("common-weight witness",sample,gamma,output["common_weight_joint_witnesses"][f"{sample}/{gamma}"],flush=True)
    args.output.write_text(json.dumps(output,indent=2,sort_keys=True)+"\n")


if __name__ == "__main__":
    main()
