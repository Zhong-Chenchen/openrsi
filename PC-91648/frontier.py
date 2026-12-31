"""Exact search for stronger local Bellman inequalities in exponential growth."""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement
import sys


def live(s):
    return [i for i,n in enumerate(s) if n < len(s) and (not i or n<s[i-1])]


def after(s,i):
    return s[:i]+(s[i]+1,)+s[i+1:]


def split(s,i):
    nxt=after(s,i)
    east=value(nxt,i) if i in live(nxt) else Fraction()
    north=value(nxt,i+1) if i+1<len(s) and s[i+1]==s[i] else Fraction()
    return max(east,north)


@lru_cache(None)
def value(s,i):
    if i==s[i]==len(s)-1:
        return Fraction(1)
    enabled=live(s)
    return sum(split(s,j) if i==j else value(after(s,j),i) for j in enabled)/len(enabled)


def study(n):
    keys=["a-b", "late", "early", "sum", "interior"]
    bad={k:[] for k in keys}
    count=0
    for t in combinations_with_replacement(range(n+2),n+1):
        s=t[::-1]
        for i in live(s):
            j=i+1
            if j>n or s[i]!=s[j]+1 or s[i]<=i+1:
                continue
            x=value(s,i)
            y=value(s,j)
            if i>0:
                if x<y:
                    bad["interior"].append((s,i,x-y))
                continue
            count+=1
            late=value(after(s,j),i)-value(after(s,i),j)
            early=split(s,i)-split(s,j)
            for k,gap in zip(keys,[x-y,late,early,late+early]):
                if gap<=0:
                    bad[k].append((s,i,gap))
    print(n,count,[(k,len(v),v[:1]) for k,v in bad.items()],flush=True)
    value.cache_clear()


if __name__=="__main__":
    for n in map(int,sys.argv[1:]):
        study(n)
