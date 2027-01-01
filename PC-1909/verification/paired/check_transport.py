"""Alternative cyclic cost calculation and a small exhaustive assignment test."""
from itertools import permutations,product
from concurrent.futures import ProcessPoolExecutor
import argparse
import numpy as np
from recheck import decode
from summarize import rows
from transport import axis_lower


def exhaustive():
    rng = np.random.default_rng(190905)
    for a,b in [(1,1),(2,1),(2,2),(3,2)]:
        n = a+b
        shifts = np.array([[0,*s] for s in product(range(-2,3),repeat=n-1)])
        orders = [list(i+j) for i,j in product(permutations(range(a)),permutations(range(a,n)))]
        for r in range(24):
            x,y = rng.random((2,n))
            if r==0:
                x[:]=0.
                y[::2]=.5
            actual = axis_lower(x[None,:],y,np.arange(n)<a)[0]
            diff = x-y[np.asarray(orders)]
            expected = (diff[:,None,:]-shifts).var(axis=2).min()
            assert abs(expected-actual)<1.e-12,(x,y,expected,actual)
    print('PASS 96 exhaustive small assignments, including cyclic ties',flush=True)


def rotation_cost(x,y):
    n=len(y)
    p=np.sort(x%1,axis=1)
    sorted_y = np.sort(y%1)
    q = np.array([np.r_[sorted_y[j:],1+sorted_y[:j]] for j in range(n)])
    u,v = np.mean(p,axis=1),np.mean(q,axis=1)
    p,q = p-u[:,None],q-v[:,None]
    sqr = (p*p).sum(axis=1)[:,None]+(q*q).sum(axis=1)[None,:]-2*(p @ q.T)
    return u[:,None]-v[None,:], np.maximum(sqr,0.)


def independent(x,y,li):
    a,energy_a = rotation_cost(x[:,li],y[li])
    b,energy_b = rotation_cost(x[:,~li],y[~li])
    factor = li.mean()*(1-li.mean())
    out = np.full(len(x),np.inf)
    for j in range(b.shape[1]):
        w=(a-b[:,j,None]+.5)%1.-.5
        value=(energy_a+energy_b[:,j,None])/len(li)+factor*w*w
        out=np.minimum(out,value.min(axis=1))
    return out


def verify(job):
    row,obs=job
    d,p = decode(row,'default'),decode(row,'p')
    assert d['sha']==row['default_hash'] and p['sha']==row['p_hash']
    li = np.array([s[0]['element']=='Li' for s in p['labels']])
    cell=d['matrix'][0]
    g = cell@cell.T
    inv = np.linalg.inv(g)
    h = 1/np.sqrt(np.diag(inv))
    top = np.linalg.eigvalsh(h[:,None]*inv*h[None,:])[-1]
    least = np.linalg.eigvalsh(g)[0]
    errors=[]
    for label,ix in [('terminal',len(p['v'])-1),('shared',min((len(d['v'])-1)//2,len(p['v'])-1))]:
        r = np.stack([independent(d['x'][:,:,j],p['x'][ix,:,j],li) for j in range(3)])
        projection = r*(h*h)[:,None]
        bound2 = np.maximum.reduce([projection.max(axis=0),projection.sum(axis=0)/top,
                                    r.sum(axis=0)*least])
        value = np.sqrt(bound2.min())
        reference = float(obs[label+'_lb'])
        errors.append(abs(reference-value))
        assert errors[-1]<1e-7,(row['identifier'],label,value,reference)
        assert all((value>c+1e-9)==(reference>c+1e-9) for c in (.05,.1,.2))
    return max(errors)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--raw',action='store_true')
    cli.add_argument('--workers',type=int,default=2)
    args=cli.parse_args()
    exhaustive()
    if args.raw:
        a=[r for r in rows('full.csv') if r['paired']=='1']
        b=rows('transport.csv')
        assert len(a)==len(b)==770 and all(x['identifier']==y['identifier'] for x,y in zip(a,b))
        with ProcessPoolExecutor(args.workers) as pool:
            maximum=0.
            for j,err in enumerate(pool.map(verify,zip(a,b)),1):
                maximum=max(maximum,err)
                if j%100==0:
                    print(j,maximum,flush=True)
        print('PASS all 1540 recorded-path minima, max delta',maximum)
