"""Check Campbell Conjecture 18 on 5x5 Hex. Python 3.10+, no dependencies."""
from functools import lru_cache
from pathlib import Path
from zlib import decompress

if not __debug__:
    raise SystemExit("Run with assertions enabled")

# Campbell [row,col] maps to 5*(col-1)+(row-1). Blue goes left to right.
def cell(r,c):
    return 5*(c-1)+(r-1)

adj = [set() for i in range(25)]
for r in range(1,6):
    for c in range(1,6):
        for dr,dc in ((1,0),(0,1),(1,-1),(-1,0),(0,-1),(-1,1)):
            if 1<=r+dr<=5 and 1<=c+dc<=5:
                adj[cell(r,c)].add(cell(r+dr,c+dc))

def shortest(blue):
    reached = blue & set(range(5))
    for n in range(1,len(blue)+1):
        if any(v>=20 for v in reached):
            return n
        reached = reached.union(*(adj[v]&blue for v in reached))
    return 99

def upper(start,cap):
    data = decompress(Path(__file__).with_name(f'blue{cap}.z').read_bytes())
    assert data[0] == start+1
    index = leaves = early = 0
    def visit(blue):
        nonlocal index, leaves, early
        v = data[index]-1
        index += 1
        assert 0<=v<25 and v not in blue
        blue = blue | {v}
        assert len(blue)<=13
        support = {v}
        children = []
        while data[index]:
            child = visit(blue)
            children.append(child)
            support |= child
        index += 1
        if children:
            if shortest(blue)<99:
                early += 1
            for red in set(range(25))-blue:
                assert any(red not in child for child in children)
        else:
            leaves += 1
            assert shortest(blue)<=cap
        return support
    visit(set())
    assert index==len(data) and early==0
    print(f'Blue cap {cap}, {leaves} leaves, {early} earlier connections')

# Generate every simple path of length at most eight. Retain minimal sets.
raw=set()
def extend(i,p):
    if i>=20:
        raw.add(sum(1<<v for v in p))
    elif len(p)<8:
        for j in adj[i]-p:
            extend(j,p|{j})
for i in range(5):
    extend(i,{i})
minimal=[]
for p in sorted(raw,key=int.bit_count):
    if not any(p&q==q for q in minimal):
        minimal.append(p)
assert [sum(p.bit_count()<=k for p in minimal) for k in (5,6,7,8)]==[48,106,164,216]

def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit

@lru_cache(maxsize=8500)
def defend(g):
    # Blue to play. Each mask gives the remaining cells of one live target.
    if any(t.bit_count()<=1 for t in g):
        return False
    incidence = {}
    for i,t in enumerate(g):
        for b in bits(t):
            incidence[b] = incidence.get(b,0) | (1<<i)
    # Twin cells can be paired on first touch.
    seen=set()
    for b,s in incidence.items():
        if s in seen:
            return defend(tuple(t for t in g if not t&b))
        seen.add(s)
    for b in incidence:
        left = tuple(t & ~b for t in g)
        score = {}
        for t in left:
            for z in bits(t):
                score[z] = score.get(z,0) + 4**(8-t.bit_count())
        if not any(defend(tuple(t for t in left if not t&r))
                   for r in sorted(score,key=score.get,reverse=True)):
            return False
    return True

def lower(start,reply,cap):
    g=tuple(p & ~(1<<start) for p in minimal
            if p.bit_count()<=cap and not (p>>reply)&1)
    assert start!=reply and defend(g)
    print(f'Red stops cap {cap}, {defend.cache_info().misses} cache misses')
    defend.cache_clear()

# Red's matching for length five works for any Blue opening.
pairs = [(15,20),(11,16),(2,7),(3,12),(4,8),(18,23),(13,22),(17,21),(9,14)]
assert len({i for pair in pairs for i in pair})==2*len(pairs)
assert all(any((p>>a)&(p>>b)&1 for a,b in pairs)
           for p in minimal if p.bit_count()==5)
upper(cell(3,3),6)
upper(cell(3,2),8)
upper(cell(2,3),9)
lower(cell(3,2),cell(3,3),7)
lower(cell(2,3),cell(2,4),8)
print('PASS. [3,3] optimal at 6. [3,2] needs 8. [2,3] needs 9.')
