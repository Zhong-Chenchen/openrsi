"""Rational exhaustive checks; no use of a random permutation sampler."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from conditional_moments import moments


def cases(length):
    # Canonical first-use labels remove only the order of naming the types.
    groups = defaultdict(list)
    for sequence in product(range(3), repeat=length):
        if sequence[0]!=0 or 1 not in sequence or 2 not in sequence:
            continue
        signature = tuple((sequence.index(j),sequence.count(j)) for j in range(3))
        if signature[1][0] < signature[2][0]:
            groups[signature].append(sequence)
    return groups


def score(seq, b, low, high):
    selected = [i for i in range(3) if low<=seq.count(i)<=high]
    total = Fraction(0)
    for label in selected:
        locations = [j for j,x in enumerate(seq) if x==label]
        cells = Counter(((j+1)*b-1)//len(seq) for j in locations)
        n = len(locations)
        total += Fraction(sum(k*(k-1) for k in cells.values()),n*(n-1))
    return total/len(selected)


def main():
    tested = 0
    error = 0.
    nonzero = 0
    for n in range(5,11):
        for signature, group in cases(n).items():
            for b, low, high in ((2,2,10),(3,2,3),(4,3,7)):
                if not any(low<=count<=high for first,count in signature):
                    continue
                values = [score(seq,b,low,high) for seq in group]
                mean = sum(values)/len(group)
                variance = sum((v-mean)**2 for v in values)/len(group)
                m, s = moments(group[0],b,low,high)
                error = max(error,abs(m-float(mean)),abs(s-float(variance)))
                tested += 1
                nonzero += variance>0
    assert error<2e-14
    print("PASS exact enumeration",tested,"conditional laws and settings",nonzero,
          "nonconstant scores; max absolute error",error)


if __name__ == "__main__":
    main()
