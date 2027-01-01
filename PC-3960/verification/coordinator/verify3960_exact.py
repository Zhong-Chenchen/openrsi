"""Integer Gram and harmonic checks on saved Fourier coefficients and a fixed reference time."""
from datetime import datetime, timezone
from fractions import Fraction
from math import isqrt, tan
from pathlib import Path
import json

import numpy as np


def integer(x, scale):
    a, b = float(x).as_integer_ratio()
    assert scale % b == 0
    return a*(scale//b)


def complex_integer(x, scale):
    return integer(x.real,scale), integer(x.imag,scale)


def plus(x,y):
    return x[0]+y[0],x[1]+y[1]


def times(x,y):
    a,b = x
    c,d = y
    return a*c-b*d,a*d+b*c


def rotate(x, sign):
    return -sign*x[1],sign*x[0]


def projected(u, axis, sign):
    # Twice the helical projection of a transverse vector.
    out = list(u)
    out[axis] = (0,0)
    j,k = (axis+1)%3,(axis+2)%3
    out[j] = plus(u[j],rotate(u[k],-sign))
    out[k] = plus(u[k],rotate(u[j],sign))
    return out


def transverse(v, k):
    # Return |k|^2 P_k v. All twelve partner vectors have the same squared norm.
    length = sum(a*a for a in k)
    dot = [sum(a*x[j] for a,x in zip(k,v)) for j in (0,1)]
    return [(length*x[0]-a*dot[0],length*x[1]-a*dot[1]) for a,x in zip(k,v)]


def frame(vectors, forced, derivative, kf, scale):
    raw = {tuple(key):[complex_integer(v,scale) for v in row] for key,row in zip(vectors,forced)}
    rows = np.zeros((18,13),dtype=object)
    for axis in range(3):
        for sign in (1,-1):
            p = [0,0,0]
            p[axis] = sign*kf
            u = raw[tuple(p)]
            for hi,h in enumerate((1,-1)):
                w = projected(u,axis,h*sign)
                column = 1+2*axis+hi
                for target in range(3):
                    if target == axis:
                        continue
                    partner = [-x for x in p]
                    partner[target] = 1
                    q = transverse(raw[tuple(partner)],partner)
                    for component in range(3):
                        if component == target:
                            continue
                        pair = plus(times(w[target],q[component]),times(q[target],w[component]))
                        cosine = rotate(pair,-1)
                        sine = rotate(cosine,sign)
                        offset = 2*(3*target+component)
                        for part in (0,1):
                            rows[offset+part,column] += cosine[part]
                            rows[offset+part,column+6] += sine[part]
    # Set the origin to the recorded RHS, avoiding any rounded group subtraction.
    for k,val in enumerate(derivative.ravel()):
        for part,n in enumerate(complex_integer(val,scale)):
            j = 2*k+part
            rows[j,0] = n*2*scale*(1+kf*kf)-sum(rows[j,1:7])
    return rows.T@rows


def ceiling_norm(a,b):
    square = a*a+b*b
    root = isqrt(square)
    return root+int(root*root != square)


def harmonic_ceiling(g):
    # Twice the constant coefficient plus twice each real harmonic amplitude.
    out = 2*g[0,0]
    for i in range(1,7):
        s = i+6
        out += g[i,i]+g[s,s]
        out += ceiling_norm(4*g[0,i],4*g[0,s])
        out += ceiling_norm(g[i,i]-g[s,s],2*g[i,s])
        for j in range(i+1,7):
            t=j+6
            out += ceiling_norm(2*(g[i,j]+g[s,t]),2*(g[s,j]-g[i,t]))
            out += ceiling_norm(2*(g[i,j]-g[s,t]),2*(g[s,j]+g[i,t]))
    return out


def positive_definite(a):
    # Fraction-free Sylvester criterion. All pivots are principal determinants.
    previous = 1
    a = a.tolist()
    for k in range(len(a)):
        pivot = a[k][k]
        assert type(pivot) is int and pivot>0, k
        for i in range(k+1,len(a)):
            for j in range(k+1,len(a)):
                z = pivot*a[i][j]-a[i][k]*a[k][j]
                a[i][j],remainder = divmod(z,previous)
                assert remainder==0
        previous = pivot


def trial(g, denom, entry, sign):
    # Rounded suggestions are untrusted. Only the integer tests determine validity.
    angles = entry["angles"]
    params = [round(tan(a/2)*10**10) for a in angles]
    x = [Fraction(p,10**10) for p in params]
    c = [(1-t*t)/(1+t*t) for t in x]
    s = [2*t/(1+t*t) for t in x]
    assert all(u*u+v*v==1 for u,v in zip(c,s))
    v = np.array([Fraction(1),*c,*s],dtype=object)
    w = sign*g@v
    value = sign*(v@w)/denom
    shift = Fraction(str(entry["residual_min_eig"]))-Fraction(1,10**7)
    lambdas = [w[0]]+[v[i]*w[i]+v[i+6]*w[i+6] for i in range(1,7)]
    units = 10**11
    coefficients = [int((a/denom+shift)*units) for a in lambdas]
    diagonal = np.diag(np.array(coefficients+coefficients[1:],dtype=object))
    positive_definite(sign*units*g-denom*diagonal)
    bound = Fraction(sign*sum(coefficients),units)
    assert sign*(value-bound)>0
    return value,bound,dict(half_tangent_numerators=params, dual_numerators=coefficients)


def ratio(q, upward):
    assert q>0
    unit=10**8
    floor = isqrt((unit*unit*q.denominator)//q.numerator)
    return f"{(floor+int(upward))/unit:.8f}"


def verify(root,row,suggestion):
    name = row["file"]
    assert name==suggestion["name"]
    start, end = row["window"]
    with np.load(root/"observed"/name) as obs, np.load(root/"dns/runs"/name) as data:
        assert np.array_equal(obs["time"],data["time"])
        keep = (data["time"]>=start)&(data["time"]<end)
        coeffs = obs["coefficients"][keep]
        rhs = data["duk"][keep]
        vel = data["uk"][keep]
        vectors = obs["vectors"]
        assert vectors.shape==(18,3)
        assert np.all(vectors==vectors.astype(int))
        assert np.array_equal(vectors[:3],-vectors[3:6])
        assert np.array_equal(coeffs[:,:3],coeffs[:,3:6].conj())
        trans_error = float(np.max(np.abs((coeffs*vectors).sum(axis=-1))))
        assert trans_error < 1e-15
    scale = max(float(x).as_integer_ratio()[1] for a in (coeffs,rhs,vel)
                for x in np.ascontiguousarray(a).view(float).ravel())
    ref = Fraction.from_float(row["full"]["total_tau_eq_fixed"])
    energy = sum(a*a+b*b for a,b in (complex_integer(x,scale) for x in vel.ravel()))
    gram = np.zeros((13,13),dtype=object)
    harmonic = 0
    for r,acc in zip(coeffs,rhs,strict=True):
        g = frame(vectors,r,acc,row["parameters"]["kf"],scale)
        gram += g
        harmonic += harmonic_ceiling(g)
    numerator = ref.numerator**2
    denominator = energy*4*scale**2*ref.denominator**2*(1+row["parameters"]["kf"]**2)**2
    high_free = Fraction(harmonic*numerator,2*denominator)
    gram *= numerator
    minval,lower,small = trial(gram,denominator,suggestion["min_normalized_acceleration_squared"],1)
    maxval,upper,large = trial(gram,denominator,suggestion["max_normalized_acceleration_squared"],-1)
    assert 0 < lower < minval <= maxval < upper
    if upper < 1:
        label = "above"
    elif lower > 1:
        label = "below"
    else:
        assert minval < 1 < maxval
        label = "attainable"
    limits = [ratio(upper,False),ratio(maxval,True),ratio(minval,False),ratio(lower,True)]
    result = dict(name=name,frames=len(rhs),classification=label,scale_exp=scale.bit_length()-1,
                  unprojected_divergence_max_float=trans_error,
                  free_phase_floor=ratio(high_free,False),constant_phase_limits=limits,
                  low_accel=small,high_accel=large)
    print(name,label,result["free_phase_floor"],limits,flush=True)
    return result


if __name__=="__main__":
    folder = Path(__file__).resolve().parent/"round9/replay-3960-20270101T091327Z"
    root = folder/"PC-3960"
    trials = json.loads((folder/"constant-20270101T094226Z.json").read_text())["results"]
    rows=[]
    for d in ("analysis-final-v1","analysis-continuation-final"):
        rows.extend(json.loads((root/"equilibrium"/d/"results.json").read_text()))
    checks = [verify(root,r,s) for r,s in zip(rows,trials,strict=True)]
    assert len(checks)==13
    assert all((float(r["free_phase_floor"])>1)==r["name"].startswith("abc-") for r in checks)
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output=dict(utc=stamp,scope="Exact transverse projection of binary coefficients, observed derivative as phase origin, recorded fixed equilibrium time",
                half_tangent_denominator=10**10,dual_denominator=10**11,results=checks)
    (folder/f"exact-{stamp}.json").write_text(json.dumps(output,indent=2)+"\n")
