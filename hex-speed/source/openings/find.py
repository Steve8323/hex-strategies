"""Optional regeneration of three Blue strategy streams. Python 3.10+."""
from functools import lru_cache
from pathlib import Path
from zlib import compress

def bits(mask):
    while mask:
        b = mask & -mask
        yield b
        mask ^= b

def paths(cap):
    adj = {i:{j for j in range(25)
              if max(abs(i//5-j//5),abs(i%5-j%5),
                     abs(i//5-j//5+i%5-j%5)) == 1} for i in range(25)}
    def go(p):
        if p[-1]//5 == 4:
            yield sum(1<<i for i in p)
        elif len(p) < cap:
            for j in sorted(adj[p[-1]]):
                if j >= 5 and j not in p and not adj[j].intersection(p[:-1]):
                    yield from go(p+[j])
    return tuple(z for i in range(5) for z in go([i]))

@lru_cache(maxsize=9500)
def win(g):
    common, weight = {}, {}
    for k in g:
        if k.bit_count() == 1:
            return k, bytes([k.bit_length(), 0])
        for a in bits(k):
            common[a] = common.get(a,k) & k
            weight[a] = weight.get(a,0) + 4**(10-k.bit_count())
    # This is a search heuristic only. The independent verifier checks
    # every branch of a successful certificate without search pruning.
    for a in sorted((b for b in common if common[b]==b),
                    key=weight.get, reverse=True):
        ans = play(g,a)
        if ans:
            return ans

def play(g,a):
    t = tuple(k & ~a for k in g)
    w = {}
    for k in t:
        for b in bits(k):
            w[b] = w.get(b,0) + 4**(10-k.bit_count())
    used = a
    common = sum(w)
    proof = bytes([a.bit_length()])
    while common:
        b = max(bits(common), key=w.get)
        ans = win(tuple(k for k in t if not b&k))
        if not ans:
            return None
        used |= ans[0]
        common &= ans[0]
        proof += ans[1]
    return used, proof + bytes([0])

for opening, cap in [(12,6),(7,8),(11,9)]:
    ans = play(paths(cap),1<<opening)
    assert ans
    data = compress(ans[1],9)
    Path(__file__).with_name(f'blue{cap}.z').write_bytes(data)
    print(opening,cap,len(data),win.cache_info())
    win.cache_clear()
