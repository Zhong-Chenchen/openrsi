"""Which successor maximizes the adaptive continuation probability?"""
from functools import lru_cache
from growth import children, add
from collections import defaultdict
from fractions import Fraction
import sys


def classify(n):
    diagnostics = defaultdict(lambda: [0, 0, 0])
    examples = {}
    @lru_cache(None)
    def rec(s, mark):
        if mark == n and s[mark] == n:
            return Fraction(1)
        c = children(s)
        v = 0
        for i in c:
            t = add(s, i)
            if i != mark:
                v += rec(t, mark)
                continue
            a = children(t)
            x = s[i]
            e = rec(t, i) if i in a else 0
            h = rec(t, i+1) if i+1 in a and i+1 not in c else 0
            if e and h:
                k = x,i
                sign = int(e>h)-int(e<h)
                diagnostics[k][sign+1] += 1
                examples.setdefault((k,sign), (t,float(e),float(h)))
            v += max(e,h)
        return v/len(c)
    v=rec((0,)*(n+1),0)
    print(n,float(v))
    for k in sorted(diagnostics):
        if k[0]>=k[1]:
            examples_here=[examples.get((k,z)) for z in (-1,0,1)]
            print(k,diagnostics[k],examples_here)


classify(int(sys.argv[1]))
