#!/usr/bin/env python3
"""Frequency-conditioned dispersion and block-order tests; see submission/."""
import csv, json, math, os
from collections import Counter
from pathlib import Path
import numpy as np
from numba import njit
from scipy.optimize import minimize_scalar
from scipy.special import gammaln, logsumexp
from baseline import tokens_from

OUT = Path(os.environ.get('PC7794_OUTPUT', 'results'))
OUT.mkdir(parents=True, exist_ok=True)
B = 20
LOW, HIGH = 10, 100
BASE_SEED = 1927794
SIMULATIONS_TRAIN = 99
SIMULATIONS_TEST = 499
PERMUTATIONS = 10000

@njit
def sample_conditional(first, totals, descending, n, seed):
    """Exactly uniform sequence given every labeled type count and first position.

    Assign repeat positions for types in descending order of first appearance.
    The Fenwick tree permits uniform sampling of unused eligible positions.
    """
    np.random.seed(seed)
    tree=np.ones(n+1, dtype=np.int64); tree[0]=0
    out=np.empty(n, dtype=np.int32)
    for w in range(len(first)):
        out[first[w]]=w
        tree[first[w]+1]=0
    for i in range(1,n+1):
        j=i+(i&-i)
        if j<=n: tree[j]+=tree[i]
    total=n-len(first)
    highest=1
    while highest*2<=n: highest*=2
    for z in range(len(descending)):
        w=descending[z]; f=first[w]
        # All first-occurrence sites are excluded, hence prefix(f+1)
        # counts the unused repeat positions at or before this first site.
        for unused in range(totals[w]-1):
            i=f+1; prefix=0
            while i>0:
                prefix+=tree[i]; i-=i&-i
            if prefix>=total:
                raise ValueError('no legal slots remain')
            rank=np.random.randint(prefix,total)+1
            index=0; bit=highest
            while bit:
                j=index+bit
                if j<=n and tree[j]<rank:
                    index=j; rank-=tree[j]
                bit//=2
            out[index]=w
            i=index+1
            while i<=n:
                tree[i]-=1; i+=i&-i
            total-=1
    return out

@njit
def block_counts(ids, select, edges, n_selected):
    out=np.zeros((n_selected,len(edges)-1),dtype=np.int64)
    for b in range(len(edges)-1):
        for t in range(edges[b],edges[b+1]):
            s=select[ids[t]]
            if s>=0: out[s,b]+=1
    return out

def dispersion(c):
    n=c.sum(axis=1)
    return float(np.mean(np.sum(c*(c-1),axis=1)/(n*(n-1))))

def dm_logs(c,q,k):
    n=c.sum(axis=1)
    return (gammaln(n+1)-gammaln(c+1).sum(axis=1) + gammaln(k)-gammaln(k+n)
            + (gammaln(c+k*q)-gammaln(k*q)).sum(axis=1))

def hypergeom_logs(c,lengths):
    n=c.sum(axis=1); N=int(lengths.sum())
    return ((gammaln(lengths+1)-gammaln(c+1)-gammaln(lengths-c+1)).sum(axis=1)
            -(gammaln(N+1)-gammaln(n+1)-gammaln(N-n+1)))

def matrix_and_ids(words):
    # IDs are stable lexicographic labels; first appearances are not relabeled.
    ctr=Counter(words); vocabulary=sorted(ctr)
    idx={word:i for i,word in enumerate(vocabulary)}
    ids=np.fromiter((idx[w] for w in words),dtype=np.int32,count=len(words))
    totals=np.bincount(ids,minlength=len(vocabulary)).astype(np.int64)
    first=np.full(len(vocabulary),len(ids),dtype=np.int64)
    np.minimum.at(first,ids,np.arange(len(ids)))
    chosen=np.flatnonzero((totals>=LOW)&(totals<=HIGH))
    sel=np.full(len(vocabulary),-1,dtype=np.int32); sel[chosen]=np.arange(len(chosen))
    edges=np.linspace(0,len(ids),B+1,dtype=np.int64)
    c=block_counts(ids,sel,edges,len(chosen))
    return ids,totals,first,chosen,sel,edges,c,vocabulary

def order_test(c, seed):
    n=c.sum(axis=1).astype(float)
    x=c/np.sqrt(n*(n-1))[:,None]
    K=(B/len(c))*(x.T@x)
    observed=float(np.diag(K,1).sum())
    mu=float((K.sum()-np.trace(K))/B)
    rng=np.random.default_rng(seed)
    perms=np.array([rng.permutation(B) for _ in range(PERMUTATIONS)])
    vals=K[perms[:,:-1],perms[:,1:]].sum(axis=1)
    sd=float(np.std(vals,ddof=1)); z=(observed-mu)/sd
    zp=(vals-mu)/sd
    loglr=float(z-(logsumexp(zp)-math.log(PERMUTATIONS)))
    return {'observed':observed,'mean_exact':mu,'sd_mc':sd,'z':float(z),
            'p_upper_mc':float((1+np.count_nonzero(vals>=observed))/(PERMUTATIONS+1)),
            'log_lr_beta1_mc':loglr}, vals

def main():
    manifest=json.loads(Path('data/manifest.json').read_text())
    works=[]
    for i,item in enumerate(manifest):
        words=tokens_from(Path(f'data/raw/{item["id"]}.txt'),item['sha256'])
        ids,totals,first,chosen,sel,edges,c,vocabulary=matrix_and_ids(words)
        works.append({'item':item,'ids':ids,'totals':totals,'first':first,'chosen':chosen,
                      'select':sel,'edges':edges,'c':c,'vocabulary':vocabulary})
    train=[w for w in works if w['item']['split']=='train']
    # Equal weight per training work, then equal weight per selected type.
    def objective(log_k):
        k=np.exp(log_k)
        return -np.mean([np.mean(dm_logs(w['c'], np.diff(w['edges'])/len(w['ids']),k)) for w in train])
    opt=minimize_scalar(objective,bounds=(math.log(0.05),math.log(1e5)),method='bounded',
                        options={'xatol':1e-10})
    assert opt.success
    k=float(np.exp(opt.x))
    print(f'B={B}; selected exact counts [{LOW},{HIGH}]; training kappa={k:.9f}; '
          f'{SIMULATIONS_TRAIN} training / {SIMULATIONS_TEST} held-out Simon conditional draws; {PERMUTATIONS} block-order permutations')
    results=[]; samples={}; wordrows=[]
    for i,w in enumerate(works):
        item=w['item']; ids=w['ids']; totals=w['totals']; first=w['first']; c=w['c']; edges=w['edges']
        lengths=np.diff(edges); q=lengths/len(ids); chosen=w['chosen']
        null_q=float(np.sum(lengths*(lengths-1))/(len(ids)*(len(ids)-1)))
        alt_q=float(np.sum(q*q)+(1-np.sum(q*q))/(k+1))
        obs=dispersion(c)
        dml=dm_logs(c,q,k); hgl=hypergeom_logs(c,lengths)
        sim=[]
        descending=np.argsort(first)[::-1].astype(np.int64)
        simulations=SIMULATIONS_TRAIN if item['split']=='train' else SIMULATIONS_TEST
        for rep in range(simulations):
            simulated=sample_conditional(first,totals,descending,len(ids),BASE_SEED+i*1000+rep)
            cc=block_counts(simulated,w['select'],edges,len(chosen))
            sim.append(dispersion(cc))
        sim=np.array(sim)
        order,permvals=order_test(c,BASE_SEED+i*1000+500)
        bands=[]
        for lo,hi in ((10,20),(21,50),(51,100)):
            which=(totals[chosen]>=lo)&(totals[chosen]<=hi)
            bands.append({'range':f'{lo}-{hi}','types':int(which.sum()),
                          'q_observed':dispersion(c[which])})
        row={'id':item['id'],'title':item['title'],'split':item['split'],
             'selected_types':len(chosen),'q_observed':obs,'q_uniform_expected':null_q,
             'q_simon_conditional_mean':float(sim.mean()),
             'q_simon_conditional_025':float(np.quantile(sim,.025)),
             'q_simon_conditional_975':float(np.quantile(sim,.975)),
             'q_simon_conditional_p_upper':float((1+np.count_nonzero(sim>=obs))/(simulations+1)),
             'q_dm_expected':alt_q,'mean_dm_minus_uniform_log_score':float(np.mean(dml-hgl)),
             'order':order,'bands':bands}
        results.append(row); samples['simon_'+item['id']]=sim; samples['order_'+item['id']]=permvals
        for j,word_id in enumerate(chosen):
            wordrows.append({'id':item['id'],'word':w['vocabulary'][word_id],
                'n':int(totals[word_id]),'block_counts':' '.join(map(str,c[j])),
                'q':float((c[j]*(c[j]-1)).sum()/(totals[word_id]*(totals[word_id]-1))),
                'dm_logp':float(dml[j]),'uniform_logp':float(hgl[j])})
        print(f"{item['id']:>5} {item['split']:<15} W={len(chosen):>4} Q={obs:.5f} "
              f"Simon={sim.mean():.5f} [{np.quantile(sim,.025):.5f},{np.quantile(sim,.975):.5f}] "
              f"p={row['q_simon_conditional_p_upper']:.3f} DM={alt_q:.5f} "
              f"DM-score={row['mean_dm_minus_uniform_log_score']:.3f} "
              f"order-Z={order['z']:.2f} order-p={order['p_upper_mc']:.5f} "
              f"order-logLR={order['log_lr_beta1_mc']:.3f}",flush=True)
    OUT.joinpath('diagnostics.json').write_text(json.dumps({'kappa':k,'bounds':[LOW,HIGH],
        'blocks':B,'simon_simulations_train':SIMULATIONS_TRAIN, 'simon_simulations_test':SIMULATIONS_TEST,'order_permutations':PERMUTATIONS,
        'base_seed':BASE_SEED,'results':results},indent=2)+'\n')
    np.savez_compressed(OUT/'null_samples.npz',**samples)
    with open(OUT/'word_scores.csv','w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=wordrows[0]);out.writeheader();out.writerows(wordrows)

if __name__=='__main__': main()
