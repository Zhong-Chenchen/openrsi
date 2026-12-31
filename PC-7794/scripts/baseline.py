#!/usr/bin/env python3
"""Reproduce an ordinary rank/frequency summary and a Simon baseline."""
import collections, csv, hashlib, json, os, re
from pathlib import Path
import numpy as np

OUT = Path(os.environ.get('PC7794_OUTPUT', 'results'))
OUT.mkdir(parents=True, exist_ok=True)
SEED = 7794
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?")
START = re.compile(r'^\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*[ \t\r]*\n', re.I | re.M | re.S)
END = re.compile(r'^\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*', re.I | re.M | re.S)

def tokens_from(path, expected):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, f'checksum mismatch: {path.name}'
    text = data.decode('utf-8-sig')
    start, end = START.search(text), END.search(text)
    assert start is not None and end is not None and start.end() < end.start(), f'Gutenberg markers missing in {path.name}'
    return WORD.findall(text[start.end():end.start()].lower().replace('’', "'"))

def rank_fit(frequencies):
    # An intentionally descriptive log-log OLS fit, not a power-law test.
    counts = np.sort(np.array(list(frequencies), dtype=float))[::-1]
    assert len(counts) >= 1000
    x = np.log(np.arange(100, 1001)); y = np.log(counts[99:1000])
    slope, intercept = np.polyfit(x, y, 1)
    residual = y - (slope*x + intercept)
    r2 = 1 - (residual@residual)/np.sum((y-y.mean())**2)
    return float(-slope), float(r2)

def simon(n, a, rng):
    # At each step introduce a fresh type with probability a, otherwise copy
    # a previously observed uniformly chosen token (frequency-proportional).
    seq = np.empty(n, dtype=np.int32); seq[0] = 0; v = 1
    innovations = rng.random(n-1) < a
    # independent uniforms supply past token indices 0..t-1, without a
    # generator call per token; float precision is more than enough here.
    past = (rng.random(n-1) * np.arange(1, n)).astype(np.int64)
    for t in range(1, n):
        if innovations[t-1]:
            seq[t] = v; v += 1
        else:
            seq[t] = seq[past[t-1]]
    return np.bincount(seq, minlength=v)

def main():
    manifest = json.loads(Path('data/manifest.json').read_text())
    rows=[]
    for i, item in enumerate(manifest):
        words=tokens_from(Path(f'data/raw/{item["id"]}.txt'), item['sha256'])
        n=len(words); counts=collections.Counter(words); v=len(counts)
        exponent,r2=rank_fit(counts.values())
        a=(v-1)/(n-1)
        sim=simon(n,a,np.random.default_rng(SEED+i))
        sexp,sr2=rank_fit(sim)
        row={'id':item['id'],'title':item['title'],'split':item['split'],
             'tokens':n,'types':v,'empirical_exponent':exponent,'empirical_r2':r2,
             'simon_alpha':a,'simon_types':len(sim),'simon_exponent':sexp,'simon_r2':sr2,
             'rng_seed':SEED+i}
        rows.append(row)
        print(f"{item['id']:>5} {item['split']:<15} N={n:>7} V={v:>6} "
              f"rank exponent={exponent:.4f} R2={r2:.4f}; "
              f"Simon alpha={a:.5f}, V={len(sim)}, exponent={sexp:.4f} R2={sr2:.4f}", flush=True)
    OUT.joinpath('baseline.json').write_text(json.dumps(rows,indent=2)+'\n')
    with open(OUT/'baseline.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)

if __name__=='__main__': main()
