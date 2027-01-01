"""Determinant moments versus direct centre-in-simplex sampling, d=2,...,5."""
from math import factorial
import json

from mpmath import iv
import numpy as np


def enclosed(x):
    return [float(np.nextafter(float(x.a), -np.inf)), float(np.nextafter(float(x.b), np.inf))]


def half_gamma(k):
    if k % 2 == 0:
        return iv.mpf(factorial(k//2-1))
    n = (k-1)//2
    return iv.sqrt(iv.pi)*factorial(2*n)/(4**n*factorial(n))


def theory(d):
    # h(m,p) is the p-th moment of a spherical vector's projected length.
    def h(m,p):
        return half_gamma(m+p)*half_gamma(d)/(half_gamma(m)*half_gamma(d+p))

    def parallelotope(k,p):
        prod = iv.mpf(1)
        for m in range(d-k+1,d+1):
            prod *= h(m,p)
        return prod

    n = d+1
    d_one = parallelotope(d,1)
    d_two = parallelotope(d,2)
    d_three = parallelotope(d,3)
    d11 = parallelotope(d-1,2)*h(1,1)**2
    d21 = parallelotope(d-1,3)*h(1,2)*h(1,1)
    d111 = parallelotope(d-2,3)*h(2,2)**3*3/(4*iv.pi)
    s1 = n*d_one
    s2 = n*d_two+n*(n-1)*d11
    s3 = n*d_three+3*n*(n-1)*d21+n*(n-1)*(n-2)*d111
    mean = s2/(s1*factorial(d))
    second = s3/(s1*factorial(d)**2)
    variance = second-mean**2
    max_volume = iv.sqrt(iv.mpf(n)**n/iv.mpf(d)**d)/factorial(d)
    unit_ball = iv.sqrt(iv.pi)**d/half_gamma(d+2)
    roots = d**(d-1)*unit_ball*s1/(2**d*n)
    angular = variance/max_volume**2
    tv = variance/(mean*max_volume)
    rate = iv.sqrt(2)**d-1
    assert angular.a>0 and tv.a>0
    if d == 2:
        assert abs(mean-(iv.pi/8+2/iv.pi)).b < 1e-50
        assert abs(second-iv.mpf(53)/48).b < 1e-50
        assert abs(roots-1).b < 1e-50
    if d == 3:
        assert abs(roots-3*iv.pi**2/16).b < 1e-50
    return {k:enclosed(v) for k,v in dict(
        stable_intensity_over_rho=roots, shape_mean=mean, shape_second=second,
        shape_variance=variance, maximum=max_volume, log_variance_factor=angular,
        tv_factor=tv, annulus_exponent_rate=rate,
        density_mode_log_variance_floor=angular*iv.exp(-(d-1)*rate),
        integrated_log_variance_floor=angular/(1+rate)**d,
        density_mode_tv_floor=tv*iv.exp(-(d-1)*rate)).items()}


def direct(d, target, blocks=64, batch=8192):
    # No sign flips or cone-volume sums. Reject spherical simplices whose
    # barycentric coordinates at the origin have a negative component.
    seed = 4657000+d
    rng = np.random.default_rng(seed)
    samples = []
    rhs = np.zeros((batch,d+1,1))
    rhs[:,-1,0] = 1.
    for _ in range(blocks):
        vertices = rng.normal(size=(batch,d,d+1))
        vertices /= np.linalg.norm(vertices,axis=1,keepdims=True)
        augmented = np.concatenate([vertices,np.ones((batch,1,d+1))],axis=1)
        barycentric = np.linalg.solve(augmented,rhs)[:,:,0]
        good = np.all(barycentric>0,axis=1)
        e = vertices[good,:,1:]-vertices[good,:,:1]
        volume = abs(np.linalg.det(e))/factorial(d)
        assert 0 < volume.min() <= volume.max() <= target["maximum"][1]
        samples.append([len(volume),*(sum_col.sum() for sum_col in (volume,volume**2,volume**3))])
    obs = np.asarray(samples)
    def quantities(rows):
        n, first, second, third = rows.T
        return np.stack([n/(batch*blocks),second/first,third/first],axis=-1)
    total = obs.sum(axis=0)
    estimated = quantities(total)
    delete = quantities(total-obs)
    delete[:,0] *= blocks/(blocks-1)
    se = delete.std(axis=0,ddof=0)*np.sqrt(blocks-1)
    reference = np.array([2.**(-d),target["shape_mean"][0],target["shape_second"][0]])
    score = abs(estimated-reference)/se
    assert np.max(score) < 6
    return dict(seed=seed,blocks=blocks,block_size=batch,accepted=int(total[0]),
                quantities=["well_centered_rate","shape_mean","shape_second"],
                estimate=estimated.tolist(),block_jackknife_se=se.tolist(),
                abs_deviation_in_se=score.tolist())


def main():
    iv.dps = 72
    for d in (2,3,4,5):
        target = theory(d)
        sampled = direct(d,target)
        print(json.dumps({"dimension":d,"theory":target,"direct":sampled},sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
