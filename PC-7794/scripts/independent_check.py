#!/usr/bin/env python3
"""Independent calculations and small exact tests; no baseline import."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
import csv, hashlib, json, math, random
import numpy as np
from scipy.stats import chisquare
from diagnostics import sample_conditional

def isletter(c): return 'a'<=c<='z'

def manual_tokens(text):
    # Independent character scanner; no regular expressions or baseline import.
    text=text.lower().replace('’', "'"); i=0; ans=[]
    while i<len(text):
        if not isletter(text[i]): i+=1; continue
        start=i
        while i<len(text) and isletter(text[i]): i+=1
        if i+1<len(text) and text[i]=="'" and isletter(text[i+1]):
            i+=1
            while i<len(text) and isletter(text[i]): i+=1
        ans.append(text[start:i])
    return ans

def independent_read(path):
    lines=path.read_text(encoding='utf-8-sig').splitlines(keepends=True)
    s=next(i for i,x in enumerate(lines) if x.upper().startswith('*** START OF ') and 'PROJECT GUTENBERG EBOOK' in x.upper())
    e=next(i for i,x in enumerate(lines) if x.upper().startswith('*** END OF ') and 'PROJECT GUTENBERG EBOOK' in x.upper())
    assert s<e
    marker_end=s
    if lines[s].count('***')<2:
        marker_end=next(i for i in range(s+1,e) if '***' in lines[i])
    return manual_tokens(''.join(lines[marker_end+1:e]))

def manual_fit(counts):
    y=[math.log(x) for x in sorted(counts.values(), reverse=True)[99:1000]]
    x=[math.log(r) for r in range(100,1001)]
    xm=sum(x)/len(x); ym=sum(y)/len(y)
    slope=sum((a-xm)*(b-ym) for a,b in zip(x,y))/sum((a-xm)**2 for a in x)
    intercept=ym-slope*xm
    r2=1-sum((b-(slope*a+intercept))**2 for a,b in zip(x,y))/sum((b-ym)**2 for b in y)
    return -slope,r2

def first_positions(seq,n):
    return tuple(seq.index(i) for i in range(n))

def simon_probability(s,a):
    seen={s[0]:1}; p=Fraction(1)
    for t,w in enumerate(s[1:],start=1):
        if w in seen: p*= (1-a)*Fraction(seen[w],t); seen[w]+=1
        else: p*=a; seen[w]=1
    return p

def reference_sampler(first,totals,rng):
    # Simple independent reference: explicit sets and random.sample, no tree.
    N=sum(totals); out=[None]*N
    for w,f in enumerate(first): out[f]=w
    unused=set(range(N))-set(first)
    for w in sorted(range(len(first)),key=lambda j:first[j],reverse=True):
        eligible=sorted(t for t in unused if t>first[w])
        selected=rng.sample(eligible,totals[w]-1)
        for t in selected: out[t]=w; unused.remove(t)
    assert not unused and None not in out
    return out

def prefix_q(seq,chosen,blocks):
    M=len(seq); total=0
    for w in chosen:
        locations=[i for i,x in enumerate(seq) if x==w]
        cells=Counter((blocks*(i+1)-1)//M for i in locations)
        n=len(locations)
        total+=sum(k*(k-1) for k in cells.values())/(n*(n-1))
    return total/len(chosen)

def main():
    baseline=json.loads(Path('results/baseline.json').read_text())
    manifest=json.loads(Path('data/manifest.json').read_text())
    diag=json.loads(Path('results/diagnostics.json').read_text())
    by_id={x['id']:x for x in diag['results']}; k=diag['kappa']
    scored=defaultdict(list)
    with open('results/word_scores.csv',newline='') as f:
        for row in csv.DictReader(f): scored[row['id']].append(row)
    samples=np.load('results/null_samples.npz')
    max_fit=max_dm=max_hg=max_q=max_order=0.0
    max_second_bank_diff=0.0
    alice=None
    for source,base in zip(manifest,baseline):
        book=source['id']; path=Path(f'data/raw/{book}.txt')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==source['sha256']
        words=independent_read(path); counts=Counter(words)
        assert len(words)==base['tokens'] and len(counts)==base['types']
        a,b=manual_fit(counts)
        max_fit=max(max_fit,abs(a-base['empirical_exponent']),abs(b-base['empirical_r2']))
        if book=='11': alice=words[:500]
        test=by_id[book]; N=len(words); B=diag['blocks']
        edges=[(N*i)//B for i in range(B+1)]
        lengths=[edges[i+1]-edges[i] for i in range(B)]; q=[L/N for L in lengths]
        rows=scored[book]; assert len(rows)==test['selected_types']
        actual_blocks=[Counter(words[edges[j]:edges[j+1]]) for j in range(B)]
        vocabulary=sorted(counts); index={word:i for i,word in enumerate(vocabulary)}
        ids=np.fromiter((index[word] for word in words),dtype=np.int32,count=N)
        initial=np.full(len(vocabulary),N,dtype=np.int64)
        np.minimum.at(initial,ids,np.arange(N))
        exact_totals=np.bincount(ids,minlength=len(vocabulary)).astype(np.int64)
        sample=sample_conditional(initial,exact_totals,np.argsort(initial)[::-1].astype(np.int64),N,7794000+int(book))
        unique,where,amount=np.unique(sample,return_index=True,return_counts=True)
        assert np.array_equal(unique,np.arange(len(vocabulary)))
        assert np.array_equal(where,initial) and np.array_equal(amount,exact_totals)
        qs=[]; order=0; ordermu=0; deltas=[]
        for row in rows:
            c=list(map(int,row['block_counts'].split())); n=int(row['n'])
            assert len(c)==B and sum(c)==n and counts[row['word']]==n
            assert c==[block[row['word']] for block in actual_blocks]
            qi=sum(x*(x-1) for x in c)/(n*(n-1)); qs.append(qi)
            order+=B*sum(c[j]*c[j+1] for j in range(B-1))/(n*(n-1))
            ordermu+=(n*n-sum(x*x for x in c))/(n*(n-1))
            dm=math.lgamma(n+1)-sum(math.lgamma(x+1) for x in c)+math.lgamma(k)-math.lgamma(k+n)
            dm+=sum(math.lgamma(x+k*qq)-math.lgamma(k*qq) for x,qq in zip(c,q))
            hg=sum(math.lgamma(L+1)-math.lgamma(x+1)-math.lgamma(L-x+1) for L,x in zip(lengths,c))
            hg-=math.lgamma(N+1)-math.lgamma(n+1)-math.lgamma(N-n+1)
            max_dm=max(max_dm,abs(dm-float(row['dm_logp'])))
            max_hg=max(max_hg,abs(hg-float(row['uniform_logp'])))
            deltas.append(dm-hg)
        max_q=max(max_q,abs(sum(qs)/len(qs)-test['q_observed']))
        order/=len(rows); ordermu/=len(rows)
        max_order=max(max_order,abs(order-test['order']['observed']),abs(ordermu-test['order']['mean_exact']))
        assert abs(sum(deltas)/len(deltas)-test['mean_dm_minus_uniform_log_score'])<1e-7
        x=samples['simon_'+book]; y=samples['order_'+book]
        assert abs(x.mean()-test['q_simon_conditional_mean'])<1e-12
        assert (1+sum(x>=test['q_observed']))/(len(x)+1)==test['q_simon_conditional_p_upper']
        assert (1+sum(y>=order))/(len(y)+1)==test['order']['p_upper_mc']
        sd=float(np.std(y,ddof=1)); z=(order-ordermu)/sd
        loglr=z-math.log(sum(math.exp((v-ordermu)/sd) for v in y)/len(y))
        assert abs(loglr-test['order']['log_lr_beta1_mc'])<1e-10
        if base['split']!='train':
            # New RNG, separate randomization bank, explicit block-pair loops.
            matrix=np.zeros((B,B))
            for row in rows:
                c=list(map(int,row['block_counts'].split())); n=int(row['n'])
                weight=B/(len(rows)*n*(n-1))
                for j in range(B):
                    for h in range(B): matrix[j,h]+=weight*c[j]*c[h]
            rng=random.Random(9327794+int(book)); other=[]
            for _ in range(10000):
                perm=rng.sample(range(B),B)
                other.append(sum(matrix[perm[j],perm[j+1]] for j in range(B-1)))
            other_lr=z-math.log(sum(math.exp((v-ordermu)/sd) for v in other)/len(other))
            max_second_bank_diff=max(max_second_bank_diff,abs(other_lr-loglr))
            assert abs(other_lr-loglr)<0.10
    assert max_fit<1e-10 and max_dm<1e-8 and max_hg<1e-7 and max_q<1e-12 and max_order<1e-12
    print(f'11 inputs: independent character tokenization, each block count, full-size sampler invariants, OLS, Q, DM/hypergeom scores, order statistic and Monte Carlo summaries PASS')
    print(f'max abs errors: fit={max_fit:.3g}, DM={max_dm:.3g}, hypergeom={max_hg:.3g}, Q={max_q:.3g}, order={max_order:.3g}')
    print(f'independent 10000-permutation order normalizers, six held-out texts: max log-LR difference={max_second_bank_diff:.5f} PASS')

    first=(0,2,5); totals=(4,2,2); n=sum(totals)
    eligible=[]
    for s in product(range(3),repeat=n):
        if tuple(s.count(w) for w in range(3))==totals and first_positions(list(s),3)==first:
            eligible.append(s)
    probabilities={simon_probability(s,Fraction(2,5)) for s in eligible}
    assert len(probabilities)==1 and len(eligible)>1
    # This demonstrates why conditioning only on counts is invalid for Simon.
    p1=simon_probability((0,0,1),Fraction(2,5)); p2=simon_probability((0,1,0),Fraction(2,5))
    assert p1==2*p2
    print(f'exhaustive small case: {len(eligible)} sequences, equal exact Simon path probability {probabilities.pop()}; AAB/ABA probability ratio = {p1/p2} PASS')
    counts=Counter(); f=np.array(first,dtype=np.int64); t=np.array(totals,dtype=np.int64)
    descending=np.argsort(f)[::-1].astype(np.int64)
    for seed in range(40000):
        got=tuple(int(x) for x in sample_conditional(f,t,descending,n,seed+900000))
        assert got in eligible
        counts[got]+=1
    chi=chisquare([counts[x] for x in eligible]); assert chi.pvalue>1e-4
    print(f'Fenwick conditional sampler: 40000 samples over {len(eligible)} valid paths, chi-square={chi.statistic:.4f}, p={chi.pvalue:.4f} PASS')
    # Compare two independent exact samplers on actual text's first 500 tokens.
    vocab=sorted(set(alice)); index={w:i for i,w in enumerate(vocab)}
    seq=[index[x] for x in alice]; ct=Counter(seq)
    chosen=[w for w in range(len(vocab)) if 2<=ct[w]<=20]
    tots=np.array([ct[w] for w in range(len(vocab))],dtype=np.int64)
    fs=np.array([seq.index(w) for w in range(len(vocab))],dtype=np.int64)
    ds=np.argsort(fs)[::-1].astype(np.int64); rng=random.Random(889100); q1=[];q2=[]
    for i in range(300):
        ref=reference_sampler(fs.tolist(),tots.tolist(),rng)
        fast=sample_conditional(fs,tots,ds,len(seq),980000+i).tolist()
        assert Counter(ref)==ct and Counter(fast)==ct
        assert first_positions(ref,len(vocab))==tuple(fs) and first_positions(fast,len(vocab))==tuple(fs)
        q1.append(prefix_q(ref,chosen,10));q2.append(prefix_q(fast,chosen,10))
    se=math.sqrt(np.var(q1,ddof=1)/len(q1)+np.var(q2,ddof=1)/len(q2))
    z=(np.mean(q1)-np.mean(q2))/se
    assert abs(z)<4.5
    print(f'independent set-based vs Fenwick sampler on Alice 500-token prefix: mean Q={np.mean(q1):.6f} vs {np.mean(q2):.6f}; difference/se={z:.3f} PASS')
    print('ALL CHECKS PASSED')
if __name__=='__main__': main()
