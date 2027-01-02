import math
import random
import itertools

a, M, J = 0.75, 0.2, 10000
eta = math.pi / (2 * J)

def data(j, ell):
    t = ell * eta
    c, s = math.cos(t), math.sin(t)
    b = (c * math.sin(t + eta) - a * s * math.cos(t + eta)) / (a * c * math.cos(t + eta) + s * math.sin(t + eta))
    u = {j: c, j + 1: s}
    k = {j: -a*b*s, j + 1: a*b*c}
    rate = math.hypot(a**(j+1)*(c-b*s), a**(j+2)*(s+b*c))
    return u, k, b, rate

def dot(x, y):
    return sum(v*y.get(k, 0.0) for k,v in x.items())
def combine(x, y, t):
    return {k: x.get(k, 0) + t*y.get(k, 0) for k in x.keys() | y.keys()}

random.seed(91726)
max_b = max(data(1, i)[2] for i in range(J))
max_increment = max(abs(data(1, i+1)[2] - data(1, i)[2]) for i in range(J-1))
print('max |b| on the 10000-point angle grid =', max_b)
print('max adjacent |delta b| =', max_increment)
print('max c1 =', max(data(1, i)[3] for i in range(J)))

# Build the ideal path with normalized radii stored logarithmically.
m, N = 8, 200*8
states = []
logr = 0.0
for i in range(N):
    logr = 2*i*math.log(a) - math.log1p(math.sqrt(-math.expm1(2*i*math.log(a))))
    states.append(({1:1.0}, {}, logr))
logr = 2*N*math.log(a) - math.log1p(math.sqrt(-math.expm1(2*N*math.log(a))))
for j in range(1, m):
    for ell in range(J):
        u,k,b,c = data(j,ell)
        states.append((u,k,logr))
        logr += math.log(c)
states.append(({m:1.0},{},logr))
# Check pairs, including nearby and cross-boundary pairs, normalized by r_i.
min_slack = 1.0
worst = None
pairs = [(i,i+1) for i in range(len(states)-1)]
pairs += [(random.randrange(len(states)-1), random.randrange(1,25000)) for _ in range(50000)]
for i,p in pairs:
    j = i+p
    if j >= len(states):
        continue
    u,k,lr = states[i]
    v,l,ls = states[j]
    s = math.exp(max(-745.0,ls-lr))
    x = combine(u,v,-s)
    y = combine(k,l,-s)
    kp = combine(k,l,s)
    xx = dot(x,x)
    slack = (M*M*xx-dot(y,y)-2*M*abs(dot(kp,x)))/xx
    if slack < min_slack:
        min_slack,worst = slack,(i,j,s)
print('minimum normalized pair slack =', min_slack, 'at', worst)

# Independently test the rearrangement direction for monotone M*x +/- y.
perm_slack = float('inf')
for trial in range(1000):
    x = sorted(random.uniform(-4,4) for _ in range(5))
    xp = sorted(random.uniform(-4,4) for _ in range(5))
    y = [0.1*v + 0.04*math.sin(v) for v in x]
    yp = [-0.08*v + 0.03*math.sin(v) for v in xp]
    for sign in (-1,1):
        left = [M*u-sign*v for u,v in zip(x,y)]
        right = [M*u+sign*v for u,v in zip(xp,yp)]
        direct = sum(u*v for u,v in zip(left,right))
        for order in itertools.permutations(range(5)):
            perm_slack = min(perm_slack, direct-sum(left[i]*right[order[i]] for i in range(5)))
print('minimum sorted dot-product advantage over permutations =', perm_slack)

def scalar_tv(q):
    z = math.sqrt(-q*math.log(q)/(1-q))
    return math.erf(z/math.sqrt(2*q))-math.erf(z/math.sqrt(2))
for t in (0.25,0.5):
    q=1-math.exp(-2*t)
    tv=scalar_tv(q)
    print('slow coordinate t/T =',t,'variance =',q,'exact TV =',tv)
    if t == 0.25: assert tv < .999
    else: assert tv > .001
assert max_b < .16 and min_slack > 0 and perm_slack > -1e-12
print('all numerical checks passed')
