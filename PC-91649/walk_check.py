"""Exact finite checks for the walk isolation argument (uses Python integers)."""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import prod


def reachable(adj, start, label):
    current = {start}
    while True:
        more = current | {v for u in current for v,k,_ in adj[u] if k == label}
        if more == current:
            return current
        current = more


def shortest(adj, sources, destinations, max_len):
    # Edge phases are 1 or i modulo nonzero real factors. Return the
    # vertices and labels, retaining different edges between equal vertices.
    front = [((u,), (), 0) for u in sources]
    for _ in range(max_len):
        front = [(vertices+(v,), labels+(k,), parity^bit)
                 for vertices, labels, parity in front
                 for v,k,bit in adj[vertices[-1]]]
        result = [(v,l) for v,l,p in front if p and v[-1] in destinations]
        if result:
            return result
    return []


def validate(d, edges):
    adj = defaultdict(list)
    for i,j,k,phase in edges:
        adj[i].append((j,k,phase))
        adj[j].append((i,k,phase))
    # Global cycle test by a separate signed breadth-first search.
    minimum = d+1
    for start in range(d):
        front = {(start,0)}
        seen = set(front)
        for k in range(1,d+1):
            front = {(v,p^bit) for u,p in front for v,_,bit in adj[u]} - seen
            if (start,1) in front:
                minimum = min(k,minimum)
                break
            seen.update(front)
    if minimum > d:
        return None
    # Every nonreal closed walk in these examples must use a real B edge.
    # Pick an eligible real component, then use its shortest excursion.
    components = {tuple(sorted(reachable(adj,u,"B"))) for u in range(d)}
    for comp in sorted(components,key=len,reverse=True):
        if len(comp) < 2:
            continue
        walks = shortest(adj,comp,comp,minimum-1)
        if walks:
            break
    else:
        raise AssertionError("No admissible component")
    m = len(walks[0][1])
    vertices,labels = walks[0]
    start,finish = vertices[0],vertices[-1]
    assert start != finish
    matching = [(v,l) for v,l in walks if v[0] == start and v[-1] == finish]
    groups = [{v[h] for v,l in matching} for h in range(1,m)]
    assert sum(map(len,groups)) == len(set().union(*groups))
    assert set(comp).isdisjoint(set().union(*groups))
    degree = (d-1)+(len(comp)-1)+m+sum(len(g)-1 for g in groups)
    assert degree <= 2*d-1
    # Evaluate the imaginary part after interpolation, with denominator-free
    # polynomials. Use the row vertex number as the diagonal eigenvalue.
    def keep(walk):
        return prod(walk[s]-a for s,group in enumerate(groups,1)
                    for a in group if a != vertices[s])
    surviving = [(w,l) for w,l in matching if labels == l and keep(w)]
    assert surviving == [(vertices,labels)]
    return minimum,m,degree


def main():
    counts = Counter()
    for choices in product(range(4), repeat=6):
        edges = []
        for (i,j),value in zip(combinations(range(4),2), choices):
            if value & 1:
                edges.append((i,j,"B",0))
            if value & 2:
                edges.append((i,j,"C",(i+j)%2))
        result = validate(4,edges)
        counts[result[0] if result else 0] += 1
    print("Four vertices, 4096 two-label support patterns. Minimum offending cycle (0=none):",
          sorted(counts.items()))
    for d in range(3,19):
        # A chordless ring, one real B edge, the other edges on a C-tree.
        edges = [(0,1,"B",0), (d-1,0,"C",1)]
        edges.extend((i,i+1,"C",0) for i in range(1,d-1))
        assert validate(d,edges) == (d,d-1,2*d-1)
    print("Chordless rings d=3..18 use all 2d-1 letters")
    # Several choices at each internal vertex force nonconstant interpolation.
    for width in range(2,6):
        for depth in range(1,4):
            layers = [[0]] + [list(range(2+h*width, 2+(h+1)*width)) for h in range(depth)] + [[1]]
            edges = [(0,1,"B",0)]
            for h,(prev,nxt) in enumerate(zip(layers,layers[1:])):
                edges.extend((u,v,"C",int(h==0)) for u in prev for v in nxt)
            d = 2+depth*width
            assert validate(d,edges) == (depth+2,depth+1,2*d-1)
    print("12 branched excursions saturate the interpolation budget")
    print("PASS combinatorial lemma. These tests use realifiability with the diagonal input only.")


if __name__ == "__main__":
    main()
