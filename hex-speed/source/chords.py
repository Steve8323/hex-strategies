"""Independent verifier for the Blue certificates, Python 3 stdlib.

Reads saved proofs only. A node consists of one Blue move, zero or more
alternative continuation trees and a space. At each branch we require
that no cell is used by every continuation. Thus whatever single Red cell
is played, a whole continuation exists avoiding it. Ancestor Red stones
remain avoided since we take a subset of that continuation.

In addition to checking the shortest path present when Blue connects,
this verifier enumerates ALL inclusion-minimal winning paths. Such a path
has no chord, does not revisit the starting side and stops on first contact
with the target side. Path length counts Blue stones, including both ends.
"""
from pathlib import Path
import zlib


def check(h, w, moves, bound):
    name="5x5-short" if (h,w,moves)==(5,5,8) else f"{h}x{w}"
    file = Path(__file__).with_name(name+".proof.z")
    data = zlib.decompress(file.read_bytes())
    top = (1 << w) - 1
    bottom = top << ((h - 1) * w)
    near = []
    for j in range(w * h):
        col = j % w
        candidates = (j+1, j-1, j+w, j-w, j+w-1, j-w+1)
        near.append(sum(1 << v for v in candidates
                        if 0 <= v < h*w and abs(v % w - col) <= 1))

    def paths(used, last, length):
        nonlocal shortest, longest
        if last & bottom:
            shortest = min(shortest, length)
            longest = max(longest, length)
            return
        choices = near[last.bit_length()-1] & blue & ~used & ~top
        while choices:
            bit = choices & -choices
            choices -= bit
            if near[bit.bit_length()-1] & used == last:
                paths(used | bit, bit, length+1)

    blue = 0
    stack = []
    leaves = worst = longest = far = 0
    no_path = h*w + 1
    assert data and data[0] != 32
    for idx, z in enumerate(data):
        if z == 32:
            assert stack
            stone, mask, common = stack.pop()
            blue ^= stone
            assert common == 0 or common == -1
            if stack:
                stack[-1][1] |= mask
                stack[-1][2] &= mask
            else:
                assert idx == len(data)-1
        else:
            assert 0 <= z-33 < h*w and idx+1 < len(data)
            stone = 1 << (z-33)
            assert not blue & stone
            blue |= stone
            # Current move, union of cells in subtree, intersection of
            # child unions. The sentinel -1 identifies a leaf.
            stack.append([stone, stone, -1])
            worst = max(worst, len(stack))
            assert worst <= moves
            shortest = no_path
            front = blue & top
            while front:
                bit = front & -front
                front -= bit
                paths(bit, bit, 1)
            if data[idx+1] == 32:
                assert shortest <= bound and longest <= bound
                far = max(far, shortest)
                leaves += 1
            else:
                assert shortest == no_path
    assert not stack and not blue and leaves
    print(f"{h}x{w} leaves {leaves}, worst moves {worst}, "
          f"longest shortest {far}, longest inclusion-minimal {longest}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    for case in ((5,5,7,7), (5,5,8,6), (6,6,10,8)):
        check(*case)
