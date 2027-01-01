"""Independent full-graph audit of the compact hull and transport witnesses.

Run from PC-1910. Uses actual train rows and fitted tensors; no import of the
hull search, score code, lookup or original training code.
"""
import csv
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
from scipy.spatial.distance import cdist

ROOT = Path(__file__).resolve().parent
H = ROOT/'hull'
sys.path.append(str(Path('scripts').resolve()))
from graphs import Graphs


def load(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def exact_mix(columns, query, active):
    matrix = [[Fraction(int(row[k]),int(row.sum())) for row in [*columns,query]] for k in active]
    for j in range(len(columns)):
        pivot = next(i for i in range(j,len(matrix)) if matrix[i][j])
        matrix[j],matrix[pivot] = matrix[pivot],matrix[j]
        matrix[j] = [v/matrix[j][j] for v in matrix[j]]
        for i,row in enumerate(matrix):
            if i!=j:
                matrix[i] = [v-row[j]*w for v,w in zip(row,matrix[j])]
    assert all(not any(r) for r in matrix[len(columns):])
    return [r[-1] for r in matrix[:len(columns)]]


def fractions(count,indices,weights):
    total = 0
    for query,ii,ws in zip(count[-len(indices):],indices,weights):
        if not ws.any():
            continue
        support = np.where(ws>1.e-12)[0]
        active = np.flatnonzero(query+count[ii[support]].sum(axis=0))
        positive = exact_mix(count[ii[support]],query,active)
        assert sum(positive)==1 and min(positive)>0
        assert max(abs(float(t)-ws[j]) for j,t in zip(support,positive)) < 1.e-8
        for k in active:
            f = sum(t*Fraction(int(count[ii[j],k]),int(count[ii[j]].sum())) for j,t in zip(support,positive))
            assert f == Fraction(int(query[k]),int(query.sum()))
        total+=1
    return total


def independent_forward(g,rows,path):
    with np.load(path) as model:
        layers = [tuple(model[stage+'.'+col].astype(float) for col in ['weight','bias'])
                  for stage in ['0','2','4']]
    vectors,sites = [],[]
    for off in range(0,len(rows),2048):
        group = rows[off:off+2048]
        count = np.diff(g.offsets)[group]
        x = g.x[g.sites(group)]
        for w,b in layers[:2]:
            h = (x @ w.T) + b
            x = h*expit(h)
        first = np.r_[0,count.cumsum()[:-1]]
        vectors.append(np.add.reduceat(x,first,axis=0)/count[:,None])
        w,b = layers[-1]
        sites.append((x @ w.T + b).ravel())
    return np.vstack(vectors),np.concatenate(sites)


def nearest(g,rows,n,values,data):
    centers = g.central[g.sites(rows)]
    radix = len(g.alphabet)
    rnd = np.random.default_rng(5963)
    elem = rnd.normal(size=(radix,7))
    elem /= np.linalg.norm(elem,axis=1)[:,None]
    sparse = g.x[g.sites(rows)]
    v = np.column_stack([sparse[:,k*radix:(k+1)*radix] @ elem for k in [1,2]])
    train_sites = np.diff(g.offsets)[rows[:n]].sum()
    actual,query = np.split(values,[train_sites])
    np.testing.assert_allclose(data['actual'],query,atol=1e-10,rtol=0)
    index = data['indices']
    mapping = np.full(len(g.central),-1,dtype=int)
    mapping[g.sites(rows[:n])] = np.arange(train_sites)
    ids = mapping[index]
    assert (ids>=0).all()
    np.testing.assert_array_equal(centers[ids],np.repeat(centers[train_sites:,None],20,axis=1))
    np.testing.assert_allclose(data['neighbors'],actual[ids],atol=1e-10,rtol=0.)
    np.testing.assert_allclose(data['distances'],np.linalg.norm(v[ids]-v[train_sites:,None,:],axis=2),
                               atol=2e-11,rtol=0.)
    less,more = query.copy(),query.copy()
    ties=0
    poor = data['poor_mask']
    np.testing.assert_array_equal(poor,data['distances'][:,0]>data['cutoff'])
    for c in np.unique(centers[train_sites:]):
        ix = np.flatnonzero(centers[train_sites:]==c)
        source = np.flatnonzero(centers[:train_sites]==c)
        src = v[source]
        for start in range(0,len(ix),24):
            subset = ix[start:start+24]
            dist = cdist(v[train_sites+subset],src)
            selected = np.partition(dist,19,axis=1)[:,:20]
            np.testing.assert_allclose(np.sort(selected,axis=1),data['distances'][subset],atol=2e-11,rtol=0.)
            for row,i in enumerate(subset):
                if not poor[i]:
                    continue
                eligible = source[dist[row]<=data['distances'][i,4]+1.e-10]
                assert len(eligible)>=5
                ties+=len(eligible)>5
                less[i],more[i] = actual[eligible].min(),actual[eligible].max()
    sizes = np.diff(g.offsets)[rows[n:]]
    starts = sizes.cumsum()-sizes
    return [np.add.reduceat(x,starts)/sizes for x in (less,more)],ties


def check(name,code,seeds,n):
    g = Graphs.load(code)
    with np.load(H/f'{name}-{n}-panel.npz') as f:
        source = f['rows']
        indices = f['index']
        count = f['counts']
        if name=='OQ':
            tr,te = np.arange(n),np.arange(57500,len(g.ids))
        else:
            with np.load('.cache/features/'+code+'5_sites.npz') as raw:
                tr,te = raw['tr'][:n], raw['te']
        np.testing.assert_array_equal(source,np.r_[tr,te[indices]])
        np.testing.assert_array_equal(f['alphabet'],g.alphabet)
    nt = np.diff(g.offsets)[source]
    ix = np.repeat(np.arange(len(source)),nt)*len(g.alphabet)+g.central[g.sites(source)]
    counts = np.bincount(ix,minlength=count.size).reshape(count.shape)
    np.testing.assert_array_equal(counts,count)
    with np.load(H/f'{name}-{n}-fractions.npz') as mix:
        assert mix['indices'].max()<n
        positive = fractions(count,mix['indices'],mix['coeff'])
    with np.load(H/f'{name}-{n}-joint.npz') as f:
        directions = f['direction']
        joint = f['margin']
    dot = np.zeros((len(source),len(indices)))
    max_gap, max_quant = 0.,0.
    total = None
    for j,s in enumerate(seeds):
        tag = f'{name}-{n}-{s}'
        if name=='MP':
            path = Path(f'evidence/fresh-seeds/M5-{n}-{s}.npz')
        elif name=='U5':
            path = ROOT/f'lookup/U5-{n}-graph-{s}.npz'
        else:
            path = ROOT/f'fits/graph-{n}-{s}.npz'
        x,y = independent_forward(g,source,path)
        total = y if total is None else total+y
        with np.load(H/(tag+'.npz')) as pack:
            delta = abs(pack['train']*pack['scale']-x[:n]).max(axis=0)
            assert (delta<=pack['limit']+1e-12).all()
            max_quant=max(max_quant,delta.max())
            np.testing.assert_allclose(x[n:],pack['query'],atol=1e-11,rtol=0.)
        with np.load(H/(tag+'-proof.npz')) as proof:
            d = proof['direction']
            # Each score is relative to the query, accumulated by blocks.
            ref = np.einsum('ij,ij->i',x[n:],d)
            best = np.maximum.reduce([(x[k:min(k+4096,n)] @ d.T).max(axis=0) for k in range(0,n,4096)])
            max_gap=max(max_gap,abs(ref-best-proof['margin']).max())
        dot += x @ directions[:,j].T
    assert max_gap<1e-10
    np.testing.assert_allclose(np.diag(dot[n:])-dot[:n].max(axis=0),joint,rtol=0.,atol=1.e-10)
    del dot
    # Lookup archives store fixed structures in ascending test-row order.
    with np.load(ROOT/f'lookup/lookup-{name}-{n}.npz') as f:
        order = np.argsort(indices)
        np.testing.assert_array_equal(f['fixed'],indices[order])
        sites = np.diff(g.offsets)[source]
        parts = np.split(total/len(seeds),sites.cumsum()[:-1])
        y = np.concatenate([*parts[:n],*(parts[k+n] for k in order)])
        bounds,ties = nearest(g,np.r_[tr,te[indices[order]]],n,y,dict(f))
    print(name,n,'exact fractions',positive,'of',len(indices),'gap residual',max_gap,
          'quant max',max_quant,'poor k5 ties',ties,flush=True)
    return np.array(bounds)[:,np.argsort(order)].T


if __name__=='__main__':
    details=load(H/'cases.csv')
    rows=[]
    for name,code,seeds in [('U5','J',range(1910,1913)),('OQ','transfer-O5',range(1910,1916)),
                            ('MP','M',range(1913,1919))]:
        selected = [r for r in details if r['dataset']==name]
        bounds = np.array([check(name,code,seeds,n) for n in (20000,55000)])
        for j,r in enumerate(selected):
            y = float(r['y'])
            best = np.maximum(0,np.maximum(bounds[:,j,0]-y,y-bounds[:,j,1]))
            assert np.all(best<=np.array([float(r['best_five_'+str(n)]) for n in (20000,55000)])+1e-10)
            rows.append(dict(dataset=name,id=r['id'],side=r['side'],lower20=bounds[0,j,0],
                    upper20=bounds[0,j,1],lower55=bounds[1,j,0],upper55=bounds[1,j,1],worst_best=best.max()))
        print(name,'raw hits excluded with all fifth-distance ties included',sum(
            r['side']=='high' and max(abs(float(r[f'mean_pred_{n}'])-float(r['y'])) for n in (20000,55000))<.1
            and z['worst_best']>=.1 for r,z in zip(selected,rows[-len(selected):])),flush=True)
    with (H/'ties.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('PASS',len(rows),'fixed structures, all neighborhoods, all hull supports and exact positive mixtures')
