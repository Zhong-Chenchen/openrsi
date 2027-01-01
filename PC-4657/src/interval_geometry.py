#!/usr/bin/env python3
"""Outward-rounded interval certificate for the guarded six-point families.

Uses mpmath.iv interval arithmetic at 50 decimal digits. Each obstacle is
allowed to move independently within a coordinate square of half-width delta;
the requested Euclidean placement disc is contained in that square. Every
one of the 20 triples is tested for determinant, empty-circle signs, and root
barycentric signs. This is a finite-band certificate, not an exact-radius
numerical probability estimate.
"""
from __future__ import annotations
import argparse, itertools, json, math
from pathlib import Path
from mpmath import iv

iv.dps=50

def dot(a,b): return a[0]*b[0]+a[1]*b[1]
def cross(a,b): return a[0]*b[1]-a[1]*b[0]
def minus(a,b): return [a[0]-b[0],a[1]-b[1]]
def interval_bounds(x):
    return [math.nextafter(float(x.a),-math.inf),math.nextafter(float(x.b),math.inf)]
def lower(x): return float(x.a)
def upper(x): return float(x.b)
def positive(x): return lower(x)>0
def negative(x): return upper(x)<0

def circum(tri):
    a,b,c=tri; u=minus(b,a); v=minus(c,a); D=cross(u,v)
    if lower(D)<=0<=upper(D): raise ArithmeticError('interval determinant contains zero')
    u2=dot(u,u); v2=dot(v,v)
    w=[(u2*v[1]-v2*u[1])/(2*D),(u[0]*v2-v[0]*u2)/(2*D)]
    center=[a[0]+w[0],a[1]+w[1]]
    return center, dot(w,w),D

def bary(x,tri):
    a,b,c=tri; D=cross(minus(b,a),minus(c,a))
    return [cross(minus(b,x),minus(c,x))/D,
            cross(minus(c,x),minus(a,x))/D,
            cross(minus(a,x),minus(b,x))/D]

def area(tri):
    D=cross(minus(tri[1],tri[0]),minus(tri[2],tri[0]))
    if lower(D)>0: return D/2
    if upper(D)<0: return -D/2
    raise ArithmeticError('area interval has nonpositive orientation')

def family(hs,delta):
    h=iv.mpf(hs); z=iv.mpf(0); half=iv.mpf('0.5'); sq=iv.sqrt(iv.mpf(3)); eps=iv.mpf([-delta,delta])
    ref=[[z,sq],[-iv.mpf(1),z],[iv.mpf(1),z],[z,-h],
         [half+sq*h/2,sq/2+h/2],[-half-sq*h/2,sq/2+h/2]]
    pts=[[p[0]+eps,p[1]+eps] for p in ref]
    root=pts[:3]; O,rr,_=circum(root); R=iv.sqrt(rr); root_area=area(root)
    audits=[]; accepted=[]
    for inds in itertools.combinations(range(6),3):
        tri=[pts[j] for j in inds]; cc,rsq,D=circum(tri)
        powers=[dot(minus(pts[j],cc),minus(pts[j],cc))-rsq for j in range(6) if j not in inds]
        b=bary(cc,root)
        inside=all(positive(v) for v in b); outside=any(negative(v) for v in b)
        empty=all(positive(v) for v in powers); blocked=any(negative(v) for v in powers)
        if not (inside or outside): raise ArithmeticError(f'root classification unresolved: {inds}')
        if not (empty or blocked): raise ArithmeticError(f'circle classification unresolved: {inds}')
        self_b=bary(cc,tri)
        is_stable=all(positive(v) for v in self_b)
        is_unstable=any(negative(v) for v in self_b)
        # Only candidate self-stability is required.
        if empty and inside:
            accepted.append(inds)
            if not (is_stable or is_unstable): raise ArithmeticError(f'stability unresolved: {inds}')
        audits.append({'triple':list(inds),'root_inside':inside,'circle_empty':empty,
                       'root_bary_lower':[interval_bounds(v)[0] for v in b],
                       'other_power_bounds':[interval_bounds(v) for v in powers],
                       'self_stable':is_stable,'self_unstable':is_unstable})
    # Guard [-3,3] x [-2.5,3.5]; root protection B(O,2R).
    guard_ok=(lower(O[0]-2*R)>-3 and upper(O[0]+2*R)<3 and lower(O[1]-2*R)>-2.5 and upper(O[1]+2*R)<3.5)
    for point in pts:
        guard_ok &= (lower(point[0])>-3 and upper(point[0])<3 and
                     lower(point[1])>-2.5 and upper(point[1])<3.5)
    for inds in accepted:
        cc,rsq,_=circum([pts[j] for j in inds]); rad=iv.sqrt(rsq)
        guard_ok &= (lower(cc[0]-rad)>-3 and upper(cc[0]+rad)<3 and lower(cc[1]-rad)>-2.5 and upper(cc[1]+rad)<3.5)
    if not guard_ok: raise ArithmeticError('guard does not contain relevant protected disks')
    return {'h':hs,'root_R':interval_bounds(R),'root_area':interval_bounds(root_area),'accepted':[list(x) for x in accepted],
            'guard_ok':bool(guard_ok),'audit':audits,'_points':pts,'_root_area':root_area}

def build_certificate(delta=1e-5, rho=1.0):
    """Return the certificate for the recorded a=rho=1, delta=1e-5 case."""
    delta=float(delta)
    if delta != 1e-5 or rho != 1.0:
        raise ValueError('The quantitative certificate is scoped to delta=1e-5 and rho=1')
    A=family('1.2',delta); B=family('0.8',delta)
    expectedA={(0,1,2)}; expectedB={(0,1,2),(0,1,5),(0,2,4),(1,2,3)}
    if set(map(tuple,A['accepted']))!=expectedA or set(map(tuple,B['accepted']))!=expectedB: raise AssertionError('candidate set changed')
    def get(triples,which):return next(q for q in triples['audit'] if q['triple']==list(which))
    if not get(A,(0,1,2))['self_stable'] or not get(B,(0,1,2))['self_stable']: raise AssertionError('root stability')
    for triple in sorted(expectedB-expectedA):
        if not get(B,triple)['self_unstable']: raise AssertionError('B predecessor stability')
    qareas=[area([B['_points'][j] for j in triple]) for triple in sorted(expectedB-expectedA)]
    for fam in (A, B):
        center, rr, _ = circum(fam['_points'][:3])
        radius = iv.sqrt(rr)
        for q in fam['_points'][3:]:
            dist = iv.sqrt(dot(minus(q, center), minus(q, center)))
            if lower(dist-radius) <= 0:
                raise AssertionError('placement disc can intersect the conditioned empty circle')
    # Bounds use downward/upward rounding on recorded interval endpoints.
    qlo=min(interval_bounds(x)[0] for x in qareas)
    # Interval arithmetic supplies the claimed inequality; the displayed
    # floating-point summary is deliberately looser than the interval bound.
    ratio_iv=(B['_root_area']+sum(qareas))/A['_root_area']
    ratio=interval_bounds(ratio_iv)[0]
    # We deliberately round the final claimed separation down to decimal-safe values.
    if ratio <= 2.38: raise AssertionError('separation does not exceed 2.38')
    rlo=min(A['root_R'][0],B['root_R'][0]); rhi=max(A['root_R'][1],B['root_R'][1]);
    target=2/math.sqrt(3); eps=max(target-rlo,rhi-target)
    # A conservative proof uses [R*-0.001,R*+0.001] if the interval fits.
    if eps >= .001: raise AssertionError('radius band not certified')
    del A['_points']; del B['_points']; del A['_root_area']; del B['_root_area']
    # Unconditional fixed-window event probability.  Typical-state conditional
    # probabilities require the separate stationary intensity normalization.
    delta_iv=iv.mpf('0.00001')
    p0_iv=iv.exp(-iv.mpf(36))*(iv.pi*delta_iv**2)**6
    q0_iv=p0_iv/(96*iv.pi) # lambda_stable,band <= (8*pi/3)*rho, Q area 36
    var_band_iv=q0_iv**2*iv.log(iv.mpf('2.38'))**2
    if lower(p0_iv) <= 2.2e-73 or lower(var_band_iv) <= 3.9e-151:
        raise AssertionError('conservative finite-band probability bound failed')
    # Typical stable-triangle Palm law at fixed R: require each labelled angle
    # in a window of half-width delta/4 around the equilateral angles.  The
    # normalization over all triples is at most 1.3*(2*pi)^3.  For
    # |R-R*| <= delta/4, the root vertices remain in their placement squares.
    angular_iv=(delta_iv/(4*iv.pi))**3/iv.mpf('1.3')
    exterior_iv=iv.exp(-iv.mpf(36))*(iv.pi*delta_iv**2)**3
    q_exact_iv=angular_iv*exterior_iv
    var_exact_iv=q_exact_iv**2*iv.log(iv.mpf('2.38'))**2
    radius_ref=2/iv.sqrt(iv.mpf(3))
    root_deviation=delta_iv/4+(radius_ref+delta_iv/4)*delta_iv/4
    if upper(root_deviation) >= lower(delta_iv):
        raise AssertionError('exact-R angular window leaves the placement squares')
    if lower(q_exact_iv) <= 2.7e-63 or lower(var_exact_iv) <= 5.3e-126:
        raise AssertionError('conservative exact-radius Palm bound failed')
    d={'arithmetic':'mpmath.iv outward-rounded 50 decimal digits; coordinate squares enclose the placement discs',
       'delta':delta,'rho':1,'guard':[-3,-2.5,3,3.5],'A':A,'B':B,'neighbor_area_lower':qlo,
       'computed_ratio_lower':ratio,'claimed_ratio_lower':2.38,'reference_R':target,'radius_interval':[rlo,rhi],
       'claimed_band_epsilon':0.001,'event_probability_p0_interval':interval_bounds(p0_iv),
       'typical_state_q_interval':interval_bounds(q0_iv),
       'lambda_all_upper':8*math.pi/3,'variance_lower':3.9e-151,
       'normalization':'q_A,q_B >= p0/(36 * (8*pi/3)); independently obtained from a marked-state intensity bound',
       'exact_R_half_width':2.5e-6,'angular_window_half_width':2.5e-6,
       'exact_R_angular_probability_interval':interval_bounds(angular_iv),
       'exact_R_exterior_probability_interval':interval_bounds(exterior_iv),
       'exact_R_q_lower':2.7e-63,'exact_R_variance_lower':5.3e-126,
       'caveat':'stationary state-uniform Palm measure; q is not the fixed-window probability p0'}
    return d

def main(args):
    d=build_certificate(delta=args.delta)
    Path(args.out).parent.mkdir(parents=True,exist_ok=True); Path(args.out).write_text(json.dumps(d,indent=2)+chr(10))
    print(json.dumps({k:v for k,v in d.items() if k not in ('A','B')},indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--delta',default='0.00001');p.add_argument('--out',default='results/interval_geometry.json');main(p.parse_args())

