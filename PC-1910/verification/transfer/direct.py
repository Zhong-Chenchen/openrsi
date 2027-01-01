"""Small portable audit on all 332 matched structures using a direct dense mask expansion."""
from pathlib import Path
import numpy as np
from scipy.special import expit

D=Path(__file__).resolve().parent


def apply(arch, select, size, weights):
    d=int(arch['width'])
    out=np.zeros((len(select),6))
    seen=np.zeros(len(select),dtype=int)
    for k in [key for key in arch if key.startswith('index')]:
        m=int(k[5:])
        active=np.flatnonzero(select[arch[k]])
        if not len(active):
            continue
        mask=np.array([[(number//(2**i))%2 for i in range(m)] for number in range(2**m)],dtype=int)
        # Row T, column S gives the coefficient for f(S) in the interaction of T.
        matrix=np.array([[(-1)**(t.bit_count()-s.bit_count()) if (s & t)==s else 0
                          for s in range(2**m)] for t in range(2**m)],dtype=np.float64)
        orders=1+mask.sum(axis=1)
        for start in range(0,len(active),128):
            j=active[start:start+128]
            ix=arch[k][j]
            seen[ix]+=1
            subset=np.arange(len(ix))
            center=arch['center'][ix]
            x=np.zeros((len(ix),len(mask),3*d))
            x[subset,:,center]=1.
            for ch in [1,2]:
                x[subset,:,ch*d+center]=arch[f'self{ch}'][ix,None]
                for i in range(m):
                    element=arch[f'color{m}'][j,i]
                    x[subset,:,ch*d+element]=arch[f'w{ch}_{m}'][j,i,None]*mask[None,:,i]
            flat=x.reshape(-1,3*d)
            for name in ('0','2','4'):
                flat=flat @ weights[name+'.weight'].T+weights[name+'.bias']
                if name!='4':
                    flat=expit(flat)*flat
            raw=flat.reshape(len(ix),-1)
            values=raw @ matrix.T
            supported=arch[f'cover{m}'][size,j]
            out[ix]=np.column_stack([raw[:,-1],values[:,orders<=4].sum(axis=1),
                  np.where(supported,values,0).sum(axis=1),values[:,orders<=3].sum(axis=1),
                  abs(values[:,orders>4]).sum(axis=1),np.where(supported,0,abs(values)).sum(axis=1)])
    np.testing.assert_array_equal(seen,select.astype(int))
    return out


def verify(name):
    src=D/('lookup' if name=='U5' else 'interaction')
    with np.load(src/f'{name}-features.npz') as f:
        arch=dict(f)
    total=0
    for pos,size in enumerate([20000,55000]):
        with np.load(D/f'hull/{name}-{size}-panel.npz') as f:
            fixed=f['index']
        mask=np.zeros(len(arch['count']),dtype=bool)
        mask[fixed]=True
        selected=np.repeat(mask,arch['count'])
        with np.load(src/f'{name}-{size}.npz') as f:
            ref=f['outputs'][:,fixed]
        if name=='U5':
            paths=[src/f'U5-{size}-graph-{s}.npz' for s in range(1910,1913)]
        elif name=='OQ':
            paths=[D/f'fits/graph-{size}-{s}.npz' for s in range(1910,1916)]
        else:
            paths=[Path(f'evidence/fresh-seeds/M5-{size}-{s}.npz') for s in range(1913,1919)]
        for path,target in zip(paths,ref):
            with np.load(path) as f:
                net={k:f[k].astype(float) for k in f if k.endswith(('weight','bias'))}
            x=apply(arch,selected,pos,net)
            first=arch['count'].cumsum()-arch['count']
            pred=np.add.reduceat(x,first,axis=0)[fixed]/arch['count'][fixed,None]
            err=abs(pred-target).max()
            assert err<1.e-10,err
            total+=len(pred)
            print(name,path.name,len(pred),err,flush=True)
    return total


if __name__=='__main__':
    print('PASS all direct mask coordinates and outputs',sum(verify(d) for d in ['U5','OQ','MP']))
