"""Verify a 7/5 asymptotic lower bound on Blue turns. Python 3.10+."""
from functools import lru_cache

if not __debug__:
    raise SystemExit("Run with assertions enabled.")


# Each target is the bit mask of the remaining cells of a crossing.
# A return of True means Blue can force completion within the deadline.
# Input invariant: each target needs at most 'left' more Blue moves.
def incident(targets, left):
    score = {}
    for t in targets:
        w = 4 ** (left-t.bit_count())
        while t:
            b = t & -t
            score[b] = score.get(b, 0) + w
            t ^= b
    return sorted(score, key=score.get, reverse=True)


@lru_cache(maxsize=1600)
def blue(left, targets):
    if not targets:
        return False
    total = 0
    for t in targets:
        if t.bit_count() <= 1:
            return True
        total += 1 << (left-t.bit_count())
    if total < 1 << (left-1):
        return False
    for move in incident(targets, left):
        keep = tuple(t & ~move for t in targets
                     if t & move or t.bit_count() < left)
        if red(left-1, keep):
            return True
    return False


def red(left, targets):
    total = forced = 0
    for t in targets:
        if t == 0:
            return True
        if t.bit_count() == 1:
            if forced and forced != t:
                return True
            forced = t
        total += 1 << (left-t.bit_count())
    if total < 1 << left:
        return False
    choices = [forced] if forced else incident(targets, left)
    for move in choices:
        if not blue(left, tuple(t for t in targets if not t & move)):
            return False
    return True


# r is the row, u is twice the column plus r, translated horizontally.
# All cells of one game have the same parity of r+u.
def cell(r, u):
    assert 0 <= r < 6 and -50 <= u <= 50
    return 1 << (6*((u+50)//2)+r)


def points(h, parity, lo, hi):
    return [(r, u) for u in range(lo, hi+1) for r in range(h)
            if (r+u) % 2 == parity]


def templates(h):
    path = [(0, 0)]
    def extend():
        r, u = path[-1]
        if r == h-1:
            yield tuple(path)
            return
        for y, z in [(r+1, u-1), (r+1, u+1), (r, u-2), (r, u+2)]:
            if y == 0 or len(path)-y > h-4:
                continue
            if any((y == i and abs(z-j) <= 2) or
                   (abs(y-i) == 1 and abs(z-j) == 1)
                   for i, j in path[:-1]):
                continue
            path.append((y, z))
            yield from extend()
            path.pop()
    return tuple(extend())


def through(patterns, anchor):
    r, u = anchor
    for path in patterns:
        for j, x in path:
            if j == r:
                yield sum(cell(i, z+u-x) for i, z in path)


def first(r):
    return [(2, 0), (0, 1)][r]


def second(r, c):
    unusual = [
        {(4, 0): (5, -1), (4, 2): (3, 3),
         (4, 4): (3, 3), (4, 6): (3, 5)},
        {(4, -5): (3, -4), (4, 5): (5, 4), (0, -1): (3, 0),
         **{k: (0, -1) for k in [(0, -3), (1, -2), (3, -2), (2, -1),
                                  (3, 0), (2, 1), (1, 2), (3, 2), (0, 3)]}}
    ]
    y, u = c
    return unusual[r].get(c, (y+(2 if y < 3 else -2), u))


def smaller(h, patterns):
    count = 0
    for r in (0, 1):
        a = (r, 0)
        A = cell(*a)
        base = set(through(patterns, a))
        if h == 4:
            assert not red(3, tuple(t ^ A for t in base))
            count += 1
            continue
        b = first(r)
        B = cell(*b)
        for c in points(5, r, -10, 10):
            if c in (a, b):
                continue
            taken = A | cell(*c)
            paths = base.union(through(patterns, c))
            goals = {t & ~taken for t in paths
                     if not t & B and (t & ~taken).bit_count() <= 4}
            assert not red(4, tuple(goals)), (a, c)
            count += 1
    print(f'{h} rows, {count:,} positions passed')


def six(patterns):
    count = misses = 0
    short = [p for p in patterns if len(p) == 6]
    for r in (0, 1):
        a, b = (r, 0), first(r)
        A, B = cell(*a), cell(*b)
        # Targets that use only the third Blue anchor must be geodesics.
        singles = {cell(*s): tuple(t ^ cell(*s) for t in through(short, s))
                   for s in points(6, r, -40, 40)}
        for c in points(6, r, -26 if r else 0, 26):
            if c in (a, b):
                continue
            e = second(r, c)
            assert e not in (a, b, c) and (sum(e) - r) % 2 == 0
            taken = A | cell(*c)
            enemy = B | cell(*e)
            prior = set()
            hit = {}
            for path in set(through(patterns, a)).union(through(patterns, c)):
                if path & enemy:
                    continue
                z = path & ~taken
                if z.bit_count() > 6:
                    continue
                if z.bit_count() <= 5:
                    prior.add(z)
                mask = z
                while mask:
                    j = mask & -mask
                    hit.setdefault(j, set()).add(z ^ j)
                    mask ^= j
            v = c[1]
            lo, hi = min(0, v)-12, max(0, v)+14
            for d in points(6, r, lo, hi):
                if min(abs(d[1]), abs(d[1]-v)) > 12 and d[1] <= hi-2:
                    continue
                D = cell(*d)
                if D & (taken | enemy):
                    continue
                goals = {t for t in prior if not t & D}
                goals.update(hit.get(D, ()))
                goals.update(t for t in singles[D] if not t & (taken | enemy))
                assert not red(5, tuple(sorted(goals))), (a, c, d)
                count += 1
        misses += blue.cache_info().misses
        blue.cache_clear()
    print(f'6 rows, {count:,} positions passed, {misses:,} Blue cache misses')


def bound(n):
    return n if n <= 3 else (7*n-1)//5


def cuts():
    checks = 0
    for n in range(6, 28):
        for r in range((n+1)//2):
            ok = False
            for h, k in [(5, 7), (6, 9)]:
                for j in [0, 1, h-2, h-1]:
                    i = r-j
                    if 0 <= i <= n-h:
                        ok |= bound(i) + k + bound(n-h-i) >= bound(n)
            assert ok, (n, r)
            checks += 1
    print(f'{checks} finite cut checks passed')


if __name__ == '__main__':
    cuts()
    for height in [4, 5, 6]:
        patterns = templates(height)
        counts = [sum(len(t) == k for t in patterns)
                  for k in range(height, 2*height-3)]
        print('Pattern counts by size', counts)
        if height < 6:
            smaller(height, patterns)
            blue.cache_clear()
        else:
            six(patterns)

