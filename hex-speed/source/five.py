"""Independent 5x5 check. Run this file with Python 3 next to the two proofs.
No compiler, downloaded data, network, game library or search engine needed.
"""
from functools import lru_cache
from pathlib import Path
from zlib import decompress
if not __debug__: raise SystemExit("Enable assertions")

# Enumerate simple paths of up to 7 cells. Re-entering row 0 is harmless.
squares = range(25)
adj = {i: {j for j in squares if max(abs(i//5-j//5),abs(i%5-j%5),
            abs((i//5+i%5)-(j//5+j%5)))==1} for i in squares}
routes=set()
def extend(i,p):
    if i>=20:
        routes.add(p)
    elif len(p)<7:
        for j in adj[i]-p: extend(j,p|{j})
for i in range(5):extend(i,frozenset({i}))

# Blue upper bounds. Each child must be available after any *one* Red move.
# Keep sets of cells (ordinary Python sets rather than the search bitboards).
def check(file,deadline,cap):
    data=decompress(Path(__file__).with_name(file+'.proof.z').read_bytes())
    assert data[0]==33+12
    ptr=leaves=0
    def walk(blue):
        nonlocal ptr,leaves
        cell=data[ptr]-33
        assert cell in squares and cell not in blue
        ptr+=1
        blue=blue|{cell}
        assert len(blue)<=deadline
        reachable=blue&set(range(5))
        while True:
            more=reachable.union(*(adj[v]&blue for v in reachable))
            if more==reachable:break
            reachable=more
        support={cell}
        if data[ptr]==32:
            assert any(p<=blue and len(p)<=cap for p in routes)
            leaves+=1
        else:
            assert not any(v>=20 for v in reachable)
            children=[]
            while data[ptr]!=32:
                child=walk(blue)
                children.append(child)
                support.update(child)
            for red in set(squares)-blue:
                assert any(red not in child for child in children)
        ptr+=1
        return support
    walk(set())
    assert ptr==len(data)
    print(file,'verified leaves',leaves)
check("5x5",7,7)
check("5x5-short",8,6)

# Red can prevent every path of five, even if unlimited turns are allowed.
pairs=[{15,20},{11,16},{2,7},{3,12},{4,8},{18,23},{13,22},{17,21},{9,14}]
assert len(set.union(*pairs))==2*len(pairs)
short=[p for p in routes if len(p)==5]
assert len(short)==48 and all(any(pair<=p for pair in pairs) for p in short)

# Can Blue force length <=6 by turn seven? A negative answer also rules out
# *any* win in six turns. Keep only unblocked routes within the budget.
# Moves outside their union are equivalent to passes and weakly dominated.
# Prune by immediate wins and forced replies. No symmetry or potential tests.
targets=tuple(p for p in routes if len(p)<=6 and not any(q<p for q in routes))
assert len(targets)==106
def choices(sets):
    freq={}
    for p in sets:
        for v in p:freq[v]=freq.get(v,0)+2**(2*(6-len(p)))
    return sorted(freq,key=freq.get,reverse=True)

@lru_cache(maxsize=16000)
def wins(blue,red):
    live=[p-blue for p in targets if not p&red and len(p-blue)<=7-len(blue)]
    if any(len(t)<=1 for t in live):return True
    for a in choices(live):
        left=[t-{a} for t in live if len(t-{a})<=6-len(blue)]
        if not left:continue
        forced=set().union(*(t for t in left if len(t)==1))
        if len(forced)>1:return True
        if all(wins(blue|{a},red|{b}) for b in (forced or choices(left))):
            return True
    return False
assert not wins(frozenset(),frozenset())
print("5x5 confirmed. Fastest win 7. Shortest guarantee 6, requiring 8 turns.")
